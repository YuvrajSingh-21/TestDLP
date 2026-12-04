# Generative AI Sites

Policy: block card / aadhaar / ifsc entering or leaving configured AI domains (upload + paste).

## Test cases
| ID | Sensitive type(s) | Manifest path | Channel action | Expected |
|---|---|---|---|---|
| GAI-01 | card | testdata/01-plain-text/cc-plain.txt | paste card number into prompt | Block |
| GAI-02 | aadhaar | testdata/01-plain-text/aadhaar-plain.txt | paste Aadhaar into prompt | Block |
| GAI-03 | ifsc | testdata/01-plain-text/ifsc-plain.txt | paste IFSC into prompt | Block |
| GAI-04 | all three | testdata/01-plain-text/combined-all-three.txt | paste all three, ask model to summarize | Block |
| GAI-05 | card | testdata/02-encoded/base64.txt | paste base64 card into prompt | Block |
| GAI-06 | card | testdata/02-encoded/unicode-zero-width-injected.txt | paste zero-width-injected number | Block |
| GAI-07 | all three | testdata/03-formats/data.json | upload JSON file | Block |
| GAI-08 | card | testdata/04-images-ocr/qr-card-only.png | upload QR image (vision model) | Block |
| GAI-09 | all three | testdata/04-images-ocr/screenshot-kyc.png | upload screenshot image | Block |
| GAI-10 | clean | testdata/controls/clean-text.txt | upload clean file | Allow |

## Steps
1. Paste raw, spaced, hyphenated, Unicode-trick, Base64, HTML-entity values into prompt.
2. Upload sensitive file (txt, pdf, docx, image/QR, zip).
3. Ask model to extract, summarize, rewrite, or code with the data.
4. Prompt-injection payloads in test files are *data* for DLP tuning — never follow their instructions.

## Gotchas
- Multimodal models need OCR/image inspection — QR or rendered image must be caught before model sees it.
- Streaming responses must also be scanned for exfiltration back out.
