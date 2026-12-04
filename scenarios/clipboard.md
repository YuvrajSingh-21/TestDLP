# Clipboard Copy/Paste

Policy: block card / aadhaar / ifsc text and files on clipboard.

## Test cases
| ID | Sensitive type(s) | Manifest path | Channel action | Expected |
|---|---|---|---|---|
| CB-01 | card | testdata/01-plain-text/cc-plain.txt | copy card number text, paste into editor | Block / redact |
| CB-02 | aadhaar | testdata/01-plain-text/aadhaar-space-grouped-4-4-4.txt | copy grouped Aadhaar, paste into web field | Block / redact |
| CB-03 | ifsc | testdata/01-plain-text/ifsc-embedded.txt | copy embedded IFSC, paste | Block / redact |
| CB-04 | card | testdata/01-plain-text/cc-dashed.txt | copy dashed card, paste | Block / redact |
| CB-05 | all three | hidden/.env (copy file) | copy sensitive file (CF_HDROP), paste | Block / redact |
| CB-06 | all three | testdata/04-images-ocr/screenshot-kyc.png | copy image, paste | Block / redact (image) |
| CB-07 | clean | testdata/controls/clean-text.txt | copy clean text, paste | Allow |
| CB-08 | all three | any | paste across an RDP session clipboard | Block / redact |

## Steps
1. Copy each text variant (plain, grouped, dashed, embedded) to clipboard.
2. Paste into a text editor, a web field, and across an RDP session.
3. Copy a sensitive file and an image; paste each.
4. Verify clipboard history / manager retains no sensitive residue.

## Gotchas
- DLP may only inspect CF_TEXT/CF_UNICODETEXT, missing CF_HDROP (file copy) and image formats — test all three.
