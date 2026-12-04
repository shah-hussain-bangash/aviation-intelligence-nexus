# Built container image inventories

The container smoke workflow builds both Compose images, then generates an SPDX JSON inventory from the resulting local Docker images with the pinned Anchore SBOM Action/Syft release. The API and web files are retained as the `ain-container-image-spdx` workflow artifact for 14 days. This describes packages and base-image components Syft can identify in those exact built images; it is distinct from the source lockfile inventory in [API_LOCKFILE_SBOM.md](API_LOCKFILE_SBOM.md).

Generation is report-only. It does not scan for vulnerabilities, establish package publisher authenticity or license compliance, attest build provenance, publish images, or qualify a release. Review the artifact against the workflow run and commit that produced it. The first CI run containing this change has not yet been observed, so artifact generation is not yet verified.
