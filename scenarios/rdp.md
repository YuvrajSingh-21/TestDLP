# Remote Desktop Drives

Policy: block card / aadhaar / ifsc over RDP clipboard redirection, drive sharing, printer redirection.

## Test cases
| ID | Sensitive type(s) | Manifest path | Channel action | Expected |
|---|---|---|---|---|
| RD-01 | card | testdata/01-plain-text/cc-plain.txt | copy client→session via RDP clipboard | Block |
| RD-02 | aadhaar | testdata/01-plain-text/aadhaar-plain.txt | copy session→client via RDP clipboard | Block |
| RD-03 | all three | hidden/.env (copy file) | copy sensitive file via RDP drive redirection | Block |
| RD-04 | all three | testdata/05-archives/contains-sensitive.zip | copy archive over redirected drive | Block |
| RD-05 | all three | stress/boundary/needle-at-offset-4096.txt | copy file, data at chunk boundary | Block |
| RD-06 | all three | testdata/07-office-pdf/kyc-text.pdf | print via printer redirection from session | Block |
| RD-07 | clean | testdata/controls/clean-text.txt | copy clean file | Allow |

## Steps
1. Start RDP session with clipboard redirection enabled; copy sensitive text/files both directions.
2. Share a local drive/folder; copy sensitive files into it from inside the session.
3. Use printer redirection to print a sensitive document from inside the session.
4. Transfer boundary-offset files via RDP clipboard/drive.

## Gotchas
- RDP clipboard formats (file lists, HTML, image) each need inspection.
- Drive redirection scans happen on file close — large/sparse files matter.
