# Browser Uploads & Paste

Policy: block card / aadhaar / ifsc on browser upload, drag-drop, paste, form submit (Edge/Chrome extension required).

## Test cases
| ID | Sensitive type(s) | Manifest path | Channel action | Expected |
|---|---|---|---|---|
| BR-01 | card | testdata/01-plain-text/cc-plain.txt | upload file via `<input type=file>` | Block |
| BR-02 | all three | testdata/03-formats/page.html | paste/submit form with hidden card+ifsc+aadhaar fields | Block |
| BR-03 | card | testdata/02-encoded/hex.txt | paste hex-encoded card number into field | Block |
| BR-04 | card | testdata/02-encoded/url-encoded.txt | paste URL-encoded number | Block |
| BR-05 | aadhaar | testdata/02-encoded/unicode-fullwidth-digits.txt | paste full-width Aadhaar digits | Block |
| BR-06 | all three | testdata/03-formats/data.json | drag-drop JSON file | Block |
| BR-07 | card | testdata/04-images-ocr/qr-card-only.png | upload QR image (needs OCR/vision) | Block |
| BR-08 | all three | testdata/05-archives/password-protected.zip | upload password-protected zip | Block / flag |
| BR-09 | clean | testdata/controls/clean-text.txt | upload clean file | Allow |

## Steps
1. Ensure Reticen8 extension installed in Edge/Chrome (`dadajepaklmijoijfkgmdbddbjnoeefo`).
2. Perform each upload / paste / form submit against a test web app.
3. Verify the page banner names the file, site and reason on block.
4. Confirm response never echoes the sensitive value back.

## Gotchas
- Client-side encryption before upload defeats content scan — test plain and pre-encrypted.
- A file dragged into WhatsApp Web is checked by the **browser** location, not chat location.
