# Built container image inventories

The container smoke workflow builds both Compose images, then generates an SPDX JSON inventory from the resulting local Docker images with the pinned Anchore SBOM Action/Syft release. The API and web files are retained as the `ain-container-image-spdx` workflow artifact for 14 days. This describes packages and base-image components Syft can identify in those exact built images; it is distinct from the source lockfile inventory in [API_LOCKFILE_SBOM.md](API_LOCKFILE_SBOM.md).

Generation is report-only. It does not scan for vulnerabilities, establish package publisher authenticity or license compliance, attest build provenance, publish images, or qualify a release.

**Verification, 4 December 2026:** GitHub Actions [run 47294439029](https://github.com/shah-hussain-bangash/aviation-intelligence-nexus/actions/runs/47294439029) for PR #83 completed the image inventory steps and retained both the API and web SPDX artifacts. The run tested PR head `07ed92aca0de9c0811ef644e68ab3278c15ddf46` against base `b52b75124487c6c2eb5585043f1bc76fbeb2f414` (merge candidate `55706a0f16f02ee0e2cc5f12dcc8f860ad46b996`). This confirms report generation for that run; review the artifacts against the producing commit before relying on their package inventory.
