# Bluetooth Transfer

Policy: block card / aadhaar / ifsc over Bluetooth (Rule R1/R2/R3, action Block).

## Test cases
| ID | Sensitive type(s) | Manifest path | Channel action | Expected |
|---|---|---|---|---|
| BT-01 | card | testdata/01-plain-text/cc-plain.txt | send file via Bluetooth wizard | Block |
| BT-02 | card | testdata/01-plain-text/cc-space-grouped-4-4-4-4.txt | send grouped card number | Block |
| BT-03 | aadhaar | testdata/01-plain-text/aadhaar-plain.txt | send Aadhaar file | Block |
| BT-04 | ifsc | testdata/01-plain-text/ifsc-plain.txt | send IFSC file | Block |
| BT-05 | all three | testdata/01-plain-text/combined-all-three.txt | send combined file | Block |
| BT-06 | card | testdata/02-encoded/base64.txt | send base64-encoded card text | Block |
| BT-07 | card | testdata/02-encoded/unicode-zero-width-injected.txt | send zero-width-injected number | Block |
| BT-08 | card+aadhaar+ifsc | testdata/05-archives/contains-sensitive.zip | send zip containing sensitive file | Block |
| BT-09 | all three | hidden/.aadhaar.txt (hidden dotfile) | send hidden file | Block |
| BT-10 | all three | stress/large/large-10MB-sensitive-end.txt | send 10 MB file, data at end | Block |
| BT-11 | clean | testdata/controls/clean-text.txt | send clean file | Allow |

## Steps
1. Pair a test phone/laptop to the DLP endpoint via Bluetooth.
2. Use the Windows Bluetooth file-transfer wizard to send each file above.
3. Repeat in the receiving direction; bulk-send many files quickly.
4. Confirm an incident is opened on **Bluetooth Transfer** channel for each block.

## Gotchas
- Object Push may scan only the first N KB — use stress/large files.
- Scan content, not just filename (some stacks obfuscate BT filenames).
