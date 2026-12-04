# Print

Policy: block Aadhaar + IFSC at print.

## Steps
1. Print kyc-text.pdf, kyc.docx, kyc.xlsx, rendered images, SVG.
2. Print-to-PDF and inspect the spool/output file.
3. Print a screenshot image and kyc-scanned-image.pdf.
4. Print kyc-invisible-text.pdf and kyc-rendermode3.pdf (invisible text
   layers — verify what the printer/RIP emits).
5. Print hidden-text files via notepad/editor.

## Expected
Print job containing synthetic Aadhaar/IFSC is **blocked** or the
printed output is watermarked/redacted; spool file scanned.

## Gotchas
Print servers often receive rendered bitmaps (no text layer) — OCR at
the print server may be required. Invisible text layers should not leak
into the printed page, but the DLP may still flag the job based on the
document text layer.
