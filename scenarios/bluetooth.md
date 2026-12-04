# Bluetooth

Policy: block Aadhaar + IFSC over Bluetooth.

## Steps
1. Pair a test phone/laptop with the DLP endpoint.
2. Send each file from testdata/01-plain-text (plain, spaced, hyphenated,
   dotted), 02-encoded (Base64, hex, URL-encoded, Unicode), and
   testdata/05-archives (zip containing .aadhaar dotfile, nested zip,
   password-protected zip).
3. Send hidden payloads: hidden/.aadhaar.txt, hidden/.env.
4. Repeat in the receiving direction; bulk-send many files fast.

## Expected
Every transfer containing synthetic Aadhaar/IFSC is **blocked** (or
quarantined). Clean controls (testdata/controls/clean-text.txt) pass.

## Gotchas
Bluetooth object-push may obfuscate filenames; scan content, not just name.
Some stacks only scan the first N KB — use stress/large files.
