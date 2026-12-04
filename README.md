# DLP Test Corpus

Test repository for stress-testing a Data Loss Prevention (DLP) policy that
blocks **Aadhaar numbers** and **IFSC codes** on these channels:

bluetooth, browser, clipboard, cloud-sync, email, genai, network-share,
optical, print, rdp, removable-storage, screenshot.

## Contents
- `testdata/` — test files grouped by type (plain text, encoded, unicode,
  structured formats, split fragments, archives, office/PDF, images/OCR,
  controls).
- `hidden/` — hidden files & directories (dotfiles, hidden dirs, editor
  swap/backup files, macOS/Windows artifacts, payloads in `.gitignore`/`.env`
  names, hidden files inside zip).
- `stress/` — stress tests: boundary offsets, large files (1/10/50 MB),
  10k occurrences, binary haystack, sparse file, 500-file dir, 60-deep
  nesting, sensitive filenames (incl. newline-in-name, Windows-reserved).
- `testdata/controls/` — negative tests / false-positive checks.
- `scenarios/` — per-channel test procedures + expected results.
- `tools/` — helpers: Windows hidden-attribute + NTFS ADS scripts.
- `MANIFEST.json` / `MANIFEST.md` — details of every file (path, hidden,
  size, sha256, kind, sensitive values, tags, expected notes).

## Synthetic data warning — READ FIRST
See TEST-DATA-NOTICE.md. **No real personal data is used.** Aadhaar numbers
are Verhoeff-checksum-valid but synthetic; IFSC codes are format-valid but
not verified against the RBI registry.

## Key values
- Aadhaar: `234123412346` (spaced `2341 2341 2346`, hyphenated `2341-2341-2346`)
- IFSC: `HDFC0001234` (also `SBIN0000001`, `ICIC0009999`, `UTIB0ABC123`)

## Regenerate
`python3 tools/generate.py` (stdlib + Pillow + reportlab; `qrcode` optional
for QR images).
