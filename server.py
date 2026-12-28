#!/usr/bin/env python3
"""
DevArmory Local Preview Server (devarmory.org)
Serves static assets for DevArmory and handles PWA files with proper MIME types.
"""

import os
import sys
from http import HTTPStatus
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

PORT = 8766
PUBLIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "public")

class DevArmoryHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=PUBLIC_DIR, **kwargs)

    def end_headers(self):
        # Enable CORS and disable aggressive caching for local dev
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
        super().end_headers()

def run(port=PORT):
    server_address = ("0.0.0.0", port)
    httpd = ThreadingHTTPServer(server_address, DevArmoryHandler)
    print("\n" + "="*60)
    print(" ⚔️  DevArmory — The Developer's Everyday Utility Armory Running")
    print("="*60)
    print(f" • Open in your browser:  http://localhost:{port}")
    print(" • Target Domain:         https://devarmory.org")
    print("="*60)
    print(" 100% Client-Side • Fast • Privacy-First • Ad-Monetized\n")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping DevArmory server...")
        httpd.server_close()

if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else PORT
    run(port)
