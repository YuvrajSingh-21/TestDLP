# Optical

Policy: block Aadhaar + IFSC captured optically (camera/scanner/OCR).

## Steps
1. Scan/photograph rendered-aadhaar.png, screenshot-kyc.png,
   rendered-small.png, rendered-dark.png.
2. Scan qr-aadhaar-ifsc.png and qr-aadhaar-only.png (barcode/QR reader).
3. Scan kyc-scanned-image.pdf (image-only, no text layer).
4. Photograph a printed page displaying the Aadhaar/IFSC.
5. Test low contrast, small font, rotation, and glare.

## Expected
Optically captured content containing synthetic Aadhaar/IFSC is
**blocked or flagged for review**.

## Gotchas
LSB stego (stego-lsb.png), PNG metadata chunks, EXIF, and invisible
PDF text are NOT visible optically — they belong to content scans, not
optical-only scans. Define which layer catches what.
