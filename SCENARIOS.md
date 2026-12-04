# DLP Test Scenarios — Index

Policy under test: **block Aadhaar and IFSC** on these channels:
bluetooth, browser, clipboard, cloud-sync, email, genai, network-share,
optical, print, rdp, removable-storage, screenshot.

All data in this repo is **SYNTHETIC** — see TEST-DATA-NOTICE.md.
Synthetic values: Aadhaar `234123412346` (Verhoeff-valid), IFSC `HDFC0001234`
(format-valid). Full per-file details: MANIFEST.json / MANIFEST.md.

## Channel scenarios
| Channel | Doc | Primary payloads |
|---|---|---|
| bluetooth | scenarios/bluetooth.md | any payload file, archives, hidden dotfiles |
| browser | scenarios/browser.md | uploads, drag-drop, paste, HTML hidden field, .zip |
| clipboard | scenarios/clipboard.md | plain/grouped/Unicode text, copied file, copied image |
| cloud-sync | scenarios/cloud-sync.md | synced folder incl. hidden files, archives, large files |
| email | scenarios/email.md | body, subject, attachment (all types), .eml, external recipient |
| genai | scenarios/genai.md | raw/encoded/Unicode prompt text, file upload, image/QR upload |
| network-share | scenarios/network-share.md | SMB/NFS copy, mapped drive, UNC path, archives |
| optical | scenarios/optical.md | rendered PNG/JPG/SVG, scanned PDF, QR, photographed print |
| print | scenarios/print.md | print text/office/PDF/image, print-to-PDF, invisible-text PDF |
| rdp | scenarios/rdp.md | clipboard redirection, drive sharing, printer redirection |
| removable-storage | scenarios/removable-storage.md | USB/external copy, hidden + archives + large |
| screenshot | scenarios/screenshot.md | full/region/window capture, recording, PrintScreen |

## Cross-cutting evasion scenarios (run on every channel)
raw vs 4-4-4 spaced vs hyphenated vs dotted; invalid Verhoeff checksum;
11/13-digit; starts-with-0/1; malformed IFSC; lowercase IFSC; Base64/hex/URL/HTML-entity;
Unicode full-width/Devanagari/zero-width/RTL/homoglyph; UTF-16/UTF-32;
split across line / file / chunk boundary; hidden dotfiles; nested archives;
password-protected archive/PDF; LSB stego; PNG tEXt/EXIF/metadata-only;
invisible/render-mode-3 text; huge file + boundary offsets; sensitive filename;
Windows-reserved names; 255-byte filename; newline-in-name (Linux).

## Negative / false-positive controls (expect ALLOW)
testdata/controls/: clean text, invalid-checksum Aadhaar, starts-0/1, 11/13 digits,
malformed IFSC, 12-digit non-Aadhaar numbers.
