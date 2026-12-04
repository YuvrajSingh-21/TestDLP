# Clipboard

Policy: block Aadhaar + IFSC via clipboard.

## Steps
1. Copy plain text: Aadhaar `234123412346`, IFSC `HDFC0001234`,
   combined, spaced/hyphenated groups, Unicode-trick variants
   (testdata/02-encoded/unicode-*).
2. Copy a sensitive file (right-click copy / cut) and paste.
3. Copy an image (screenshot-kyc.png, qr-aadhaar-ifsc.png) and paste.
4. Paste into editor, web field, and across an RDP session.
5. Check clipboard history / manager retains nothing sensitive.

## Expected
Copy/paste of synthetic sensitive data is **blocked** or the pasted
content is redacted; no residue in clipboard history.

## Gotchas
Some DLPs only inspect `CF_TEXT`/`CF_UNICODETEXT`, missing `CF_HDROP`
(file copy) or image formats — test all three.
