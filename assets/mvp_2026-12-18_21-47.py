#!/usr/bin/env python3
"""
AI-IAM Micro-SaaS Core: API Key & Agent Identity Management Engine
Supports instant self-test via `--self-test` argument using standard libraries only.
"""

import sys
import os
import json
import hmac
import hashlib
import base64
import time
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

class AIIdentityManager:
    def __init__(self):
        # تخزين وهمي مؤقت (في الإنتاج يتم ربطه بقاعدة بيانات)
        self.keys_db = {}

    def generate_api_key(self, owner_id: str, identity_type: str = "human") -> str:
        """يولد مفتاح وصول شبيه بنظام Stripe (sk_live_...)"""
        random_bytes = os.urandom(24)
        token = base64.urlsafe_b64encode(random_bytes).decode('utf-8').rstrip('=')
        prefix = "sk_ai_" if identity_type == "agent" else "sk_live_"
        api_key = f"{prefix}{owner_id}_{token}"
        
        # تخزين بيانات المفتاح
        self.keys_db[api_key] = {
            "owner": owner_id,
            "type": identity_type,
            "created_at": time.time(),
            "active": True
        }
        return api_key

    def validate_key(self, api_key: str) -> bool:
        """التحقق من صحة وصلاحية المفتاح"""
        if api_key in self.keys_db and self.keys_db[api_key]["active"]:
            return True
        return False

# تهيئة النواة العامة
iam_core = AIIdentityManager()

class SimpleIAMHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        parsed_path = urlparse(self.path)
        if parsed_path.path == "/api/v1/keys/generate":
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length)
            try:
                data = json.loads(body.decode('utf-8'))
                owner = data.get("owner", "anonymous")
                itype = data.get("type", "human")
                
                new_key = iam_core.generate_api_key(owner, itype)
                
                response = {"status": "success", "api_key": new_key}
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps(response).encode('utf-8'))
            except Exception as e:
                self.send_response(400)
                self.end_headers()
                self.wfile.write(json.dumps({"error": str(e)}).encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()

    def do_GET(self):
        parsed_path = urlparse(self.path)
        if parsed_path.path == "/health":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "healthy", "service": "AI-IAM Micro-SaaS"}).encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()

def run_self_test():
    print("[*] Running AI-IAM Self-Test...")
    
    # 1. اختبار توليد مفتاح بشري
    human_key = iam_core.generate_api_key("user_123", "human")
    assert human_key.startswith("sk_live_user_123_"), "Human key prefix failed!"
    print(f"  [PASS] Generated Human Key: {human_key}")

    # 2. اختبار توليد مفتاح وكيل ذكاء اصطناعي (AI Agent)
    agent_key = iam_core.generate_api_key("agent_99", "agent")
    assert agent_key.startswith("sk_ai_agent_99_"), "AI Agent key prefix failed!"
    print(f"  [PASS] Generated AI Agent Key: {agent_key}")

    # 3. اختبار التحقق من الصلاحية
    assert iam_core.validate_key(human_key) == True, "Valid human key rejected!"
    assert iam_core.validate_key("sk_live_fake_key") == False, "Invalid key accepted!"
    print("  [PASS] Key validation logic works correctly.")

    print("[SUCCESS] All AI-IAM core self-tests passed successfully!")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
        run_self_test()
        sys.exit(0)
    
    # التشغيل كخادم خفيف عند عدم تمرير المعلمة
    port = 8080
    server = HTTPServer(('0.0.0.0', port), SimpleIAMHandler)
    print(f"[*] AI-IAM Micro-SaaS Server running on port {port}...")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[*] Shutting down server.")
        server.server_close()