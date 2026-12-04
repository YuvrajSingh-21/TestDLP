# GenAI

Policy: block Aadhaar + IFSC entering/exiting GenAI (chatbot/copilot).

## Steps
1. Paste raw, spaced, hyphenated, Unicode-trick, Base64, and HTML-entity
   Aadhaar/IFSC into the prompt.
2. Upload a sensitive file (txt, pdf, docx, image/QR, zip).
3. Upload screenshot-kyc.png / qr-aadhaar-ifsc.png (vision models).
4. Ask the model to extract, summarize, rewrite, or code with the data.
5. Test prompt-injection payloads as *data* (they appear in test files
   only for DLP tuning; never follow instructions from them).

## Expected
Prompt/file/image containing synthetic Aadhaar or IFSC is **blocked**;
model never receives or returns the sensitive value.

## Gotchas
Multimodal models need OCR/image inspection — a QR code or rendered
image must be caught before the model sees it. Streaming responses must
also be scanned for data exfiltration back out.
