import base64
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import colab_validation as val
import quality_worker as worker
import revision_release as release
import review_handoff as handoff
import review_records as records
from test_colab_validation import events, nb
from test_quality_review import PID, SHA, png, record
import quality_review


class RevisionRelease(unittest.TestCase):
    def test_reviewer_receives_tail_of_priority_output_with_bounded_excerpts(self):
        notebook=nb(["first","second"],outputs=[[{"output_type":"stream","text":"x"*5000+"COMPLETE TEST RESULT"}],
                   [{"output_type":"stream","text":"y"*5000}]])
        rows,_,_=quality_review.evidence(notebook,priority={0},extra_text=2000)
        self.assertTrue(rows[0]["outputs"][0].endswith("COMPLETE TEST RESULT"))
        self.assertLessEqual(len(rows[0]["outputs"][0]),2450)
        self.assertEqual(len(rows[1]["outputs"][0]),450)
    def test_release_reverifies_actual_artifacts_and_independent_preview(self):
        image = png("green")
        original = nb(["print(1)"])
        draft = nb(["print(2)"])
        output = nb(["print(2)"],outputs=[[{"output_type":"display_data","data":{"image/png":base64.b64encode(image).decode()}}]])
        history = events(["print(2)"])
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            run = folder/("colab-"+"a"*24)
            run.mkdir()
            (folder/"draft.ipynb").write_bytes(draft)
            source = record(original,None,True)
            source["model"] = "opencode/gpt-6.2-sol"
            source["result"]["findings"][0]["cells"] = [0]
            after = record(output,image,False,original)
            after["model"] = "opencode/gpt-6.3-astra"
            val.durable_json(folder/"before.json",source)
            val.durable_json(folder/"after.json",after)
            e = val.verify_output(draft,output,history,"CPU",0)
            val.durable_json(run/"attempt.json",{"runtime":"CPU","phase":"finished","failure":None,
                "draft_sha256":val.sha(draft),"cli_exit_code":0,**e})
            (run/"candidate_output.ipynb").write_bytes(output)
            (run/"cells.jsonl").write_bytes(history)
            (run/"stop.log").write_text("[colab] Session terminated.")
            (run/"exec.log").write_text("local CLI output")
            report = {"status":"validation_passed","public_id":PID,"source_commit":SHA,"draft_sha256":val.sha(draft),
                "review_record":str(folder/"before.json"),"runtimes":{"CPU":{"attempt":run.name,**e}}}
            val.durable_json(folder/"validation.json",report)
            entry = {"compute":"CPU"}
            summary=release.gather(folder,PID,entry,original,None,source,SHA)
            d,r,hw,runs,executed,i,preview,cell=summary
            out=folder/"bundle"
            release.bundle(out,pid=PID,entry=entry,draft=d,report=r,hardware=hw,runs=runs,output=executed,index=i,
                           preview=preview,cell=cell,before_path=folder/"before.json",after_path=folder/"after.json")
            with patch.object(release.quality,"source",return_value=(entry,original,None)):
                self.assertEqual(release.checked_bundle(out)[4],output)
                release.record_validated_asset_clearance(folder,"Reviewed preview","Verified revision",None)
                self.assertEqual(release.checked_clearance(out)["summary"],"Verified revision")
                m=release.load(out/"release.json")
                val.durable_json(out/"release.json",{**m,"preview_sha256":"0"*64})
                with self.assertRaisesRegex(ValueError,"does not match the verified dossier"):
                    release.checked_clearance(out)
                val.durable_json(out/"release.json",m)
                release.record_clearance(out,"Reviewed preview","Verified revision",None)
                self.assertEqual(release.checked_clearance(out)["summary"],"Verified revision")
                reviewed = (out/"after.json").read_bytes()
                (out/"after.json").write_bytes(reviewed + b"\n")
                with self.assertRaisesRegex(ValueError,"does not match the verified dossier"):
                    release.checked_clearance(out)
                (out/"after.json").write_bytes(reviewed)
                (out/"preview.png").write_bytes(png("red"))
                with self.assertRaisesRegex(ValueError,"independent pass"):
                    release.checked_bundle(out)
            with self.assertRaisesRegex(ValueError,"every original runtime"):
                release.evidence(folder,report,{"compute":"CPU + T4 GPU"},draft)

    def test_release_uses_only_the_requested_scope_override(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            entry={"title":"Example study","compute":"CPU","demonstration":"Previous description"}
            result={"result":{"summary":"Independent pass"}}
            verified=(PID,entry,{"finished_at":"2026-12-09T00:00:00+00:00"},root,b"exact reviewed bytes",2,result)
            for override, expected in ((None, "Previous description"), ("Fixed-scope revision", "Fixed-scope revision")):
                run=root/("old" if override is None else "new")
                run.mkdir()
                with patch.object(release,"checked_bundle",return_value=verified) as checked, patch.object(release.pub,"publish") as publish:
                    release.prepare(root,run,"Matched preview","Revision notes",True,demonstration=override)
                checked.assert_called_once_with(root)
                args=publish.call_args.args[0]
                self.assertEqual(args.demonstration,expected)
                self.assertEqual(args.after_review,root/"after.json")
                self.assertEqual((run/"deliverables"/f"{PID}.ipynb").read_bytes(),verified[4])

    def test_release_handoff_checks_the_next_version_and_current_assets(self):
        initial, revised = nb(["print(1)"]), nb(["print(2)"])
        old_png, new_png = png("red"), png("green")
        with TemporaryDirectory() as tmp:
            repo=Path(tmp)
            def git(*args,**_):
                return subprocess.check_output(["git","-C",str(repo),*args],text=True).strip()
            def write(path,data):
                target=repo/path
                target.parent.mkdir(parents=True,exist_ok=True)
                target.write_bytes(data)
            def manifest(entry):
                write("publication.json",json.dumps({"schema_version":1,"notebooks":[entry]}).encode())
            ipynb,preview=f"notebooks/{PID}.ipynb",f"assets/previews/{PID}.png"
            entry={"public_id":PID,"title":"Example study","validated_on":"2026-12-09",
                   "compute":"CPU","generation":None,"notebook_version":1}
            git("init","-q","-b","main")
            git("config","user.name","Fixture")
            git("config","user.email","fixture@example.org")
            git("remote","add","origin",quality_review.ORIGIN)
            write(ipynb,initial)
            write(preview,old_png)
            manifest(entry)
            git("add",".")
            git("commit","-qm","Initial notebook")
            base=git("rev-parse","HEAD")
            git("update-ref","refs/remotes/origin/main",base)
            before,after=record(initial,old_png,True),record(revised,new_png,False,initial)
            before["model"], after["model"] = "opencode/gpt-6.2-sol", "opencode/gpt-6.3-astra"
            before["source_commit"]=after["source_commit"]=base
            before["result"]["findings"][0]["cells"]=[0]
            records.archive_revision(repo,entry,initial,old_png,revised,before,after,base,"Verified revision")
            path=records.record_path(repo,after).relative_to(repo).as_posix()
            version={**entry,"notebook_version":2,"review":{"status":"revised","record_path":path,
                "notebook_sha256":val.sha(revised),"preview_sha256":val.sha(new_png),
                "initial_notebook_path":f"archive/{PID}/initial.ipynb",
                "revision_notes":f"archive/{PID}/README.md#revision-{val.sha(revised)[:12]}"}}
            write(ipynb,revised)
            write(preview,new_png)
            manifest(version)
            git("add",".")
            git("commit","-qm","Reviewed replacement")
            with patch.object(quality_review,"REPO",repo),patch.object(handoff,"git",side_effect=git):
                handoff.verify_release(base,git("rev-parse","HEAD"),PID)
                write(preview,png("blue"))
                git("add",preview)
                git("commit","--amend","--no-edit","-q")
                with self.assertRaisesRegex(ValueError,"preview.*agree"):
                    handoff.verify_release(base,git("rev-parse","HEAD"),PID)

    def test_revision_stages_claim_without_leasing_extra_reviews(self):
        now=1796769990
        with TemporaryDirectory() as tmp:
            db=worker.connect(Path(tmp))
            worker.sync(db,{PID:("1"*40,None,"2026-12-09")},SHA,now)
            with db:
                db.execute("UPDATE versions SET review='revise',revision='validation_passed'")
            self.assertEqual(worker.claim(db,"review",now)["revision"],"validation_passed")
            self.assertIsNone(worker.claim(db,"review",now))
            with db:
                db.execute("UPDATE versions SET revision='repair_queued'")
            self.assertEqual(worker.claim(db,"revision",now)["revision"],"repair_queued")
            self.assertIsNone(worker.claim(db,"revision",now))
            db.close()

    def test_remove_only_legacy_allocation_holds(self):
        with TemporaryDirectory() as tmp:
            db=worker.connect(Path(tmp))
            worker.sync(db,{PID:("1"*40,None,"2026-12-09")},SHA,10)
            with db:
                db.execute("UPDATE versions SET revision='awaiting_validation',message='Daily Colab allocation limit reached',defer_until=20")
                db.execute("INSERT INTO meta VALUES('validation-hold-until','20')")
                db.execute("INSERT INTO meta VALUES('review-hold-until','40')")
            worker.remove_legacy_validation_gate(db)
            self.assertEqual(db.execute("SELECT key FROM meta WHERE key LIKE '%hold%'").fetchall()[0][0],"review-hold-until")
            self.assertEqual(db.execute("SELECT defer_until FROM versions").fetchone()[0],0)
            db.close()

    def test_only_a_metered_reservation_can_release_budget(self):
        with TemporaryDirectory() as tmp:
            db=worker.connect(Path(tmp))
            worker.sync(db,{PID:("1"*40,None,"2026-12-09")},SHA,10)
            row=db.execute("SELECT * FROM versions").fetchone()
            first=worker.reserve(db,row,300,1000,3000,500,10)
            uncertain=worker.reserve(db,row,200,1000,3000,500,10)
            astra=worker.reserve(db,row,700,1800,3000,1800,10)
            self.assertTrue(worker.reconcile_charge(db,first,300,100,"gpt-6.2-sol",45,1))
            self.assertFalse(worker.reconcile_charge(db,first,300,100,"gpt-6.2-sol",45,1))
            with self.assertRaisesRegex(ValueError,"configured rates"):
                worker.reconcile_charge(db,astra,700,100,"gpt-6.3-astra",45,1)
            self.assertTrue(worker.reconcile_charge(db,astra,700,400,"gpt-6.3-astra-fixture",45,1))
            self.assertEqual(dict(db.execute("SELECT id,micros FROM reservations")),{first:100,uncertain:200,astra:400})
            db.close()


if __name__=="__main__":
    unittest.main()
