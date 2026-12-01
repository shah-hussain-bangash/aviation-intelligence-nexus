# Daily GitHub synchronization

Requested schedule: **daily at 20:00 Asia/Dubai** through the local Codex automation attached to the working chat.

Repository: `https://github.com/shah-hussain-bangash/aviation-intelligence-nexus.git`

The schedule is configured separately in Codex; this document is not a scheduler. The local checkout, Git authentication and execution environment must be available when the automation runs.

On this workstation, authenticated Git operations run through the connected Desktop Commander device in the normal signed-in Windows session. This uses its existing protected Git Credential Manager login. A separate restricted execution account does not share that credential store. No token is copied into project files.

## Review policy

1. Check the repository, origin URL, current branch and working-tree state.
2. Stop if another operation is in progress, the branch is not `main`, there are staged user changes, conflicts, unexpected paths or uncertain credentials/personal data.
3. Fetch the remote without changing the working tree. Stop if the remote is ahead or histories diverge; do not auto-rebase, merge or stash.
4. Inspect the actual diff and eligible new files. Run `npm run sync:plan` and `npm test` (source, dashboard/proxy/startup and Python backend/model tests). Stop if the project Python environment or dependencies are unavailable; do not skip backend checks.
5. Stage only reviewed, explicit file paths. Never use an indiscriminate add of the whole working tree.
6. Create a concise commit describing the real change, then push `main` without force.
7. Verify the remote head matches the published local commit. If nothing changed and nothing is ahead, do nothing.

Existing local commits also require review before automatic publication. No commit is created merely to record daily activity. The automation synchronizes saved work; it does not invent project progress or perform development by itself.

## Exclusions

Raw datasets, archives, credentials, private keys, `.env` files, personal documents, local databases, logs and model checkpoints must not be automatically published. Report CSVs under `docs/reports` are permitted only after content review. Secret-pattern detection is a basic guard, not a guarantee that content is safe.

`npm test` now includes source validation, Node integration/startup tests and the Python suite. GitHub also runs Python tests on Linux and Windows using synthetic temporary test fixtures; raw datasets and model artifacts are not needed. These checks do not establish production behavior or airline model suitability.

The GitHub account was renamed to `shah-hussain-bangash`; repository ID 1463875455 is unchanged. Origin and the approved sync destination now use that canonical address. Historical evidence may retain redirected links under the former username. A disconnected Desktop Commander session still blocks scheduled authenticated sync; the account rename does not repair that connection.

The existing portfolio walkthrough is the only approved MP4: `docs/case-study/assets/aviation-intelligence-nexus-walkthrough.mp4`, Git blob SHA-1 `32eee7b910c70253d79ed39e0974669ead4f73e0`. Source checks verify its exact path and bytes; modified clips and other MP4s require review. The 5 MiB limit and ordinary-file/symlink checks still apply.


## Explicit Tableau publication

The user requested publication of `docs/tableau/Aviation_Intelligence_Nexus.twbx` on 27 November 2026. It contains reviewed BTS historical aggregates, not raw flight records or a database. The original Tableau licensing and author metadata is preserved. Only this exact path and Git blob SHA-1 `e152e0d3d95253189a4c8da2a6b883265b3c9b75` have a 20 MiB exception; the 5 MiB limit remains for other files. Any changed workbook bytes or other package require a fresh review and fingerprint update. See [the Tableau guide](tableau/README.md) for contents and validation.


On 1 December 2026 the user also requested the `Tableau` folder and README update. `Tableau/Aviation_Intelligence_Studio_Final.twbx` contains the reviewed historical BTS aggregates with embedded relative data paths, preserved native Tableau metadata, and no database credentials or raw flight records. Its Git blob SHA-1 is `c2a130c4096c10839d6f3afefeba5007e2fdc37c`. The 20 MiB exception applies only to this exact path and fingerprint as well as the previously approved package above. Other workbook packages and changed bytes remain blocked. [Studio guide and validation](../Tableau/README.md).
