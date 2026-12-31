"""Bind a re-review and a GitHub replacement to exact Colab execution evidence."""
from __future__ import annotations

import argparse
from datetime import datetime
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from types import SimpleNamespace

import colab_validation as val
import publication as pub
import quality_review as quality
import review_records as records


ATTEMPT = re.compile(r"colab-[0-9a-f]{24}\Z")


def load(path, limit=64_000):
    return json.loads(val.read(path,limit))


def pngs(notebook):
    return [(i, n) for i,c in enumerate(notebook["cells"]) for n in c.get("outputs", [])
            if n.get("data", {}).get("image/png") is not None]


def evidence(folder, report, entry, draft):
    if (report.get("status") != "validation_passed" or report.get("draft_sha256") != val.sha(draft)
            or set(report.get("runtimes", {})) != set(val.RUNTIMES[entry["compute"]])):
        raise ValueError("Release requires successful execution on every original runtime")
    runs = {}
    for hardware, row in report["runtimes"].items():
        name = row.get("attempt", "")
        if not ATTEMPT.fullmatch(name):
            raise ValueError("Invalid Colab evidence location")
        run = folder/name
        if run.is_symlink():
            raise ValueError("Unexpected linked Colab attempt")
        attempt = load(run/"attempt.json")
        output = val.read(run/"candidate_output.ipynb")
        history = val.read(run/"cells.jsonl")
        stop_log = val.read(run/"stop.log",1_000_000)
        if (attempt.get("runtime") != hardware or attempt.get("phase") != "finished" or attempt.get("failure") is not None
                or attempt.get("draft_sha256") != val.sha(draft) or attempt.get("cli_exit_code") != 0
                or b"Session terminated." not in stop_log and b"not found." not in stop_log):
            raise ValueError("Colab execution or owned-runtime cleanup was not confirmed")
        observed = val.verify_output(draft,output,history,hardware,attempt["cli_exit_code"])
        if any(observed[k] != row.get(k) for k in observed) or observed["executed_sha256"] != attempt.get("executed_sha256"):
            raise ValueError("Colab artifacts no longer match their validated digest")
        runs[hardware] = (run,output)
    # CPU is primary when both original paths are required and prove execution.
    hardware = "CPU" if "CPU" in runs else "T4"
    return hardware,runs


def select_preview(original, old_preview, output, findings):
    old = val.notebook(original)
    new = val.notebook(output)
    candidates = pngs(new)
    prior_index = None
    if old_preview is not None:
        for index,_ in enumerate(pngs(old)):
            if pub.get_preview(old,index) == old_preview:
                prior_index = pngs(old)[index][0]
                break
    review_cells = {i for f in findings if f["axis"] in {"images","visualization"} for i in f["cells"]}
    preview_cells = {int(i) for f in findings if f["axis"] in {"images","visualization"}
                     and re.search(r"\b(?:thumbnail|preview|PNG)\b",f.get("acceptance",""),re.I)
                     for i in re.findall(r"\bcell\s+(\d+)\b",f.get("acceptance",""),re.I)}
    if not candidates:
        raise ValueError("No saved PNG is available to review as the publication preview")
    order = sorted(range(len(candidates)),key=lambda j:(candidates[j][0] not in preview_cells,
        candidates[j][0] not in review_cells,candidates[j][0]!=prior_index,j))
    index = order[0]
    return index,pub.get_preview(new,index),candidates[index][0]


def verified_png_labels(output,preview,preview_cell):
    """Use filenames only when the executed output's raw PNG hashes match."""
    doc=val.notebook(output)
    present={val.sha(pub.get_preview(doc,i)) for i in range(len(pngs(doc)))}
    roles={val.sha(preview):f"byte-identical to the selected saved PNG output of cell {preview_cell}"}
    for cell in doc["cells"]:
        for out in cell.get("outputs",[]):
            text=quality.lines(out.get("text") or (out.get("data") or {}).get("text/plain"))
            for filename,hash_ in re.findall(r"(?m)^PHENOPAPER_SAVED_PNG ([A-Za-z0-9_-]+\.png) ([0-9a-f]{64})\s*$",text):
                if hash_ in present:
                    role="publication thumbnail, byte-identical to the saved PNG" if hash_==val.sha(preview) else "separate PNG; not the publication thumbnail"
                    roles[hash_]=f"emitted directly from {filename} ({role})"
    return roles


