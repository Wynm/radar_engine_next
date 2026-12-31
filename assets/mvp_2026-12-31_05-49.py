#!/usr/bin/env python3
"""
Trapman Core MVP - Honeypot for AI Attack Agents
Applies local HTTP simulation and self-test mechanism using standard libraries only.
"""

import http.server
import socketserver
import threading
import urllib.request
import sys
import json

PORT = 8085

class TarpitHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        # Simulate endless decoy shipping leads to exhaust AI agent tokens
        response_data = {
            "status": "success",
            "message": "Welcome to Global Cargo Tracking decoy API.",
            "next_checkpoint": f"http://localhost:{PORT}/track?id=endless_loop"
        }
        self.wfile.write(json.dumps(response_data).encode('utf-8'))

    def log_message(self, format, *args):
        # Suppress server logs during normal operation for cleanliness
        return

def run_server(stop_event):
    with socketserver.TCPServer(("", PORT), TarpitHandler) as httpd:
        httpd.timeout = 1.0
        while not stop_event.is_set():
            httpd.handle_request()

def self_test():
    print("[*] Running Trapman MVP Self-Test...")
    stop_event = threading.Event()
    server_thread = threading.Thread(target=run_server, args=(stop_event,))
    server_thread.daemon = True
    server_thread.start()

    try:
        url = f"http://localhost:{PORT}/"
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req, timeout=2) as response:
            status = response.status
            body = response.read().decode('utf-8')
            
        if status == 200 and "endless_loop" in body:
            print("[+] Self-Test Passed: Trapman Honeypot responded correctly to AI agent probe.")
            sys.exit(0)
        else:
            print("[-] Self-Test Failed: Unexpected response.")
            sys.exit(1)
    except Exception as e:
        print(f"[-] Self-Test Failed with error: {e}")
        sys.exit(1)
    finally:
        stop_event.set()
        server_thread.join()

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
        self_test()
    else:
        print(f"Starting Trapman Tarpit Server on port {PORT}...")
        stop_event = threading.Event()
        try:
            run_server(stop_event)
        except KeyboardInterrupt:
            print("\nShutting down Trapman server.")
            stop_event.set()