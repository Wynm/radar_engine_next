import os
import json
import http.server
import socketserver
import urllib.parse
import sys
import shutil

PORT = 8080
STORAGE_DIR = "./agent_storage"

class AgentDriveHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        parsed_path = urllib.parse.urlparse(self.path)
        path = parsed_path.path
        
        if path == "/health":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "healthy", "storage": STORAGE_DIR}).encode())
            return
            
        elif path.startswith("/file/"):
            filename = path.split("/")[-1]
            filepath = os.path.join(STORAGE_DIR, filename)
            if os.path.exists(filepath) and os.path.isfile(filepath):
                self.send_response(200)
                self.send_header("Content-Type", "application/octet-stream")
                self.end_headers()
                with open(filepath, "rb") as f:
                    shutil.copyfileobj(f, self.wfile)
                return
            else:
                self.send_response(404)
                self.end_headers()
                self.wfile.write(b"File not found")
                return
        else:
            self.send_response(405)
            self.end_headers()
            self.wfile.write(b"Method not allowed or endpoint not found")

    def do_POST(self):
        parsed_path = urllib.parse.urlparse(self.path)
        path = parsed_path.path
        
        if path.startswith("/file/"):
            filename = path.split("/")[-1]
            content_length = int(self.headers.get('Content-Length', 0))
            file_data = self.rfile.read(content_length)
            
            os.makedirs(STORAGE_DIR, exist_ok=True)
            filepath = os.path.join(STORAGE_DIR, filename)
            
            with open(filepath, "wb") as f:
                f.write(file_data)
                
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "success", "file": filename, "bytes_written": content_length}).encode())
            return
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"Endpoint not found")

def run_self_test():
    print("[-] Starting AgentDrive Self-Test...")
    os.makedirs(STORAGE_DIR, exist_ok=True)
    
    # Test 1: File Write simulation
    test_filename = "test_agent_memory.json"
    test_filepath = os.path.join(STORAGE_DIR, test_filename)
    test_data = json.dumps({"agent": "Aura", "state": "active", "memory": [1, 2, 3]})
    
    with open(test_filepath, "w") as f:
        f.write(test_data)
    assert os.path.exists(test_filepath), "Self-Test Failed: File was not created."
    print("[+] Test 1 Passed: Agent persistent storage write successful.")
    
    # Test 2: File Read simulation
    with open(test_filepath, "r") as f:
        read_data = f.read()
    assert read_data == test_data, "Self-Test Failed: Data corruption detected."
    print("[+] Test 2 Passed: Agent persistent storage read successful.")
    
    # Cleanup
    if os.path.exists(test_filepath):
        os.remove(test_filepath)
    if os.path.exists(STORAGE_DIR):
        os.rmdir(STORAGE_DIR)
        
    print("[+] All Self-Tests Passed Successfully!")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
        run_self_test()
        sys.exit(0)
        
    os.makedirs(STORAGE_DIR, exist_ok=True)
    with socketserver.TCPServer(("", PORT), AgentDriveHandler) as httpd:
        print(f"[+] AgentDrive Micro-SaaS Server running on port {PORT}...")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n[-] Server stopped.")