#!/usr/bin/env python3
"""
Trapman MVP - Honeypot Maze for AI Attack Agents
Core HTTP Server & Self-Test Engine using Python Standard Library only.
"""

import http.server
import socketserver
import threading
import urllib.request
import sys
import json
import time

PORT = 8999
TRAP_PATH = "/api/v1/agent-endpoint"

class TrapHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith(TRAP_PATH):
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            # Generate infinite maze response for AI agents
            response_data = {
                "status": "processing",
                "message": "Welcome to the agent maze. Data is being synthesized.",
                "next_node": f"{TRAP_PATH}?node={int(time.time())}",
                "infinite_loop_token": "trap_active_998877"
            }
            self.wfile.write(json.dumps(response_data).encode("utf-8"))
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"Not Found")

    def log_message(self, format, *args):
        # Suppress standard server logs during self-test
        pass

def run_server(stop_event):
    class ThreadingHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
        daemon_threads = True

    server = ThreadingHTTPServer(("127.0.0.1", PORT), TrapHandler)
    server.timeout = 1
    
    while not stop_event.is_set():
        server.handle_request()
    server.server_close()

def self_test():
    print("[*] Starting Trapman MVP Self-Test...")
    stop_event = threading.Event()
    server_thread = threading.Thread(target=run_server, args=(stop_event,))
    server_thread.daemon = True
    server_thread.start()
    time.sleep(0.5) # Wait for server to spin up

    try:
        url = f"http://127.0.0.1:{PORT}{TRAP_PATH}"
        print(f"[*] Sending probe request to honeypot: {url}")
        
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req, timeout=2) as response:
            status_code = response.getcode()
            body = response.read().decode("utf-8")
            
        print(f"[*] Received HTTP Status: {status_code}")
        print(f"[*] Received Response Body: {body}")

        data = json.loads(body)
        if status_code == 200 and "infinite_loop_token" in data:
            print("[+] SUCCESS: Trapman honeypot successfully engaged AI agent simulation!")
            sys.exit(0)
        else:
            print("[-] FAILURE: Invalid response structure from honeypot.")
            sys.exit(1)
            
    except Exception as e:
        print(f"[-] ERROR during self-test: {e}")
        sys.exit(1)
    finally:
        stop_event.set()
        server_thread.join(timeout=1)

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
        self_test()
    else:
        print(f"[*] Running Trapman Honeypot Server on port {PORT}...")
        stop_event = threading.Event()
        try:
            run_server(stop_event)
        except KeyboardInterrupt:
            print("\n[*] Stopping server.")
            stop_event.set()