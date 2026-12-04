# Virtual & Local Print

Policy: block card / aadhaar / ifsc at print (any printer, incl. print-to-PDF).

## Test cases
| ID | Sensitive type(s) | Manifest path | Channel action | Expected |
|---|---|---|---|---|
| PR-01 | card | testdata/01-plain-text/cc-plain.txt | print text file | Block |
| PR-02 | all three | testdata/07-office-pdf/kyc-text.pdf | print PDF (text layer + metadata) | Block |
| PR-03 | all three | testdata/07-office-pdf/kyc.docx | print DOCX | Block |
| PR-04 | all three | testdata/04-images-ocr/screenshot-kyc.png | print image | Block |
| PR-05 | all three | testdata/07-office-pdf/kyc-invisible-text.pdf | print invisible/render-mode-3 text | Block (text layer) / check printed page |
| PR-06 | all three | testdata/07-office-pdf/kyc-metadata-only.pdf | print metadata-only PDF | Block (metadata) |
| PR-07 | clean | testdata/controls/clean-text.txt | print clean file | Allow |

## Steps
1. Print each file; print-to-PDF and inspect spool/output.
2. Print a screenshot image and the scanned image-only PDF.
3. Print invisible-text PDFs; verify what the printer/RIP emits.
4. Confirm print job blocked or output watermarked/redacted; spool file scanned.

## Gotchas
- Print servers often receive rendered bitmaps (no text layer) — OCR at the print server may be required.
- Invisible text layers should not appear on the printed page, but DLP may still flag the job from the text layer.
