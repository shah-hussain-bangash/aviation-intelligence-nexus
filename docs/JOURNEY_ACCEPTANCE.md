# Whole research-journey acceptance handoff

The existing case usefulness page assesses agent findings. `pipelines.journey_acceptance` adds a private review handoff for the complete recorded journey: prediction, document answers, agent findings, synthetic gate proposals and closing outcome. It opens only the retained rehearsal sidecar in read-only mode and creates new files under `.local`. It does not query the running database, rerun a provider/model/solver, submit an agent review, change the case or supply human ratings.

Use an existing completed combined live-rehearsal receipt and its actual lowercase file SHA-256:

```powershell
.\.venv\Scripts\python.exe -m pipelines.journey_acceptance prepare --journey .local/RECORDED_JOURNEY/report.json --journey-sha256 EXACT_RECEIPT_SHA256 --output .local/NEW_JOURNEY_REVIEW
```

The exporter requires a closed, synthetic-labelled research case, matching source/agent/report pins, the complete recorded prediction/RAG/agent/MILP execution inventory, non-contradictory fixture labels and retained Q&A/proposal snapshots matching every case attachment. It reuses existing consistency validators. An unsigned receipt and local hashes are not independent authentication of execution or source rights.

The output contains `packet.json`, `workflow-review.txt` and `annotations.json`. Open the text file privately in your editor and inspect each recorded component and its evidence. The packet includes exact snapshots, events, recorded limitations and execution revision; no real-flight existence, untouched holdout, airline transfer or operational approval is inferred. The five components' ratings and the overall usefulness rating start blank.

In `annotations.json`, personally record whether each research scope is clear and whether the component is useful for the stated research objective. Set `evidence_checked` only after inspecting that component and set `own_assessment` only for your own judgements. Use `yes`, `no` or `uncertain`; blank is allowed while unfinished. Keep every component ID, fingerprint and the packet fingerprint unchanged. Avoid personal information or passwords. This is not a request to guess prediction accuracy or certify an airline decision.

After editing, obtain the exact packet/annotation file hashes and assess:

```powershell
Get-FileHash .local/NEW_JOURNEY_REVIEW/packet.json -Algorithm SHA256
Get-FileHash .local/NEW_JOURNEY_REVIEW/annotations.json -Algorithm SHA256
.\.venv\Scripts\python.exe -m pipelines.journey_acceptance assess --packet .local/NEW_JOURNEY_REVIEW/packet.json --packet-sha256 EXACT_PACKET_SHA256 --annotations .local/NEW_JOURNEY_REVIEW/annotations.json --annotations-sha256 EXACT_ANNOTATIONS_SHA256
```

Use lowercase hashes. Missing acknowledgements, blank/uncertain decisions or uninspected components produce `pending`. Complete negative declarations produce `declared_needs_revision`; complete positive declarations produce `declared_useful_research_journey`. These are unsigned declarations, not identity verification, independent review, an original-user browser test, case approval or production acceptance. Previously saved reviews remain unchanged, and existing output directories are refused.

Focused checks: `python -m unittest tests.test_journey_acceptance tests.test_case_usefulness tests.test_case_journey -v`. Unit execution uses explicitly synthetic fixtures, including simulated execution metadata; it supplies no genuine human ratings. Native preparation from an already retained live receipt needs its own evidence record. Keep packets, notes, fingerprints and source databases private and outside Git/public reports.


## Existing self-review status rechecked — 12 December 2026

The retained review packet (prepared from the 27 November rehearsal) and its saved annotations were assessed again on 12 December with the same assessor source blob present on this PR branch. The local assessment returned `declared_useful_research_journey`: the self-review records evidence checked, scope clear and useful as “yes” for each of the five components, and overall usefulness as “yes”.

This is an unsigned self-review declaration and a local consistency result only. It does not verify reviewer identity or independence, qualify the original-user browser journey, approve an airline decision, or establish production readiness. The packet, annotations and their hashes remain private. Current-revision browser qualification remains a separate Phase 1 gate.
