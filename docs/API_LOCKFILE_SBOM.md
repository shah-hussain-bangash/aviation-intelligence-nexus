# API Python lockfile inventory

`python scripts/generate_api_sbom.py` emits an SPDX 2.3 JSON inventory for the exact package pins in `services/api/requirements-lock.txt`. The generator records the lockfile SHA-256 in an SPDX annotation and refuses unpinned or duplicate normalized entries. Output goes to stdout by default; `--output <path>` writes a UTF-8 JSON file. The Ubuntu Python CI job retains the generated file as the `api-python-lock-spdx` artifact for 14 days, including on failed runs where generation succeeded.

This is a source-manifest inventory, not a scan of installed Python packages or the built API image. It does not include operating-system packages, the Node web runtime, package download hashes, verified licenses, a dependency-edge graph, or vulnerability results. It must not be used alone for release approval. Rebuild it after lockfile changes and review it against the actual built image before making any complete software inventory claim.

The structure follows the [SPDX 2.3 specification](https://spdx.github.io/spdx-spec/v2.3/). SPDX package license fields are `NOASSERTION`; the inventory does not make a license-compliance claim.
