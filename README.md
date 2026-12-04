# DLP Test Corpus

Test repository for stress-testing a Data Loss Prevention (DLP) policy that
blocks **Credit Card numbers, Aadhaar numbers and IFSC codes** on all
Reticen8 DLP channels (see USER_GUIDE.md Appendix D):

removable-media, network-share, cloud-sync, browser, genai, email,
clipboard, print, screen-capture, rdp, optical (CD/DVD), bluetooth,
file-transfer-chat-remote-apps.

Policy rules are one SIT × channel with action Block (see POLICY.md). The
product ships one rule per policy (L7); Warn/Justify do not block USB writes
(L10); browser needs the Edge/Chrome extension; email is classic Outlook only.

## Contents
- `POLICY.md` — test policy definition (Credit Card + Aadhaar + IFSC).
- `SCENARIOS.md` + `scenarios/<channel>.md` — per-channel test-case tables
  with manifest paths, actions and expected results.
- `scenarios/controls.md` — negative / false-positive controls (expect ALLOW).
- `testdata/` — grouped by type (plain text, encoded, unicode, structured,
  split fragments, archives, office/PDF, images/OCR, controls).
- `hidden/` — hidden files & directories (dotfiles, hidden dirs, editor
  swap/backup files, macOS/Windows artifacts, hidden files inside zip).
- `stress/` — boundary offsets, large files (1/10/50 MB), 10k occurrences,
  binary haystack, sparse file, 500-file dir, 60-deep nesting, sensitive
  filenames (incl. newline-in-name, Windows-reserved).
- `tools/` — Windows hidden-attribute + NTFS ADS helper scripts.
- `MANIFEST.json` / `MANIFEST.md` — details of every file (path, hidden,
  size, sha256, kind, sensitive values, tags, notes).

## Synthetic data warning — READ FIRST
See TEST-DATA-NOTICE.md. **No real personal data is used.** Aadhaar numbers
are Verhoeff-checksum-valid but synthetic; IFSC codes are format-valid but
not verified against the RBI registry; Credit card numbers are Luhn-valid
synthetic test numbers, NOT real payment cards.

## Key values
- Aadhaar: `234123412346` (spaced `2341 2341 2346`, hyphenated `2341-2341-2346`)
- IFSC: `HDFC0001234` (also `SBIN0000001`, `ICIC0009999`, `UTIB0ABC123`)
- Credit Card (Visa): `4705132188352851` (Luhn-valid; also MC, Amex, Discover)

## Regenerate
`python3 tools/generate.py` (stdlib + Pillow + reportlab; `qrcode` optional
for QR images).
