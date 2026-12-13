# Publishing a new notebook

1. Use the PhenoPaper paper record and preserve its `public_id`; keep Paper, Tool, Repository, and Evidence provenance distinct.
2. Inspect and pin the source revision, model/data assets, and their licenses. Keep credentials out of notebooks and commits.
3. Build a self-contained notebook and state exactly which part of the method it demonstrates.
4. Run all cells on a fresh Colab runtime. Inspect saved outputs, errors, and generated result files.
5. Run the publication tool from the persistent DGX checkout. It validates the saved notebook and archived Colab result, updates publication.json, extracts a preview from a saved PNG output, regenerates the README montage, notebook index, publication table, and count card, commits, and pushes. See the command example below.

The README hero image is a 1200 × 630 tile montage made from up to 96 recent, AI-verified paper previews. Missing previews and blank/placeholder images are excluded. The renderer adjusts the number of columns to fit the selected previews without changing the cover size. The image includes the current AI-verified notebook count, so the collection size remains clear. The collapsible alphabetized notebook index, publication table, compact SVG count card, and accessible notebook count are also generated from `publication.json`. The index links to each GitHub notebook and its Colab launch page. Edit the manifest for metadata corrections, then run the publication tool in render mode. Every successful AI-verified publication refreshes and commits the montage, index, table, and count automatically; no external badge service or scheduled job is needed. Do not edit the generated images, index, or table rows by hand.

The image renderer requires Pillow. Install or update the publisher dependency with `python3 -m pip install -r tools/requirements.txt` before using `tools/publication.py` on a new host.

```bash
python3 tools/publication.py publish \
  --public-id p-... \
  --run-dir /home/phyto/phenotyping-colab/runs/RUN_NAME \
  --executed-output /home/phyto/phenotyping-colab/runs/RUN_NAME/logs/final_output.ipynb \
  --cli-log /home/phyto/phenotyping-colab/runs/RUN_NAME/logs/final_session.md \
  --compute CPU --validated-on YYYY-MM-DD \
  --demonstration "Short, evidence-backed scope and limitation." \
  --preview-index 0 --preview-caption "What the saved result shows"
```

Notebook publication does not approve a Paper, Tool, or Repository for the PhenoPaper Catalog; catalog records are reviewed separately.

The manifest uses one string per author. The publisher omits optional source
bibliography that exceeds the PhenoPaper index limits of 1,000 UTF-16 code units
per author and 2,000 per journal. For metadata corrections, preserve the names
from the source and regenerate the catalog with `render --metadata-only`.

## Reviewed revisions

Follow [the DGX independent review workflow](docs/independent-review.md). Reviewed replacements preserve the first notebook, its preview and a revision summary in `archive/`. Prepare them as one commit on a task branch and publish through a PR.

The README shows a review-status tally, plus the independent review status of each
current publication in the alphabetical index and recent notebook rows. It
matches public review records to the notebook and preview hashes.
The public manifest keeps its existing schema version and stable paper IDs.
`notebook_version` is 1 for the initial publication, 2 for the first independently
reviewed replacement, and increases with subsequent replacements. Its optional
`review` object identifies the current review status, record path, notebook and
preview hashes, and, for releases, the revision notes and initial notebook path.
The notebook and thumbnail URLs keep pointing to the current reviewed bytes.

Use `quality_review.py stage-reviews` to publish review records on a dedicated
branch. For a batch, fetch GitHub main and pass `--queue-state STATE_DIR --limit N`
from a clean branch at that commit. The queue is read-only. The tool stages
only checked first-review records matching today's notebook and preview; it
reports superseded, unavailable, or unexportable records for inspection. Commit
`reviews/`, `publication.json`, `README.md`, and `catalog/` together. Open a PR from
the Mac after checking the generated diff. The raw provider responses and Colab
evidence stay on DGX. A successful revision publication updates these files and
the notebook/thumbnail together.

## Unverified references

The operator authorizes automatic publication of partial/incomplete notebooks using `python3 tools/publish_unverified.py publish --public-id PUBLIC_ID --run-dir RUN_DIR --status failed --reason REASON`. This only reads notebook JSON and never executes scientific code. It clears outputs in the published draft, adds an opening notice, preserves the original DGX run, and updates `unverified.json` and `UNVERIFIED.md`. It does not update `publication.json` or the AI-verified SVG count. No manual login validation is performed. Papers with no authored code get an attempt reason in PhenoPaper but no placeholder notebook. Every failed queue outcome is also added to [`FAILED.md`](FAILED.md), with the recorded reason and a PhenoPaper link; a draft link appears only when a notebook exists. `failures.json` is the source for that page and is updated by the queue publisher. Only a later fresh AI-verified execution can promote a notebook into the AI-verified manifest; historical draft files remain reference artifacts.

## Recorded generation conditions

`publication.json` entries expose `generation` separately from Colab compute/validation. The publisher captures the actual ancestor OpenCode `/reproduce` invocation and allowlisted model options/variant configuration, including reasoning effort when explicitly configured. It records the harness version when available and persists a host-only `generation.json` in the run directory. Validation-only publication preserves an existing authoring record and never substitutes the validation model. If authoring provenance cannot be observed, `generation` is null and the README displays “Generation conditions not recorded.”

Historical backfills use a job monitor record only after matching its queue log, run directory and exact published notebook hash; they expose the recorded variant, without inferring historical reasoning effort from current configuration. No credentials, complete commands or provider configuration files are published. Generation conditions describe recorded invocation settings, not a claim about undocumented provider internals.


## GitHub Markdown size and catalog pages

GitHub truncates repository README rendering after 500 KiB. On 2026-10-07, commit
572b0be grew README.md from 511,221 to 514,378 bytes, crossing that limit; later
publications reached 519,567 bytes. GitHub cut a notebook row in the middle of a
badge URL. The manifest and Markdown column delimiters remained valid.

README.md shows a collapsible alphabetical notebook index with a direct GitHub
notebook link and Open in Colab link for every AI-verified notebook. It also links
the detailed catalog in catalog/page-NNN.md and shows the two most recently
published notebooks. The index is collapsed by default and regenerates from publication.json.
If the inline index grows past the README budget, the complete index and review
links remain available in the alphabetical catalog pages.
Each catalog page has at most 50 entries and a 200,000-byte UTF-8 budget; README
has a 400,000-byte guard. Pages preserve all generation conditions, Colab links,
and execution previews. `publication.json` remains the source of truth.
`python3 tools/publication.py render` regenerates these files, and `render --check`
checks page membership and contents as well as README and images. The publish
transaction stages catalog pages along with README so the next worker publication
retains pagination. Run the byte-for-byte montage check in the publishing
environment with the same fonts and PNG encoder. Use `render --metadata-only
--check` for the manifest, README, and catalog checks on another host. Do not manually append full
tables back into README.

Limit documentation: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes
