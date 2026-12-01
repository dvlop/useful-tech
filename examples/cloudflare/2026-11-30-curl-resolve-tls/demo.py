#!/usr/bin/env python3
"""Local HTTPS test; no external network, no trust-store changes."""
import argparse
import http.server
import os
import shlex
import ssl
import sys
import subprocess
import tempfile
import threading
import time
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--paced', action='store_true', help='Pause between steps for screen recording')
args = parser.parse_args()

def pause(seconds):
    if args.paced:
        time.sleep(seconds)

class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        body = (f'HTTP 200 | Host: {self.headers.get("Host")}\n'
                f'TLS SNI: {getattr(self.connection, "demo_sni", None)}\n').encode()
        self.send_response(200)
        self.send_header('Content-Type', 'text/plain')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def log_message(self, *args):
        pass

class LabServer(http.server.HTTPServer):
    def handle_error(self, request, client_address):
        # Clients abort TLS/HTTP when hostname verification fails.
        if not isinstance(sys.exc_info()[1], (ConnectionResetError, BrokenPipeError)):
            super().handle_error(request, client_address)

def sni_callback(sock, name, context):
    sock.demo_sni = name

def check(label, options, expected_code, expected_text, show=True):
    cmd = ['curl', '-q', '-sS', '--noproxy', '*', '--max-time', '5', '--cacert', 'cert.pem', *options]
    print(f'\n{label}', flush=True)
    if show:
        print('$ ' + shlex.join(cmd[:9]) + ' \\\n  ' + shlex.join(cmd[9:]), flush=True)
    pause(2)
    result = subprocess.run(cmd, capture_output=True, text=True)
    output = (result.stdout + result.stderr).strip()
    if args.paced and result.returncode:
        print(output.splitlines()[0], flush=True)
        print("(Additional curl help text omitted)", flush=True)
    else:
        print(output, flush=True)
    print(f'curl exit: {result.returncode}', flush=True)
    assert result.returncode == expected_code, (label, result.returncode, result.stderr)
    assert all(s in result.stdout + result.stderr for s in expected_text), label
    pause(3)

with tempfile.TemporaryDirectory(prefix='curl-tls-demo-') as tmp:
    os.chdir(tmp)
    Path('cert.cnf').write_text('''[req]\nprompt = no\ndistinguished_name = dn\nx509_extensions = ext\n[dn]\nCN = demo.test\n[ext]\nsubjectAltName = DNS:demo.test\nbasicConstraints = critical,CA:TRUE\nkeyUsage = critical,digitalSignature,keyEncipherment,keyCertSign\nextendedKeyUsage = serverAuth\n''')
    subprocess.run(['openssl','req','-x509','-newkey','rsa:2048','-nodes','-days','1','-config','cert.cnf','-keyout','key.pem','-out','cert.pem'], check=True, capture_output=True)
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain('cert.pem','key.pem')
    context.set_servername_callback(sni_callback)
    with LabServer(('127.0.0.1', 8443), Handler) as server:
        server.socket = context.wrap_socket(server.socket, server_side=True)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        print('LOCAL HTTPS LAB | 127.0.0.1:8443 | cert: demo.test', flush=True)
        print('Temporary certificate. No DNS or system trust changes.', flush=True)
        pause(2)
        try:
            check('1. IP URL + Host header: TLS fails', ['-H','Host: demo.test:8443','https://127.0.0.1:8443/'], 60, [])
            check('2. --resolve: correct name, IP and TLS', ['--resolve','demo.test:8443:127.0.0.1','https://demo.test:8443/'], 0, ['HTTP 200','Host: demo.test:8443','TLS SNI: demo.test'])
            check('3. Wrong hostname: TLS still fails', ['--resolve','wrong.test:8443:127.0.0.1','https://wrong.test:8443/'], 60, [])
            print('\n3/3 checks passed. TLS verification stayed ON.', flush=True)
            print('No -k. No hosts file changes. No external requests.', flush=True)
        finally:
            server.shutdown()
            thread.join()
    os.chdir('/')
