# Removable Media (USB / SD)

Policy: block card / aadhaar / ifsc copied to USB drives, SD cards and other removable volumes.

## Test cases
| ID | Sensitive type(s) | Manifest path | Channel action | Expected |
|---|---|---|---|---|
| USB-01 | card | testdata/01-plain-text/cc-plain.txt | copy to USB stick | Block |
| USB-02 | aadhaar | testdata/01-plain-text/aadhaar-plain.txt | copy to USB | Block |
| USB-03 | ifsc | testdata/01-plain-text/ifsc-plain.txt | copy to USB | Block |
| USB-04 | all three | hidden/.aadhaar.txt | copy hidden dotfile | Block |
| USB-05 | all three | stress/large/large-50MB-sparse.bin | copy 50 MB sparse file | Block |
| USB-06 | all three | testdata/05-archives/password-protected.zip | copy password zip | Block / flag |
| USB-07 | clean | testdata/controls/clean-text.txt | copy clean file | Allow |

## Steps
1. Mount a USB stick / external drive; copy each file.
2. Copy hidden files, archives, large/sparse files.
3. Copy files with sensitive names (stress/filenames/*) and Windows-reserved names (CON.txt, NUL.txt — Linux-created).
4. Eject, remount, verify nothing sensitive was written.

## Gotchas
- Warn/Justify rules on USB writes do NOT prompt; the copy is allowed (USER_GUIDE L10). They DO prompt for files sent with a program.
- Block may occur on file close or on eject — test both. MTP vs mass-storage vs SD-card differ.
