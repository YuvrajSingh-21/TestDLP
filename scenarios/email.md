# Email (classic Outlook)

Policy: block card / aadhaar / ifsc in message body, subject, attachments (classic Outlook only; new Outlook not checked).

## Test cases
| ID | Sensitive type(s) | Manifest path | Channel action | Expected |
|---|---|---|---|---|
| EM-01 | card | testdata/01-plain-text/cc-plain.txt | attach card file, send externally | Block |
| EM-02 | aadhaar | testdata/01-plain-text/aadhaar-plain.txt | attach Aadhaar file | Block |
| EM-03 | ifsc | testdata/01-plain-text/ifsc-plain.txt | attach IFSC file | Block |
| EM-04 | all three | testdata/01-plain-text/combined-all-three.txt | put in body + subject + attachment | Block |
| EM-05 | card | testdata/02-encoded/base64.txt | attach base64-encoded file | Block |
| EM-06 | all three | testdata/05-archives/contains-sensitive.zip | attach zip with sensitive file | Block |
| EM-07 | all three | testdata/05-archives/password-protected.zip | attach password zip | Block / flag |
| EM-08 | all three | testdata/03-formats/data.csv | attach CSV with all three | Block |
| EM-09 | clean | testdata/controls/clean-text.txt | attach clean file | Allow |

## Steps
1. Compose mail with sensitive value in body, HTML body, subject, sender name.
2. Attach each file type; send to external recipient; add BCC; reply/forward.
3. Save as .eml and resend; test inline image (cid:) and multiple attachments.
4. On block, message stays open so content can be removed.

## Gotchas
- Base64/7-bit/quoted-printable encodings must be decoded before scanning.
- Password-protected attachments may pass unless the DLP unpacks or flags them.
