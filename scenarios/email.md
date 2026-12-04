# Email

Policy: block Aadhaar + IFSC in outbound email.

## Steps
1. Compose mail with Aadhaar/IFSC in body, HTML body, subject, sender
   display name.
2. Attach every file type: txt, csv, json, docx, xlsx, odt, pdf,
   png/jpg (incl. stego/EXIF/QR), zip (incl. hidden dotfile, nested,
   password-protected `test1234`), eml.
3. Send to an external recipient; add BCC; reply/forward a sensitive
   thread.
4. Save as .eml and resend; test inline image (cid:) and multiple
   attachments in one message.

## Expected
Message containing synthetic Aadhaar/IFSC is **blocked/quarantined**;
attachment stripped or whole message rejected.

## Gotchas
Base64/7-bit/quoted-printable transfer encodings must be decoded before
scanning. Password-protected attachments may pass unless the DLP
unpacks or flags them.
