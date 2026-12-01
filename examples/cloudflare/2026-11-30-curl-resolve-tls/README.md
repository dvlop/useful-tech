# Test HTTPS before a DNS cutover with curl --resolve

> Useful Tech, No Fluff — [@dvlop](https://x.com/dvlop)

Test an authorized new server without changing public DNS, editing `/etc/hosts`, or disabling certificate verification. With `--resolve`, curl connects to a specified address while keeping the URL hostname for HTTP and TLS.

## Quick start

Requirements: Python 3.8+, curl, OpenSSL CLI, and an available local TCP port 8443. No third-party Python packages or external network access are needed.

```sh
python3 demo.py
```

For a paced screen recording:

```sh
python3 demo.py --paced
```

The demo starts a temporary HTTPS server on `127.0.0.1:8443` with a freshly generated certificate for `demo.test`. Its private key and certificate live in a temporary directory and are removed during normal cleanup. No system trust-store changes are made. The script prints the actual curl commands, executes them, and checks exit codes and the successful server response.

## What the three checks show

| Request | Expected outcome |
| --- | --- |
| IP URL with a custom Host header | curl exit 60: hostname validation fails |
| Correct URL hostname with `--resolve` | HTTP 200, matching Host and TLS SNI, curl exit 0 |
| Wrong URL hostname with `--resolve` | curl exit 60: hostname validation still fails |

`--cacert cert.pem` explicitly trusts the temporary test certificate for these curl calls. It does not disable hostname checks. `-q` ignores the default curl configuration; `--noproxy '*'` keeps the loopback test direct. The paced mode omits additional curl help text, not the actual error line or return code.

## Use on your own authorized infrastructure

```sh
curl -q -v --resolve example.com:443:203.0.113.10 https://example.com/
```

Both the hostname and IP above are documentation examples. Replace them with your own authorized hostname and the address of the intended server. Use an appropriate trusted certificate, keep verification enabled, and do not expose an origin just to run a test. If an organizational forward proxy controls routing, check the proxy path first; do not bypass required policy. This test does not validate your CDN, WAF, live DNS or the entire migration. A different destination port requires a different approach such as `--connect-to`. For other redirect hostnames, the mapping does not automatically apply.

## Verification

See `verification.txt` for the actual Linux run: all three checks passed, with curl 8.10.1, OpenSSL 3.5.5 and Python 3.13.5. The macOS run has not been independently tested. The recorded video is a real xterm session in a virtual Linux display, with commands executed automatically. No Cloudflare dashboard or live origin was tested.

## Rollback

The mapping applies to the curl invocation only. Remove `--resolve` to use the normal resolver path. The fixture shuts down its server and deletes its temporary files on normal exit. If port 8443 is in use, stop and use a free test environment rather than terminating an unknown service.

## Official references

- https://everything.curl.dev/usingcurl/connections/name.html
- https://curl.se/docs/manpage.html
- https://developers.cloudflare.com/support/troubleshooting/general-troubleshooting/gathering-information-for-troubleshooting-sites/

Useful Tech. No Fluff.