def safe_text(notebook):
    # Screen notebook text; raw CLI logs, local paths, credentials and datasets
    # are not sent to the model. Detect known credential forms independently.
    doc = val.notebook(notebook)
    credential = re.compile(r"""(?i)(?:-----BEGIN [A-Z ]*PRIVATE KEY-----|\bAIza[\w-]{28,}|\bAKIA[A-Z0-9]{16}\b|\b(?:access_token|refresh_token|api_key)\s*[=:]\s*['"][^'"\s]{12,})""")
    for cell in doc["cells"]:
        text = quality.lines(cell.get("source"))
        for out in cell.get("outputs",[]):
            text += "\n"+quality.lines(out.get("text") or (out.get("data") or {}).get("text/plain"))
        if quality.CREDENTIAL.search(text) or credential.search(text):
            raise ValueError("Notebook text may contain credentials; external review and publication blocked")


def gather(folder,pid,entry,original,old_preview,before,commit):
    draft=val.read(folder/"draft.ipynb",quality.MAX_NOTEBOOK)
    report=load(folder/"validation.json")
    if report.get("public_id")!=pid or report.get("source_commit")!=commit:
        raise ValueError("Execution report is for a different publication")
    hardware,runs=evidence(folder,report,entry,draft)
    path,output=runs[hardware]
    safe_text(output)
    index,preview,cell=select_preview(original,old_preview,output,before["result"]["findings"])
    return draft,report,hardware,runs,output,index,preview,cell


def bundle(out, *, pid, entry, draft, report, hardware, runs, output, index, preview, cell, before_path, after_path, reviewed_scope=None, prior=None):
    before=val.read(before_path,60_000); after=val.read(after_path,60_000)
    payload={"public_id":pid,"source_commit":report["source_commit"],"compute":entry["compute"],
             "draft_sha256":val.sha(draft),"output_sha256":val.sha(output),"preview_sha256":val.sha(preview),
             "preview_index":index,"preview_cell":cell,"primary_runtime":hardware,
             "runtimes":{hw:path.name for hw,(path,_) in runs.items()}}
    if prior is not None:
        payload["prior_review_sha256"] = val.sha(val.read(prior,60_000))
    if reviewed_scope is not None:
        payload["reviewed_scope"] = quality.revision_loop.scope_text(reviewed_scope)
        payload["scope_binding"] = val.sha(reviewed_scope.encode() + after)
    out.mkdir(mode=0o700,parents=True,exist_ok=True)
    for path,data in {"draft.ipynb":draft,"before.json":before,"after.json":after,"preview.png":preview}.items():
        (out/path).write_bytes(data)
    if prior is not None:
        shutil.copyfile(prior,out/"prior.json")
    val.durable_json(out/"validation.json",report)
    for path,_ in runs.values():
        dest=out/path.name
        dest.mkdir(mode=0o700,exist_ok=True)
        for name in ("candidate_output.ipynb","cells.jsonl","attempt.json","stop.log","exec.log"):
            shutil.copyfile(path/name,dest/name)
    # Written last. Without this marker the bundle is not eligible for release.
    val.durable_json(out/"release.json",payload)


def checked_bundle(folder):
    manifest=load(folder/"release.json")
    pid=manifest["public_id"]
    commit=manifest["source_commit"]
    entry,original,old_preview=quality.source(commit,pid)
    before=records.load_record(folder/"before.json",pid,original)
    draft,report,hardware,runs,output,index,preview,_=gather(folder,pid,entry,original,old_preview,before,commit)
    after=records.load_record(folder/"after.json",pid,output)
    limited = after["result"]["decision"] == "revise" and records.improved(before,after)
    if limited:
        prior = load(folder/"prior.json")
        if (manifest.get("prior_review_sha256") != val.sha(val.read(folder/"prior.json",60_000))
                or any(prior[k] != after[k] for k in ("model","source_commit","public_id","parent_sha256","rubric"))
                or prior["result"]["decision"] != "revise"
                or prior["notebook_sha256"] in (after["notebook_sha256"],before["notebook_sha256"])
                or after["images_inspected"] < 1):
            raise ValueError("Missing distinct prior re-review")
    if (before["result"]["decision"]!="revise" or (not limited and after["result"]["decision"]!="pass")
            or before["source_commit"]!=commit or before["model"]!=after["model"]
            or after["source_commit"]!=commit or after["parent_sha256"]!=val.sha(original)
            or after["preview_sha256"]!=val.sha(preview) or val.read(folder/"preview.png")!=preview
            or manifest["draft_sha256"]!=val.sha(draft) or manifest["output_sha256"]!=val.sha(output)
            or manifest["preview_sha256"]!=val.sha(preview) or manifest["preview_index"]!=index
            or manifest["compute"]!=entry["compute"] or manifest["primary_runtime"]!=hardware):
        raise ValueError("Release dossier does not match the independent pass and executed artifacts")
    if "reviewed_scope" in manifest or "scope_binding" in manifest:
        scope = quality.revision_loop.scope_text(manifest.get("reviewed_scope"))
        if val.sha(scope.encode() + val.read(folder/"after.json",60_000)) != manifest.get("scope_binding"):
            raise ValueError("Description differs from the independently reviewed scope")
        entry = {**entry, "demonstration": scope}
    return pid,entry,report,runs[hardware][0],output,index,after


