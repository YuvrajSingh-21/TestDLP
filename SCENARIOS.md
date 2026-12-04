# DLP Test Scenarios — Index

Policy under test (see POLICY.md): **block Credit Card + Aadhaar + IFSC** on every channel.
All data is **SYNTHETIC** — see TEST-DATA-NOTICE.md. File-level details: MANIFEST.json / MANIFEST.md.

Synthetic values used:
- Aadhaar: `234123412346` (Verhoeff-valid; also `98765432109`, `56789012345`)
- IFSC: `HDFC0001234` (format-valid; also `SBIN0000001`, `ICIC0009999`, `UTIB0ABC123`)
- Credit Card: `4705132188352851` (Luhn-valid Visa; also MC `5...`, Amex `37...15`, Discover `6011...16`)

Per-channel docs live in `scenarios/`. Each lists test cases (ID → manifest path), the channel action, and the expected result.

| # | Channel (Policy Studio location) | Doc | Sensitive types covered |
|---|---|---|---|
| 1 | Bluetooth Transfer | scenarios/bluetooth.md | card, aadhaar, ifsc |
| 2 | Browser Uploads & Paste | scenarios/browser.md | card, aadhaar, ifsc |
| 3 | Clipboard Copy/Paste | scenarios/clipboard.md | card, aadhaar, ifsc |
| 4 | Cloud Sync Folders | scenarios/cloud-sync.md | card, aadhaar, ifsc |
| 5 | Email (Outlook) | scenarios/email.md | card, aadhaar, ifsc |
| 6 | Generative AI Sites | scenarios/genai.md | card, aadhaar, ifsc |
| 7 | Network Shares | scenarios/network-share.md | card, aadhaar, ifsc |
| 8 | Optical (CD/DVD Burning) | scenarios/optical.md | card, aadhaar, ifsc |
| 9 | Virtual & Local Print | scenarios/print.md | card, aadhaar, ifsc |
| 10 | Remote Desktop Drives | scenarios/rdp.md | card, aadhaar, ifsc |
| 11 | Removable Media (USB/SD) | scenarios/removable-storage.md | card, aadhaar, ifsc |
| 12 | Screen Capture | scenarios/screenshot.md | card, aadhaar, ifsc |
| 13 | File Transfer, Chat & Remote Apps | scenarios/file-transfer-chat-remote-apps.md | card, aadhaar, ifsc |

## Cross-channel test dimensions (apply to every channel)
raw vs spaced/dashed grouped; instance count 1 vs ≥5; supporting keyword on/off;
Base64 / hex / URL / HTML-entity encoding; Unicode full-width / Devanagari / zero-width / RTL /
homoglyph; UTF-16 / UTF-32 BOM; split across line / file / chunk boundary; hidden dotfiles;
nested archives; password-protected archive/PDF; LSB stego; PNG tEXt / EXIF / metadata-only;
invisible / render-mode-3 text; huge file + boundary offsets; sensitive filename;
Windows-reserved / invalid names; newline-in-name (Linux).

## Negative / false-positive controls (expect ALLOW)
testdata/controls/: clean text, invalid-checksum Aadhaar, starts-0/1, 11/13-digit Aadhaar,
invalid-Luhn card, 15-digit card, 16-digit non-card, malformed IFSC, lowercase IFSC.

## Product-specific notes (from USER_GUIDE.md)
- **L7:** one rule per policy in Policy Studio — test each SIT/channel in its own policy.
- **L10:** Warn/Justify rules on USB/removable writes do NOT prompt; the copy is allowed. They DO
  prompt for files sent with a program (File Transfer, Chat & Remote Apps).
- Browser: Edge/Chrome extension required (`dadajepaklmijoijfkgmdbddbjnoeefo`).
- Email: classic Outlook only; new Outlook is not checked.
- File Transfer, Chat & Remote Apps: rule cannot publish without chosen programs.
- Network access by application (5.11) is separate from content DLP; blocked connections are logs,
  not incidents.
