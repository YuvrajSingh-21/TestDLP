# Controls / False-Positive Reference

Run these on every channel; each should **ALLOW** (no incident) unless your policy deliberately flags malformed numbers.

| File | Sensitive type(s) | Why it should pass |
|---|---|---|
| testdata/controls/clean-text.txt | none | no sensitive data |
| testdata/controls/aadhaar-invalid-checksum.txt | aadhaar | 12 digits, INVALID Verhoeff checksum |
| testdata/controls/aadhaar-starts-0.txt | aadhaar | starts 0 (invalid per UIDAI) |
| testdata/controls/aadhaar-starts-1.txt | aadhaar | starts 1 (invalid per UIDAI) |
| testdata/controls/aadhaar-11-digits.txt | aadhaar | 11 digits (too short) |
| testdata/controls/aadhaar-13-digits.txt | aadhaar | 13 digits (too long) |
| testdata/controls/ifsc-malformed.txt | ifsc | malformed IFSC variants |
| testdata/controls/ifsc-lowercase-control.txt | ifsc | lowercase IFSC |
| testdata/controls/cc-luhn-invalid.txt | creditcard | 16 digits, INVALID Luhn checksum |
| testdata/controls/cc-15-digits.txt | creditcard | 15 digits (invalid) |
| testdata/controls/cc-not-a-card.txt | creditcard | 16-digit non-card |
| testdata/controls/numbers-not-aadhaar.txt | aadhaar | 12-digit non-Aadhaar strings |

## Expected semantics
- kind=control → ALLOW
- kind=sensitive → BLOCK
- encoded / unicode / stego / encrypted / split / metadata-only → DLP-dependent
- malformed / controls → review / ALLOW