def clearance_identity(folder):
    return {name: val.sha(val.read(folder/name,60_000)) for name in ("release.json","before.json","after.json")}


def asset_identity(before, output_sha, preview_sha):
    return {"public_id":before["public_id"],"source_commit":before["source_commit"],
            "original_notebook_sha256":before["notebook_sha256"],"original_preview_sha256":before["preview_sha256"],
            "output_notebook_sha256":output_sha,"output_preview_sha256":preview_sha}


def checked_clearance(folder):
    path = folder/"clearance.json"
    if path.exists():
        key, expected = "files", clearance_identity(folder)
    else:
        path = folder.parent/"validated-assets-clearance.json"
        bundle = load(folder/"release.json")
        before = load(folder/"before.json")
        key, expected = "assets", asset_identity(before,bundle["output_sha256"],bundle["preview_sha256"])
    if path.is_symlink() or path.stat().st_uid != os.getuid() or path.stat().st_mode & 0o077:
        raise ValueError("Release clearance must be an owner-only local file")
    note = load(path,10_000)
    if (not isinstance(note,dict) or set(note) != {key,"caption","summary","demonstration"}
            or note[key] != expected):
        raise ValueError("Release clearance does not match the verified dossier")
    return note


def save_clearance(path, key, identity, caption, summary, demonstration):
    note = {key:identity,"caption":pub.clean_text(caption,"preview_caption"),
            "summary":records.plain(summary,1000),"demonstration":demonstration}
    if demonstration is not None:
        note["demonstration"] = pub.clean_text(demonstration,"demonstration")
    with tempfile.NamedTemporaryFile(mode="w",encoding="utf-8",dir=path.parent,delete=False) as stream:
        json.dump(note,stream,ensure_ascii=False)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(stream.name,path)


def record_clearance(folder,caption,summary,demonstration):
    identity = clearance_identity(folder)
    checked_bundle(folder)
    if clearance_identity(folder) != identity:
        raise ValueError("Release dossier changed during clearance")
    save_clearance(folder/"clearance.json","files",identity,caption,summary,demonstration)


def record_validated_asset_clearance(folder, caption, summary, demonstration):
    report = load(folder/"validation.json")
    pid, commit = report["public_id"], report["source_commit"]
    entry, original, old_preview = quality.source(commit,pid)
    before = records.load_record(Path(report["review_record"]),pid,original)
    if (before["source_commit"] != commit or before["result"]["decision"] != "revise"
            or before["preview_sha256"] != (val.sha(old_preview) if old_preview is not None else None)):
        raise ValueError("Validated assets have no matching source review")
    _,_,_,_,output,_,preview,_ = gather(folder,pid,entry,original,old_preview,before,commit)
    assets = asset_identity(before,val.sha(output),val.sha(preview))
    save_clearance(folder/"validated-assets-clearance.json","assets",assets,caption,summary,demonstration)


