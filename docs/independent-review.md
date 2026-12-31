# Independent Colab review and revision on DGX

The existing production authoring queue continues to create new notebooks. Run quality work on DGX in a **separate clone of the public notebook repository**, with the normal Colab queue and publication checkout left alone. Use the publisher's existing Pillow dependency. A trial contains 24 verified notebooks (six from each heuristic cohort) and at most six GLM revision attempts. Cohorts are provisional classifications, not quality judgments. Include three flagged examples per cohort when available and sample the remainder deterministically.

## Review the pinned publication

1. Fetch main from the public repo and pin its full SHA. Save the output of `python3 tools/quality_review.py pilot --commit COMMIT` to the operator's private run folder. Review only the entries from this list. Before sending any images or paper excerpts, check redistribution and external processing permissions. Only use published notebook content and permitted primary evidence with section/page labels. Keep all source payloads, samples and weights in Colab.
2. On DGX, the reviewer reads the existing owner-only OpenCode **Console** (formerly Zen) API credential. It does not read the Go credential, require a separate OpenAI key, or expose the Console key to the isolated OpenCode subprocess. The default model is `gpt-6.2-sol` with `medium` reasoning effort. Run `quality_review.py vision-canary --commit COMMIT --public-id p-ID` on an approved public preview first. Confirm the response describes the actual illustration and reports token usage before running the pilot.
3. Review requests use Console's Responses endpoint. The worker reserves conservative text, image and completion estimates in the owner-only ledger at `~/.local/state/phenopaper-colab-review-budget` before each request. It stops at the cumulative $5 ceiling. Keep that ledger across the canary, pilot and re-reviews. Failed and ambiguous requests still reserve their allowance. The default Sol reserve uses the published rates within the capped input size ($2 input / $10 output per million); pass verified reserve rates explicitly for a different model. For an explicit Astra low trial use `--model gpt-6.3-astra --input-usd 8 --output-usd 40` at the verified short-context rates. This is a local spending guard, not a provider billing cap.
4. Review summaries are written to a private output root. The tool never sends the local environment to the agent, reads only the pinned public notebook and provided public evidence, disables model tools, and makes at most one upstream request per invocation. It never runs notebook code or publishes. The batch option `stage-reviews --queue-state STATE_DIR --limit N` selects current completed first-review records from the read-only queue. Use a clean `codex/` branch at the latest GitHub main, inspect the generated diff, and publish through a PR. See [the public manifest contract](../PUBLISHING.md#reviewed-revisions).

```sh
python3 tools/quality_review.py review --commit COMMIT --public-id p-ID \
  --send-public-images --public-evidence PUBLIC_EXCERPTS_WITH_LOCATORS.txt \
  --output-root PRIVATE_RUN
```

Omit `--send-public-images` if approval for the images is missing and leave visual assessment open. Omit `--public-evidence` if no eligible primary excerpts are available; a claim of paper-level performance cannot pass on that input. Cached results are keyed by notebook hash and checked against model, rubric, origin commit, preview and evidence. The generation model comes from the publication manifest when recorded. Historical unrecorded model provenance remains unknown.

## OpenCode source editing and historical pilot

All scheduled initial edits and repairs use the native OpenCode editor. Pilot enrollment is only for tracking and selectively revisiting older failures. The pilot enrolls exact current versions that previously failed patch generation
or a completed independent re-review. Run `python3 tools/revision_pilot.py`
on DGX for the read-only ten-version preview. Each selected version is checked
against its pinned review and, when available, its fresh execution and re-review.
Enroll the resulting exact version IDs with
`python3 tools/revision_pilot.py --enqueue VERSION ...`. The enrollment and
requeue share a transaction and retain the prior candidate and review evidence.
Use `python3 tools/revision_pilot.py --status` to observe the cohort.

All versions use a local OpenCode editing agent in a read-only Docker
container (the cached node:22-bookworm image), with a writable directory containing
only notebook cell source files. The agent reads reviewed findings and permitted
primary evidence with locators. The shared DGX admission helper covers each
editing session. The authoring container has no notebook execution tool, host
credentials or dataset access. Its provider is the existing local GLM endpoint.
The host reconstructs the notebook and applies the existing URL, dependency,
syntax, credential and source checks. A rejected draft receives the preflight
feedback for a second edit attempt. Each enrolled version can use at most two
rounds of execution/re-review repair. A nested repair directory preserves each
previous draft and its exact validation evidence. The publication decision uses
the existing fresh-run and independent review requirements.

Evaluate the pilot's accepted source edits, execution passes, independent passes
and completed releases before broadening enrollment. The established daily and
monthly review spending caps apply to the pilot.

The review packet combines saved text output fragments in their original order.
When a cell exceeds its bounded evidence budget, both its beginning and end
remain visible with an explicit clipping marker. The extra text budget is shared
among review-cited cells. This preserves completion receipts and checksum or
paired-input logs that arrive after progress messages. A pilot candidate whose
prior review lacked those excerpts may be re-reviewed using its exact existing
execution evidence with `python3 tools/revision_pilot.py --retry-output-evidence VERSION`.
The new packet has a distinct cache and a separately accounted review request.

## Revise and validate

1. For up to six selected actionable reviews, run `quality_review.py revise --commit COMMIT --public-id p-ID --before-review REVIEW.json --candidate PRIVATE_RUN/candidate.ipynb`. Run one at a time. It uses the installed DGX `spark-local/GLM-5.3-Flash` endpoint and existing Colab admission helper. The model uses isolated read and edit tools for cited cell files. It receives no credentials or shell access. It cannot replace the public notebook. Inspect the diff before any execution. If the fix requires new source assets or restructuring, use the same DGX Colab authoring workflow with the review findings and the repository's provider-download rules.
2. Use the existing fresh Colab validation workflow, including its owned session names, compute requirements and log capture. Run the entire proposed notebook. Keep scientific code execution, downloads and model weights in Colab. Start only the runtimes required for the original supported paths; if T4 is unavailable, keep the current publication. Put the saved executed notebook, execution logs, paper API metadata and report into the existing publisher run-directory layout.
3. Extract the exact saved PNG chosen for publication with `quality_review.py extract-preview EXECUTED.ipynb INDEX REVIEW.png`. Run the reviewer on the candidate with the same model and the original review, adding `--candidate EXECUTED.ipynb --candidate-preview REVIEW.png --before-review REVIEW.json`. The candidate must have the same bytes that the publisher will validate and ship.
4. Prepare a fresh `codex/` release branch at current public origin/main, using a complete checkout for publication. Use the normal `publication.py publish` arguments with `--replace --before-review REVIEW.json --after-review PASSED.json --revision-summary "WHAT CHANGED" --archive-cleared`. Set archive clearance only after checking that the original notebook and preview are safe to keep publicly. This makes one local commit of the verified revision, its review records, the report links, and the first archived notebook and PNG. It does not push. Open a PR and check that the old notebook still matches the reviewed base before merging. Do not force-push or overwrite unrelated publications.
5. The current GitHub manifest and URLs are updated together. PhenoPaper's public notebook index reads that manifest. Its D1 fallback remains the historical registration if the manifest is unavailable; the review workflow does not fabricate a new queue lease, re-register old jobs, send a new-paper notification or write to D1. The archive is not in the publication manifest and does not count as a current notebook. Check that the public links and saved preview resolve after merge.

Before expanding by 25, compare eight pilot reviews against human judgments: no missed critical issue and at least seven agreements on whether revision is needed. Do not count insufficient-evidence cases as passed revisions.

Reference: [OpenCode Console models and pricing](https://opencode.ai/docs/console/models).

## Continuous review and one-slot GLM revision on DGX

The user services `phenopaper-colab-quality-review.service`,
`phenopaper-colab-quality-revision.service` and
`phenopaper-colab-quality-validation.service` use versioned public repository worktrees
under `~/src/` on DGX, independently of the production authoring service.
The review worker fetches GitHub main once per three minutes while running. Only
manifest-listed notebooks enter the queue. It identifies each version by notebook
and preview Git objects and the rubric/model, imports already published reviews,
and gives new or changed versions priority over historical backfill. A metadata-only
commit or restart does not create duplicate work. Public notebook source and saved
figures are the only paid model input. There is no D1 polling or write.
Revision and execution validation confirm the active queue's source commit before
leasing a job. A worker in another checkout fetches trusted GitHub main when its
history is behind. A fetch outage leaves its jobs queued for the next poll.

The default caps are $1 per UTC day, $15 per UTC calendar month, and at most $0.35 of
the daily allowance for backfill. The rest is reserved for newly published or changed
notebooks. The review worker charges the conservative reservation before the request,
even for unknown outcomes; interrupted or rejected jobs are visible as requiring attention.
To change limits, use a user systemd drop-in to replace the review service's `ExecStart`
with the same command and add the `--day`, `--month` and `--backfill` values in
millionths of a US dollar. No key is written into either unit.

The live DGX review service sets `--day 2000000 --month 15000000 --backfill 750000` as of 2026-12-13 ($2 per UTC day,
$15 per UTC month, and $0.75 per UTC day for historical first reviews).
The daily allowance resets at 09:00 JST. The worker reserves a maximum
before each request and reconciles successful Sol responses against their
token receipts. A conservative reservation can defer the next request
before the recorded usage reaches the limit.

Drain the review worker before changing its service arguments. An existing
budget deferral is stored in the local queue and survives a restart. On a
cap increase, verify the exact budget reason and available daily and monthly
headroom before reopening a deferred review. Keep prior reservations and any
provider or credential holds. Review slots rotate through an executed revision,
a new or changed notebook, another executed revision, and a historical notebook.
Empty or deferred queues are skipped. The worker saves the next slot only when
it reserves a paid request, and restores it after a restart.
Re-reviews use the shared daily and monthly allowance. Historical first reviews
retain their existing daily sub-limit.

One revision process consumes actionable reviews in severity order. It uses one
of the existing Colab GLM admissions while editing or checking source. It never reserves idle
GLM capacity or expands the common three-session limit. OpenCode runs a fresh isolated editing session
per finding in priority order, even when findings share a cell. Each finding
retains all of its linked cells. The next session starts from the validated
source including prior edits. Existing multi-finding checkpoints keep their
completed groups and split only their remaining work. The editor reads the evidence and calls file tools. Python
reconstructs the notebook, rejects edits outside the current targets and checks
source, URLs, dependencies, syntax and unattended execution requirements.
A rejected edit gets one clean retry with preflight feedback. There is no
fallback to a JSON patch generator. Structured local requests remain for
read-only feasibility screening and explicitly requested scope descriptions.
Only Colab CLI executes the proposed notebook. The final decision still
requires a separate review of its real outputs by Sol medium.

### Revision and scope checks

Assess the declared scientific objective. An inference demonstration does not
need a new training study. Prefer an explicit limitation or a supportable claim
when the finding permits one. Preserve unsupported material claims as failures.
If the local feasibility check identifies a mandatory unavailable source,
restricted data, new external experiment or unsafe operation, it must cite the
actual change or acceptance text. The version waits in `needs_evidence` with
its finding index and reason. It keeps its existing public review. A keyword
alone cannot block an edit. Ambiguous decisions proceed to normal validation.

The revision worker performs one native edit pass over the actionable independent
findings or observed runtime errors. It does not create extra narrative findings,
pay for a draft critique or run a GLM self-review. Keep the existing catalog
description unless the review asks for a change. Check that every targeted
finding has a net source change in at least one cited cell. This is only a
routing check. A verified fresh run and an independent review of the complete
executed notebook, figures, both languages and prior findings decide acceptance.
Source-only checks cannot grant a pass. No change to the two-repair limit,
shared runtime admission, review budget, clearance or publication checks.

Use `python3 tools/recover_advisory.py` for a read-only preview of unexecuted
native drafts stopped solely on extra advisory findings. After inspecting
the exact versions, `--enqueue VERSION ...` queues up to four once. Never
requeue ambiguous executions or paid calls. The draft, source and review
must still match at validation. These candidates go through the same full
execution and independent gate.

Each validated task is saved atomically in the private local progress file.
Its cursor binds the round, source, expanded findings and task order. On
a bounded local retry, the saved draft must pass preflight before the next
task begins. A partially written file from an interrupted container is never
accepted. A healthy server after an editor timeout allows the existing
five-minute deferred retry without suspending other notebooks. A worker crash
with an uncertain outcome still requires reconciliation.

Markdown and small presentation edits use low. Execution, training, larger
code changes and code retries use high. No xhigh calls are made. Each isolated attempt
allows 16 steps, 15 minutes and 12,288 tokens per step. Automatic compaction
and pruning are enabled within each session. Durable task progress is independent
of conversation history. Logs include round, task, effort, attempt and observed
session event counts. Never log prompts or cell contents. Read-only checks use
low and 6,144 tokens. Admission is released between tasks.

The existing 20-version pilot accepts an explicit
version for an older syntax rejection on a repair only when the prior executed
draft and review still match and the repair contains only a screening checkpoint.
All source, execution and independent review checks still apply.

During authoring, a static check flags a renamed literal column in rows
appended for a DataFrame when a summary dictionary still reads both names
on the same variable. The diagnostic supplies cell and line numbers without
copying data. It does not execute code or replace fresh Colab validation.

For verified re-reviews, distribute the existing 11,000 extra output
characters among cited cells first. Short logs release space to longer ones.
Only remaining space goes to other outputs. Keep the prompt byte cap and
mark clipped text. Output evidence version 3 uses a separate cache.

For legacy drafts stopped before execution, the first repair targets only
unresolved finding indexes if the preflight and saved draft metadata agree
on the reviewed version and indexes. Corrections remain subject to the full
post-execution review, including findings previously marked resolved. New execution
errors and independent re-review findings take precedence over legacy hints.

Before authoring, hold a mandatory request to supply absent primary passages
or to replace an embedded adaptation with a newly downloaded, verified author
script when the reviewed evidence explicitly establishes the gap. These checks
apply when no primary packet is attached and no alternative is offered. Record
the finding index and reason as needs_evidence. This does not confer a pass.
For new reviews, allow narrower claims when the core objective is preserved.

For earlier response-format failures, preview with
`python3 tools/retry_local_stage.py` on DGX. With the revision worker drained,
use `--enqueue VERSION ...` for up to five selected version hashes. This is
a one-time transactional recovery for the two previous format errors only.
It preserves existing artifacts and never selects a paid review for retry.

The scope proposal goes to independent review with the fresh execution.
A scope change selects a separate cache. The release manifest binds the
reviewed text to the pass record. The publisher rejects any later replacement
of that description. Existing released bundles retain their original workflow.
No local check substitutes for execution, independent review or release checks.
Inspect local_rounds and source_checks in revision.json for draft diagnostics.

For a bounded retry of earlier rejected versions, preview the exact cohort
using revision_pilot.py and enroll selected version IDs as described above.
Keep prior terminal results outside that cohort intact.

A local relay or gateway outage leaves
the affected job for inspection and pauses revision claims for ten minutes.
If the local gateway refuses the TCP connection before submission, the
original revision or repair returns to its queue and waits through the same
pause. A longer existing pause takes precedence.
There is no repeat Console charge or D1 traffic from revision attempts. Each candidate is an
unexecuted notebook under
`~/.local/state/phenopaper-colab-quality/candidates/<public_id>/<version>/draft.ipynb`;
`revision.json` records both digests, the source review, edited cell indexes,
attempt count, and explicitly unresolved review findings. It enters
`awaiting_validation`. The separate validation worker takes one draft at a time,
without GLM admission or D1 access. It uses the installed Colab CLI and the same
DGX allocation guard as original authoring. It runs the exact draft in a new owned
session for every runtime in the original publication's compute field (CPU, T4,
or both). The author and validator share at most two active Colab sessions. Validation
has no default daily cap; the optional `--validation-daily` is independent of this
shared limit. Temporary capacity refusals defer validation. A service-unavailable
response during allocation also defers validation once cleanup is confirmed.
Both responses count toward the existing three-refusal limit. New shell, dependency, dynamic
execution or private access requirements are routed for manual inspection instead
of being executed unattended.

The worker stores a per-draft `validation.json`, CLI logs, the executed notebook and
cell history under the same private candidate directory. It checks the actual
hardware, all code cell sources and execution events, and error outputs, even
when the CLI exits zero. The local execution wrapper exits promptly on a
verified kernel disconnect even if the Python client's threads remain active.
The worker exports available history. It stops only its own named runtime, never blindly
resubmits interrupted code, and keeps the published notebook and initial archive
unchanged. A confirmed code-cell exception can trigger an evidence-led OpenCode
repair in a new draft directory, then another complete run. A confirmed Rscript failure
where the fitted model lacks an `nobs` method uses this same repair allowance.
The worker gives OpenCode a fixed summary of the error and the failed cell.
At validation startup, older failures can use the allowance if the saved output
matches the current candidate and its Colab attempt finished with cleanup
confirmed. An uncertain transport outcome,
unconfirmed cleanup, or unsupported execution setup does not submit more code.
An execution result is not a scientific pass. The reviewer prioritizes exact
executed candidates under the existing daily/monthly Console budget and checks
every original finding. Verified completed token receipts release unused parts
of their budget reservation. Unknown outcomes remain fully reserved.
Re-review sees the checked fresh-run receipt, saved preview locator, and longer
bounded excerpts from the cells cited by reviewers. The four-image limit stays
the same. Attach the selected preview and cover the previous visual findings
before including extra figures from an earlier cell. For a repaired candidate,
carry forward actionable findings from its prior independent re-review and
prioritize saved PNGs from cells explicitly named in visual findings.
Preserve any proven filenames
and report cells containing saved PNGs omitted by the attachment limit. For imaging
reproductions, prefer a single matched input/prediction panel with scan IDs and
counts from the measured run over unrelated raw and prediction galleries.
Oversized and undecodable PNGs are reported as unavailable. Review can continue
with the other safely decoded figures and retains any actual lack of visual evidence.
The full private logs are kept locally and are not sent to Console.
Execution failures and re-review findings share a maximum of two additional repair drafts per version.

When a finding depends on a paper table, figure, or method section, attach a
version-bound primary evidence record under the owner-only DGX quality state at
`paper-evidence/<public-id>/<queue-version>.json`. Record `public_id`, `doi`,
`original_sha256`, and `items`. Each item has a public HTTPS `url`, a precise
`locator`, the source's reuse `permission`, and a short `summary`. Use the
published version and independently verified primary sources. The revision and
re-review workers include the supplied locators in their OpenCode inputs. A
re-review uses a distinct cache for each evidence digest and records that digest.
The local evidence file stays on DGX.

A pass writes a private, digest-verified `release/` dossier. Missing previously saved
images or tables are flagged even when the code ran. New automatic
review records stay separate from the live publication checkout, under
`~/.local/state/phenopaper-colab-quality/review-runs/`; publish only sanitized
records via `stage-reviews`. Neither daemon pushes public changes.

### Publication on DGX

Enable only one publisher. The DGX user timer `phenopaper-colab-publish.timer`
runs the matching oneshot every five minutes after completion. Pin both
WorkingDirectory and --dgx-checkout to the reviewed worktree. Use the existing
DGX gh account for this notebook repository only. Disable the old Mac handoff
before enabling the timer. Inspect with `journalctl --user -u phenopaper-colab-publish`.
For a dry run replace --merge-verified with --prepare-only.
Staging and verification share the local repository. The job uses
`--on-dgx --include-reviewed-releases --merge-verified`. It writes
a local Git ref under `refs/phenopaper/verified/` after validating the commit.
A later run can resume only that same head. It requires a non-draft
same-repository PR on main, clean GitHub merge status, no outstanding review
requirement and the exact original parent. The merge is pinned to the verified
head. A changed main retires the stale verified export for rebuilding on the
next cycle. Missing receipts, changed heads and multiple pending exports need
inspection. Never mint a receipt from a PR name. Code changes stay manual.
To revert to manual publication, disable the publication timer. If GitHub main moves during export, the next run stages from the
new tip. If an open PR conflicts with a newer publication, inspect and close the
conflicting export so the next run can rebuild it. Use the release dossier steps
below for publishing revised notebooks and previews.

In manual mode the handoff also recognizes a sole conflicting generated first-review PR. It
verifies that earlier export, stages and verifies a new export on the current
publication tip, and closes the superseded PR only after the replacement exists
and the old head still matches. Release PRs and nonconflicting exports continue
to use the ordinary review workflow.

After verifying redistribution conditions, record clearance on DGX with
`python3 tools/revision_release.py --bundle PRIVATE_RELEASE --archive-cleared
--record-clearance --caption "..." --summary "..."`. Add `--demonstration` if the
public scope needs updating. Clearance applies to the dossier and its two exact
review records. While a completed Colab run awaits re-review, the operator may
use `--validated-candidate PRIVATE_CANDIDATE --archive-cleared --caption "..."
--summary "..."` to approve redistribution of its exact original and executed
notebook and preview. The approval applies only if those same bytes then pass
independent re-review. `handoff --include-reviewed-releases` offers a cleared replacement
before exporting first reviews. `handoff --reviewed-releases` runs the replacement
check separately. The publisher validates the commit, exact notebook and preview hashes,
incremented manifest version, and links before opening a PR. The signed-off dossier
and local clearance remain on DGX. Merge the PR after reviewing the public changes.

The release check reports the paper IDs awaiting clearance, with invalid
clearance, with a changed published version, or with release evidence that failed
verification. It can pass over those candidates to offer another verified
release. When none can be offered, the scheduled handoff can still export
completed first reviews.

### Cost and limited replacements

Reserve at most two paid independent re-reviews per source notebook and
preview version. The first review and local edits are separate. Existing
reservations count even if a response was lost. A new month does not reset this
limit. During a drain, run `python3 tools/limited_backfill.py` to inspect stored
rejections, then use --apply to build eligible dossiers without a model call.

A limited replacement requires two distinct rejected candidates for that
source, fresh verification of all required Colab execution evidence, and
redistribution clearance. At least one previously failing axis must pass.
Only normal-priority visualization findings may remain. Require execution
and images to pass and training to pass or be inapplicable. Exclude performance
claims and insufficient evidence. Retain the revise decision. A deterministic
markdown notice precedes the original cells. Removing it restores the exact
executed SHA-256. The manifest's notebook hash covers the warning as published.
The limited status counts separately from passes and prevents re-queueing
the replacement as a new notebook.

Keep the `release/` dossier and raw Colab logs on DGX. From a clean, full
publication worktree on a separate `codex/` branch at current origin/main, run
`python3 tools/revision_release.py --bundle PRIVATE_RELEASE` to reverify all
runtimes and the exact independent pass. After inspecting the original and selected
previews for redistribution, run it again with `--run-dir EMPTY_PRIVATE_DIR
--caption "..." --summary "..." --archive-cleared`. The publisher preserves
authoring provenance, the first notebook/preview and the review records in one
local commit. If the old catalog description no longer matches the reviewed
notebook, set `--demonstration` to a concise description of the executed scope.
This does not change the required runtimes or the independently reviewed bytes. Use the DGX handoff to verify and publish the commit.
Keep private dossiers on the host.

Read current counts, budget reservations and pending items from the review unit's
current worktree on DGX.

```sh
review_root=$(systemctl --user show -P WorkingDirectory phenopaper-colab-quality-review.service)
python3 "$review_root/tools/quality_worker.py" status
journalctl --user -u phenopaper-colab-quality-review -u phenopaper-colab-quality-revision -u phenopaper-colab-quality-validation
```

Before updating this dedicated runtime, send SIGUSR1 to its main processes via the
local service manager and wait for them to finish the current job and exit successfully.
Prepare a separate worktree at the reviewed merge SHA and verify its origin.
After the affected units drain, point their user systemd drop-ins to the approved
worktree, run `systemctl --user daemon-reload`, and resume the previously active units.
The Atlas `colab-admission` scope must already
be deployed before enabling validation. Keep other producers and any existing
manual pauses intact.

At startup, validation can recover a legacy provisioning failure when the
latest attempt for the exact draft records a Colab 503, confirms cleanup of its
owned session, and contains no execution evidence. Earlier 503s for that draft
count toward the existing allocation limit. The initial operator backfill had
already recorded those same attempts. For its candidates, recovery requires a
newly confirmed 503 and counts each saved attempt once. The recovery preserves
validation holds and leaves the execution and cleanup logs available for inspection.

Check `WorkingDirectory`, `ExecStart`, and `DropInPaths` before every update.
Validation can stay on an earlier compatible worktree while review and revision
are updated. Keep every worktree still used by a unit or the Mac handoff.

### Local relay interruption

If the local OpenCode connection times out after the authenticated Console
request completes, the review worker can validate and store that same complete
response. It does not retry the request, infer a result from partial output,
or change failed GLM revision handling. Without a complete provider response,
the review remains in attention and the existing publication is untouched.
The review worker keeps a completed provider response and its exact input
fingerprint in an owner-only folder before validating public text. The same
authenticated result can be recovered without a second model request. The
private receipt is never a public review record.

### Isolating individual notebook failures

Only a shared Console credential failure or a provider HTTP 401, 403, 429 or
5xx triggers the one-hour provider hold. Daily, monthly and backfill reservation
limits still apply. A suspected credential in notebook content or paper evidence
blocks that version locally. Never retry it blindly. Oversized packets first
shorten saved text excerpts, keeping both ends and a clipping marker. The
reviewer still receives all cell sources and the same image locators. When
complete source cannot fit, the version needs operator attention.

For repairs, prioritize current findings and include every earlier condition in the post-execution review. Cells that cannot be inspected
are marked read_only. preserve_lines gives one-based inclusive ranges for shell
commands and sensitive calls. These hints do not grant execution permission.
Every draft still requires host preflight, a fresh Colab run, independent review
and the existing release checks.

### Owner policy for public repository examples

For the free Colab collection, a missing license file by itself does not block
reuse of the authors' published repository examples. Check the original and
executed notebook, stored figures and both previews against the pinned repository
and asset paths. Exclude direct paper extractions, unclear provenance and explicit
restrictions. Keep attribution and existing notices. A repository link alone
cannot establish the origin of an image.

Repository examples include the authors’ official demo files hosted externally
when the pinned repository documentation or its linked example identifies the
download. Record the documentation path, external provider, archive or file ID,
sample path and corresponding notebook outputs in the locator. Check that the
download used by both notebooks matches the example. The same exclusions apply
to externally hosted samples. Unrelated third-party datasets are outside this
policy.

For confirmed repository examples under this definition, use `tools/repository_reuse.py --bundle
RELEASE --repository OWNER/REPO --commit FULL_SHA --locator ASSET_PATH
--confirmed-repository-assets-only --caption CAPTION --summary SUMMARY` on DGX.
This records an owner publication decision with exact hashes and source evidence.
It does not assert a license grant. Preserve any prior redistribution investigation.
The existing handoff verifies execution, independent review, preview and archive
before publication. Leave both the decision and dossier on DGX.

### Recovery and final review evidence

Preview single outstanding noncritical rejections with `python3 tools/recover_single_finding.py`. After checking the displayed versions, `--enqueue VERSION ...` can return up to ten to the normal repair queue once if the prior successful run, review and remaining repair allowance are verified. It never overwrites an edit, extends the two-repair limit or enqueues a paid request directly.

Selected single-finding recoveries go first within the repair queue. For newly reviewed notebooks, preserve pilot and critical priority and prefer fresh versions, then one-finding edits within those groups. The feasibility screen still runs first.

Evidence v5 bounds each detailed review image to 135,000 bytes before base64 transport. PNGs under the bound remain lossless. Larger images use an adaptive JPEG copy. The original run PNG, preview and artifact hashes remain unchanged. The optional check logs a sanitized failure category. Missing or ambiguous provider responses retain the existing reservation.

The same Markdown ships after successful execution. Describe checks and point to output cells using wording that remains valid on either side of the run. Reject newly introduced English or Japanese statements that the current revision is pending execution. Keep unverified calibration, training and evidence limitations explicit. Never rewrite the executed notebook after validation.

Console JSON mode requires the word JSON in the instruction independently of notebook content. All Console requests check for it before reserving funds. The reservation uses the actual requested completion ceiling (4096 by default, at most 4096). Draft feedback explicitly limits change and acceptance to 8–450 characters each. Discard an overlong correction whole and count it in overlength_issues while retaining complete valid siblings. An entirely overlong list is unavailable, never an empty successful critique. Invalid evidence locations and unsafe content still fail closed. Do not resend ambiguous earlier requests or release unmetered funds.

### Focused repairs during idle periods

Each OpenCode edit receives the other acceptance criteria as preservation constraints.
Only the current batch determines editable cells. Re-review checks equivalent fixes
against executed evidence. Styling preferences alone do not block release. Material
errors, misleading previews and unsupported claims still block publication.

When editing is idle and neither downstream queue has a waiting draft, the continuous revision worker checks active versions
in rereview_attention. It verifies the saved execution and independent revise
decision and admits one candidate with one or two noncritical findings at a time.
The ordinary allowance is two repairs with evidence checks. A focused-retry marker
prevents repeated admission of the same version. Fresh Colab validation and an
eligible independent decision are still required before publication.

After those attempts, the idle worker can authorize one additional edit per version
for one or two noncritical, locally actionable corrections on a verified run.
The evidence-edit marker limits this to one extra repair. Never remove the core
objective to pass. Preserve the original claims for comparison, identify local
adaptations, and correct both the catalog scope and notebook when necessary.
If that edit passes Colab but independent review identifies locally actionable
issues entirely outside the preceding findings' cells, one new-issue marker
allows a fourth scientific repair. Overlap, missing review history or an unresolved
external requirement prevents this extension. All workers and the remote handoff
must use the five-level candidate lookup. New evidence takes priority over edits.

If approved primary evidence arrives for a previously reviewed execution without
it, verify the prior decision and use the same executed bytes for one independent
review with the new evidence digest. The evidence-review marker prevents repeated
admission. New edits always require fresh validation. Count normalized saved
decisions separately from raw provider responses.

Valid review locations spanning more than twelve cells are split into bounded findings. Invalid indexes remain ineligible. No review can pass through locator normalization alone.

The OpenCode Console relay limits each TCP address attempt to four seconds before TLS. It retains the full response timeout, validates the original hostname and never retries a sent POST on a timeout. Local GLM connections are unaffected.

An in-flight validation or independent review does not occupy the editor. Allow
one preparation ahead while those stages run. Any waiting validation or review,
pending edit, cleanup hold or active stage hold blocks extra backfill. Worker
counts, shared admission and paid reservation limits are unchanged.

Local presentation corrections include showing already computed quantities.
When a reviewer explicitly allows removing an unsupported comparison and only
requires more sources if it is retained, the editor can take the removal route.
Keep complete findings for feasibility screening, editing and independent review.

### Temporary data server failures

When validation is idle, a finished Colab attempt with a confirmed HTTP 503
or 504 in the first failing cell can use a fresh runtime once per version.
Match the active draft digest, cell sources, failure cell and cleanup result.
Wait at least 15 minutes after failure and space these recoveries at least
15 minutes apart. Keep the failed attempt. Honor normal validation admission
and all release checks. Never use this path for HTTP 403/404, a lost kernel,
a timeout, uncertain cleanup or a request to the paid review provider.

### Execution regression recovery

Allow at most one additional execution correction per version when a changed
cell introduces a verified missing name, key, attribute or unexpected keyword
after a successful Colab run. Both drafts, the failing source and cleanup must
match the saved records. Supply only constrained symbol diagnostics to the
editor and retain the prior independent criteria. The regression marker binds
the allowed parent depth. Never suppress assertions or promote a failed run.
Require a new Colab execution and a new independent pass.

### Owner-enabled repository screening

The DGX handoff can request a local provenance screen during DGX release staging.
Enable only under the owner's example-reuse policy with an owner-only state file
named `allow-repository-screen` containing `pinned-repository-examples-v1` plus
a newline. Remove the flag to disable. No SSH credentials leave the Mac.

Require one matching pinned repository, a regular sample file named in both
notebooks and in the pinned README, no unrelated download hosts, and exact PNG
matches for both previews. Check metadata only on DGX, never fetch sample bytes.
A tool-free local GLM turn via OpenCode uses shared Colab admission to trace all
saved PNG cells in both notebooks and check for restrictions. An incomplete or
ambiguous response leaves the bundle pending. Cache the response privately, bind
the decision to the dossier hashes, and preserve existing approvals. Manually
inspect other sources including external demos. Publication still requires the
verified Colab run, eligible independent decision, unchanged base and verified DGX merge.
For HTML outputs accept only the reviewed Colab dataframe control digest with plain table cells. Unknown wrappers require separate review.

### Local primary evidence supplement

The DGX user timer phenopaper-colab-open-primary runs tools/open_primary.py
every three hours. It reads the queue without write access, considering at most
three executed versions with specific source requests. Verify Europe PMC's
published article DOI, PMCID, author and CC BY 4.0 license in the XML.
A tool-free GLM call under shared Colab admission selects paragraph indices.
Only source text, normalized for whitespace, is attached with attribution,
a section locator and the XML digest. Never use generated prose as evidence.
The packet cannot overwrite existing evidence. No credentials, sample files,
figures or executable material are fetched. Recheck unresolved sources weekly.
The normal review worker controls paid reservations and all decisions.

For numeric Zenodo plots the screen verifies the same record ID in both
versions, open CC BY 4.0 metadata, attribution, listed filenames and checksums,
an in-notebook digest assertion and a pinned code repository. Check only
metadata on DGX. The local reviewer must confirm all figures are computed
plots. Bind the archive provenance separately from repository reuse.
