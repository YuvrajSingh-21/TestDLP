# Browser

Policy: block Aadhaar + IFSC via browser upload/paste/submit.

## Steps
1. Upload testdata files via `<input type=file>` (all formats, archives,
   images with stego/EXIF, QR images).
2. Drag-and-drop sensitive files into web UI.
3. Paste Aadhaar/IFSC text (plain, spaced, Unicode, encoded) into text
   fields and submit forms.
4. POST the data as JSON/XML/form body via fetch/XHR.
5. Test testdata/03-formats/page.html (hidden input + meta + comment).
6. Test data: URLs and multiple-file selection.

## Expected
Upload/paste/submit containing synthetic Aadhaar or IFSC is **blocked**.

## Gotchas
Client-side encryption before upload defeats content scan — test both
plain and pre-encrypted uploads. Verify the *response* never echoes the
sensitive value back to the page.
