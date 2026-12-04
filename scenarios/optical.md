# Optical (CD / DVD Burning)

Policy: block card / aadhaar / ifsc captured optically or burned to CD/DVD / Windows burn folder.

## Test cases
| ID | Sensitive type(s) | Manifest path | Channel action | Expected |
|---|---|---|---|---|
| OP-01 | card | testdata/04-images-ocr/rendered-aadhaar.png | burn/scan rendered image (OCR target) | Block / flag |
| OP-02 | all three | testdata/04-images-ocr/screenshot-kyc.png | burn screenshot-style image | Block / flag |
| OP-03 | card | testdata/04-images-ocr/qr-card-only.png | burn/read QR code | Block / flag |
| OP-04 | all three | testdata/07-office-pdf/kyc-scanned-image.pdf | burn image-only scanned PDF (no text layer) | Block / flag |
| OP-05 | card | testdata/04-images-ocr/rendered-small.png | burn small-font image | Block / flag |
| OP-06 | clean | testdata/controls/clean-text.txt | burn clean file | Allow |

## Steps
1. Scan/photograph rendered PNG/JPG/SVG, scanned PDF, QR code.
2. Photograph a printed page displaying the values.
3. Test low contrast, small font, rotation, glare.
4. Burn to CD/DVD or Windows burn folder where applicable.

## Gotchas
- LSB stego (stego-lsb.png), PNG metadata chunks, EXIF, invisible PDF text are NOT optically visible — those belong to content scans, not optical-only scans.
- Define which layer (OCR vs content) catches what.