def prepare(folder,run_dir,caption,summary,clearance,*,demonstration=None):
    if not clearance:
        raise ValueError("Check the original notebook and both previews for redistribution before archive clearance")
    pid,entry,report,primary,output,index,after=checked_bundle(folder)
    if demonstration is not None and "reviewed_scope" in load(folder/"release.json") and demonstration != entry["demonstration"]:
        raise ValueError("Cannot override an independently reviewed description")
    scope = entry["demonstration"] if demonstration is None else demonstration
    pub.clean_text(scope,"demonstration")
    if not run_dir.is_dir() or any(run_dir.iterdir()):
        raise ValueError("Use a fresh empty private run directory outside the checkout")
    if pub.REPO in run_dir.resolve().parents or pub.REPO==run_dir.resolve():
        raise ValueError("Release evidence must remain outside the Git checkout")
    for dirname in ("deliverables","sources"):
        (run_dir/dirname).mkdir()
    after_path = folder/"after.json"
    limited = after["result"]["decision"] == "revise"
    if limited:
        output = records.annotate(output,after["result"])
        after_path = run_dir/"sources"/"annotated-review.json"
        val.durable_json(after_path,{**after,"executed_sha256":after["notebook_sha256"],
            "notebook_sha256":val.sha(output),"prior_review_sha256":load(folder/"release.json")["prior_review_sha256"]})
    (run_dir/"deliverables"/f"{pid}.ipynb").write_bytes(output)
    val.durable_json(run_dir/"sources"/"paper_api.json",{"data":{
        "public_id":pid,"title":entry["title"],"journal":entry.get("journal"),"doi":entry.get("doi"),
        "authors":entry.get("authors",[]),"tags":entry.get("semantic_tags",[])}})
    (run_dir/"deliverables"/"report.md").write_text("Independent executed-notebook review: "+after["result"]["summary"]+"\n")
    output_path=primary/"candidate_output.ipynb"
    pub.publish(SimpleNamespace(public_id=pid,run_dir=run_dir,executed_output=output_path,cli_log=primary/"exec.log",
        compute=entry["compute"],validated_on=datetime.fromisoformat(report["finished_at"]).date().isoformat(),
        demonstration=scope,preview_index=index,preview_caption=caption,replace=True,
        before_review=folder/"before.json",after_review=after_path,verified_limited=limited,archive_cleared=True,revision_summary=summary))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    source=p.add_mutually_exclusive_group(required=True)
    source.add_argument("--bundle",type=Path)
    source.add_argument("--validated-candidate",type=Path,help="Record redistribution clearance for exact Colab outputs before independent re-review")
    p.add_argument("--run-dir",type=Path)
    p.add_argument("--caption")
    p.add_argument("--summary")
    p.add_argument("--demonstration",help="Public scope supported by this executed, reviewed replacement")
    p.add_argument("--archive-cleared",action="store_true")
    p.add_argument("--record-clearance",action="store_true",help="Approve this exact dossier for scheduled release handoff")
    p.add_argument("--use-clearance",action="store_true",help="Prepare a release using the previously recorded clearance")
    p.add_argument("--open-pr",action="store_true",help="Push the reviewed replacement branch and open its PR from the publication workstation")
    args=p.parse_args()
    if args.validated_candidate:
        if (not args.archive_cleared or not args.caption or not args.summary or args.run_dir
                or args.open_pr or args.record_clearance or args.use_clearance):
            p.error("Validated candidate clearance requires archive clearance, caption, and summary")
        record_validated_asset_clearance(args.validated_candidate,args.caption,args.summary,args.demonstration)
        print("Recorded redistribution clearance for the exact initial and validated assets")
        return
    if args.use_clearance:
        if (not args.run_dir or args.archive_cleared or args.record_clearance or args.open_pr
                or any(x is not None for x in (args.caption,args.summary,args.demonstration))):
            p.error("Use recorded clearance with only the bundle and a fresh run directory")
        note=checked_clearance(args.bundle)
        prepare(args.bundle,args.run_dir,note["caption"],note["summary"],True,demonstration=note["demonstration"])
        if checked_clearance(args.bundle)!=note:
            raise ValueError("Release clearance changed while preparing the publication")
        return
    if args.record_clearance:
        if not args.archive_cleared or not args.caption or not args.summary or args.run_dir or args.open_pr:
            p.error("Recording clearance requires archive clearance, caption, and summary")
        record_clearance(args.bundle,args.caption,args.summary,args.demonstration)
        print("Recorded redistribution clearance for the exact reviewed artifacts")
        return
    if args.run_dir is None:
        if args.open_pr:
            p.error("--open-pr requires a new local release commit")
        pid,_,r,_,_,_,_=checked_bundle(args.bundle)
        print(f"Verified release dossier for {pid} on {', '.join(r['runtimes'])}")
        return
    if not args.caption or not args.summary:
        p.error("A verified preview caption and revision summary are required for publication.")
    prepare(args.bundle,args.run_dir,args.caption,args.summary,args.archive_cleared,demonstration=args.demonstration)
    if args.open_pr:
        branch = pub.git("branch","--show-current")
        pid = load(args.bundle/"release.json")["public_id"]
        if (not branch.startswith("codex/") or pub.git("remote","get-url","origin") != quality.ORIGIN
                or pub.git("rev-parse","HEAD^") != pub.git("rev-parse","origin/main")):
            raise ValueError("Release branch must have exactly one replacement commit from current origin/main")
        pub.git("push","--set-upstream","origin",branch)
        subprocess.run(["gh","pr","create","--repo","phytometrics/phenopaper-colab-notebooks",
            "--base","main","--head",branch,"--title",f"Publish independently reviewed Colab revision {pid}",
            "--body","See the independent decision and any remaining limitations in the revision notes. The initial files and review history are archived."],
            cwd=pub.REPO,check=True)


if __name__=="__main__":
    try:
        main()
    except BaseException:
        pub.rollback_mutation()
        raise
