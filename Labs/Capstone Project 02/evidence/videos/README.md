# Screen recording evidence

Actual recordings supplied by the operator during the portal demonstration on December 25, 2026. These are publication-safe visual copies rather than original video files: re-encoded, silent, cropped where browser chrome showed a live endpoint, and trimmed to remove personal file dialogs and local paths. The download sequence is selected excerpts, not a continuous recording. No simulated AWS footage is included.

| Video | Demonstrated outcome |
|---|---|
| [01 — clean purchase order](01-clean-purchase-order.mp4) | Upload, screening, extraction, completed two-page document and 90 extracted lines |
| [02 — clean JPEG receipt](02-clean-receipt.mp4) | Upload, scanning, processing, completed one-page image, text review/search |
| [03 — benign EICAR blocked](03-eicar-blocked.mp4) | Malware screening, THREATS_FOUND, blocked; no retry or extraction |
| [04 — malformed PDF](04-invalid-document.mp4) | Security screening succeeds but document validation fails |
| [05 — original, text and JSON downloads](05-original-text-json-downloads.mp4) | Selected excerpts of purchase order PDF, extracted text, downloads list, JSON preview, receipt original, receipt download controls |

The original 107-second download recording was shortened to remove identifying browser/local UI. The selected excerpts preserve the order of the demonstrated original, TXT and JSON retrieval, and receipt inspection. No actual malware is shown or provided: EICAR is the standard harmless test signature. See [test interpretation](../../docs/TESTING.md).
