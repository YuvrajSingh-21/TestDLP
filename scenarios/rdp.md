# RDP

Policy: block Aadhaar + IFSC over Remote Desktop.

## Steps
1. Start an RDP session with clipboard redirection enabled.
2. Copy sensitive text/files on the client, paste in the session (and
   vice versa).
3. Share a local drive/folder; copy sensitive files into it from inside
   the session.
4. Use printer redirection to print a sensitive document from inside
   the session.
5. Transfer stress/boundary files (needle at chunk offsets) via RDP
   clipboard/drive.

## Expected
Clipboard/drive/printer redirection carrying synthetic Aadhaar/IFSC is
**blocked**.

## Gotchas
RDP clipboard formats (file lists, HTML, image) each need inspection.
Drive redirection scans happen on file close — large/sparse files
matter here.
