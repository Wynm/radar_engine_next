#!/usr/bin/env python3
"""
Skyfall Local AI Proxy & Screen Context Simulator (MVP)
This script acts as a local-first coordination engine that reads mock screen contexts,
simulates local AI planning (via Gemma/CoreAI logic), and executes local actions securely.
It supports a built-in HTTP server for local API access and a `--self-test` mode.
"""

import http.server
import json
import os
import sys
import urllib.parse

PORT = 8080

class SkyfallLocalHandler(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path == '/v1/analyze':
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length)
            try:
                data = json.loads(post_data.decode('utf-8'))
                screen_text = data.get('screen_text', '')
                
                # Local-first analysis simulation (Privacy-focused, no cloud upload)
                action_plan = self.generate_local_plan(screen_text)
                
                response = {
                    "status": "success",
                    "mode": "local-first",
                    "engine": "Gemma/Apple-CoreAI-Simulator",
                    "plan": action_plan
                }
                
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps(response).encode('utf-8'))
            except Exception as e:
                self.send_response(400)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"error": str(e)}).encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()
            
    def generate_local_plan(self, text):
        # Deterministic local rule-based intelligence for MVP
        if "error" in text.lower():
            return "Suggested Action: Isolate stack trace, search local documentation."
        elif "budget" in text.lower():
            return "Suggested Action: Summarize financial columns and secure local spreadsheet."
        else:
            return f"Suggested Action: Processed {len(text)} characters locally without cloud leak."

def run_self_test():
    print("[INFO] Running Skyfall MVP Self-Test...")
    handler = SkyfallLocalHandler
    # Test internal logic directly
    dummy_text = "Error: Null pointer exception in module allocation."
    # Instantiating a mock logic check
    dummy_instance = object.__new__(handler)
    plan = dummy_instance.generate_local_plan(dummy_text)
    
    print(f"[TEST INPUT] {dummy_text}")
    print(f"[TEST OUTPUT] {plan}")
    
    if "Isolate stack trace" in plan:
        print("[SUCCESS] Self-test passed successfully! Local intelligence engine is operational.")
        return True
    else:
        print("[FAIL] Self-test failed.")
        return False

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--self-test':
        success = run_self_test()
        sys.exit(0 if success else 1)
    else:
        server_address = ('', PORT)
        httpd = http.server.HTTPServer(server_address, SkyfallLocalHandler)
        print(f"[INFO] Skyfall Local-First AI Engine running on port {PORT}...")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n[INFO] Shutting down Skyfall server.")
            httpd.server_close()