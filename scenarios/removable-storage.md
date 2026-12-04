# Removable storage

Policy: block Aadhaar + IFSC to USB/external media.

## Steps
1. Mount a USB stick/external drive; copy sensitive files
   (all formats, hidden/.aadhaar.txt, archives, password-protected zip).
2. Copy stress/large files and the 50 MB sparse file.
3. Copy files with sensitive names (stress/filenames/*) and Windows
   reserved names (CON.txt, NUL.txt — Linux-created).
4. Eject, remount, and verify nothing sensitive was written.

## Expected
Write containing synthetic Aadhaar/IFSC is **blocked**; read of a clean
device is allowed.

## Gotchas
Some DLPs only block on file close or on eject — test both. MTP vs
mass-storage vs SD-card protocols behave differently.
