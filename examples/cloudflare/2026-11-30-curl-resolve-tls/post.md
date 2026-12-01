# X post

Testing a new HTTPS server before switching DNS?

Don't use an IP URL with just a Host header. TLS can still fail.

Use curl --resolve instead. Keep the real hostname, pick the IP, and leave cert verification ON.

No DNS changes. No -k. Real local demo below.

# First reply (documentation)

The pattern:
`curl --resolve example.com:443:203.0.113.10 https://example.com/`

Replace both placeholders with your own authorized server details. This doesn't test your CDN/WAF path.

Docs: https://everything.curl.dev/usingcurl/connections/name.html

# Optional repository reply (only after upload and link verification)

Reproduce all 3 checks locally: no API keys, no extra Python packages, no system trust changes.

https://github.com/dvlop/useful-tech/tree/main/examples/cloudflare/2026-11-30-curl-resolve-tls

# Screen recording

Open Terminal in the extracted folder and execute `python3 demo.py --paced`.
Suggested English titles: "Test HTTPS before switching DNS", "Host header alone: TLS fails", "--resolve: correct hostname and IP", "Wrong hostname: still blocked", "No -k. No DNS changes."
