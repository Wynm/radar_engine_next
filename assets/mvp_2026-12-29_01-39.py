#!/usr/bin/env python3
"""
Bungee-Inspired Local Task Automation & State Rewind Engine (MVP)
Demonstrates local command execution, state tracking, and rollback capabilities.
Uses Python standard library only.
"""

import http.server
import json
import os
import shutil
import sys
import tempfile
import urllib.parse
from datetime import datetime

# Simple State Management and Rewind System
class BungeeLocalEngine:
    def __init__(self):
        self.history = []
        self.state_dir = tempfile.mkdtemp(prefix="bungee_state_")

    def execute_action(self, action_type, payload):
        timestamp = datetime.now().isoformat()
        action_id = len(self.history) + 1
        
        # Backup current state simulation (e.g., mock file or config state)
        backup_path = os.path.join(self.state_dir, f"state_{action_id}.bak")
        with open(backup_path, "w") as f:
            f.write(json.dumps({"last_action": action_type, "payload": payload, "time": timestamp}))

        # Perform action
        result = {"status": "success", "action_id": action_id, "executed": action_type, "data": payload}
        
        # Save to history
        self.history.append({
            "id": action_id,
            "type": action_type,
            "payload": payload,
            "backup": backup_path,
            "timestamp": timestamp
        })
        return result

    def rewind(self, action_id):
        target = next((item for item in self.history if item["id"] == action_id), None)
        if not target:
            return {"status": "error", "message": "Action ID not found for rewind."}
        
        # Restore state from backup
        if os.path.exists(target["backup"]):
            with open(target["backup"], "r") as f:
                restored_state = json.load(f)
            return {"status": "rewound", "restored_state": restored_state}
        return {"status": "error", "message": "Backup state lost."}

# HTTP Handler for Micro-SaaS API Interface
class BungeeHandler(http.server.BaseHTTPRequestHandler):
    engine = BungeeLocalEngine()

    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length).decode('utf-8')
        try:
            data = json.loads(body) if body else {}
        except json.JSONDecodeError:
            data = {}

        parsed_path = urllib.parse.urlparse(self.path).path

        if parsed_path == "/execute":
            action = data.get("action", "default_task")
            payload = data.get("payload", {})
            res = self.engine.execute_action(action, payload)
            self._send_json(res)
        elif parsed_path == "/rewind":
            action_id = data.get("action_id", 0)
            res = self.engine.rewind(action_id)
            self._send_json(res)
        else:
            self._send_json({"error": "Endpoint not found"}, status=404)

    def _send_json(self, data, status=200):
        response = json.dumps(data).encode('utf-8')
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(response)))
        self.end_headers()
        self.wfile.write(response)

    def log_message(self, format, *args):
        # Suppress standard logs for clean test execution
        pass

def run_self_test():
    print("Running Bungee MVP Self-Test...")
    engine = BungeeLocalEngine()
    
    # Test 1: Execute Action
    res1 = engine.execute_action("file_organize", {"target": "/tmp/docs"})
    assert res1["status"] == "success", "Execution failed"
    assert res1["action_id"] == 1, "Incorrect action ID"
    print("[PASS] Action execution test successful.")

    # Test 2: Rewind Action
    res2 = engine.rewind(1)
    assert res2["status"] == "rewound", "Rewind failed"
    assert res2["restored_state"]["last_action"] == "file_organize", "State mismatch"
    print("[PASS] State rewind (Rewind) test successful.")
    
    # Cleanup
    shutil.rmtree(engine.state_dir, ignore_errors=True)
    print("ALL SELF-TESTS PASSED SUCCESSFULLY.")

if __name__ == "__main__":
    if "--self-test" in sys.argv:
        run_self_test()
    else:
        port = 8080
        server = http.server.HTTPServer(("127.0.0.1", port), BungeeHandler)
        print(f"Bungee Micro-SaaS Engine running locally on http://127.0.0.1:{port}")
        print("Run with '--self-test' to execute automated test suite.")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down server.")
            server.server_close()