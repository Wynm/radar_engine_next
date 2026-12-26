#!/usr/bin/env python3
import sys
import json
import time
import os
import http.server
import socketserver
from urllib.parse import urlparse, parse_qs

# نظام إدارة الذاكرة الموحدة والمهام المحلي (Second Brain MVP for Local AI)
class LocalMemoryEngine:
    def __init__(self, storage_file="local_memory_db.json"):
        self.storage_file = storage_file
        self.memory = self._load_memory()

    def _load_memory(self):
        if os.path.exists(self.storage_file):
            try:
                with open(self.storage_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
        return {"context": {}, "tasks": [], "logs": []}

    def save_memory(self):
        with open(self.storage_file, "w", encoding="utf-8") as f:
                    json.dump(self.memory, f, ensure_ascii=False, indent=2)

    def add_context(self, key, value):
        self.memory["context"][key] = {
            "value": value,
            "timestamp": time.time()
        }
        self.save_memory()
        return True

    def get_context(self, key):
        return self.memory["context"].get(key, {}).get("value", None)

    def add_task(self, task_description):
        task = {
            "id": len(self.memory["tasks"]) + 1,
            "description": task_description,
            "status": "PENDING",
            "created_at": time.time()
        }
        self.memory["tasks"].append(task)
        self.save_memory()
        return task

    def run_self_test(self):
        print("[-] Running Self-Test for Local Memory Engine...")
        # Test 1: Context Storage
        self.add_context("test_key", "Frontier Open Model on Laptop")
        val = self.get_context("test_key")
        assert val == "Frontier Open Model on Laptop", f"Context test failed! Got: {val}"
        print("[+] Context Storage Test Passed.")

        # Test 2: Task Management
        task = self.add_task("Deploy local open-source model pipeline")
        assert task["id"] > 0, "Task creation failed!"
        print("[+] Task Management Test Passed.")

        # Test 3: Persistence
        self.save_memory()
        assert os.path.exists(self.storage_file), "Persistence file not created!"
        print("[+] Persistence Test Passed.")
        
        print("[SUCCESS] All Local Second Brain MVP self-tests passed successfully!")
        return True

# خادم HTTP مصغر لتقديم الخدمة محلياً بدون أي مكتبات خارجية
class SimpleHTTPHandler(http.server.BaseHTTPRequestHandler):
    engine = LocalMemoryEngine()

    def do_GET(self):
        parsed_url = urlparse(self.path)
        path = parsed_url.path
        query = parse_qs(parsed_url.query)

        if path == "/":
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            response = {
                "status": "online",
                "message": "Local Frontier AI Second Brain Engine is running",
                "endpoints": ["/context?key=X&value=Y", "/tasks?add=Text"]
            }
            self.wfile.write(json.dumps(response, ensure_ascii=False).encode("utf-8"))
        
        elif path == "/context":
            key = query.get("key", [None])[0]
            val = query.get("value", [None])[0]
            
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            
            if key and val:
                self.engine.add_context(key, val)
                res = {"status": "saved", "key": key, "value": val}
            elif key:
                res = {"key": key, "value": self.engine.get_context(key)}
            else:
                res = {"context": self.engine.memory["context"]}
                
            self.wfile.write(json.dumps(res, ensure_ascii=False).encode("utf-8"))
            
        elif path == "/tasks":
            add_desc = query.get("add", [None])[0]
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            
            if add_desc:
                t = self.engine.add_task(add_desc)
                res = {"status": "task_added", "task": t}
            else:
                res = {"tasks": self.engine.memory["tasks"]}
                
            self.wfile.write(json.dumps(res, ensure_ascii=False).encode("utf-8"))
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"Not Found")

    def log_message(self, format, *args):
        # تعطيل طباعة السجلات الافتراضية للحفاظ على نظافة المخرجات
        return

def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
        engine = LocalMemoryEngine()
        success = engine.run_self_test()
        sys.exit(0 if success else 1)
    
    port = 8080
    print(f"[*] Starting Local Second Brain Micro-SaaS Server on http://localhost:{port}")
    print("[*] Use --self-test to run automated tests.")
    with socketserver.TCPServer(("", port), SimpleHTTPHandler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n[!] Server stopped by user.")

if __name__ == "__main__":
    main()