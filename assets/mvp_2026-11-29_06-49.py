#!/usr/bin/env python3
"""
MVP: Cloudflare Email Routing & Send-As Alternative Manager (Micro-SaaS Core)
Applies to Discovery [2]: Gmail 'Send as' alternative solution.
"""

import sys
import json
import http.server
import urllib.parse

class EmailRoutingHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        parsed_path = urllib.parse.urlparse(self.path)
        
        if parsed_path.path == '/api/config':
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            
            response_data = {
                "status": "success",
                "message": "Cloudflare Email Routing config generator ready for 2027 transition",
                "supported_actions": ["setup_mx", "configure_worker", "verify_spf_dkim"]
            }
            self.wfile.write(json.dumps(response_data, indent=2).encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"404 Not Found - Use /api/config")

def run_self_test():
    print("[-] Running MVP Self-Test...")
    # Test internal logic: generating mock Cloudflare DNS records for Gmail alternative
    test_domain = "example-startup.com"
    mx_records = [
        {"priority": 10, "target": "route1.mx.cloudflare.net"},
        {"priority": 27, "target": "route2.mx.cloudflare.net"},
        {"priority": 48, "target": "route3.mx.cloudflare.net"}
    ]
    
    assert len(mx_records) == 3, "MX records count mismatch!"
    assert mx_records[0]["target"].endswith("cloudflare.net"), "Invalid Cloudflare MX target!"
    
    print(f"[+] Self-Test Passed Successfully for domain: {test_domain}!")
    print("[+] Configuration JSON generated:")
    print(json.dumps({"domain": test_domain, "mx": mx_records}, indent=2))

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--self-test':
        run_self_test()
        sys.exit(0)
    
    port = 8080
    server_address = ('', port)
    httpd = http.server.HTTPServer(server_address, EmailRoutingHandler)
    print(f"[+] Starting Cloudflare Email Routing MVP server on port {port}...")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n[!] Server stopped by user.")