#!/usr/bin/env python3
"""
SirilLM Config Generator & Local Proxy MVP
يُستخدم هذا السكريبت لتوليد وتصدير إعدادات إعادة التوجيه لشبكات iOS (Surge/Stash) 
مع خادم HTTP محلي مصغر لاختبار دفق طلبات Siri واختبار الذاتي (--self-test).
"""

import sys
import json
import http.server
import socketserver
import threading
import urllib.request
import urllib.error

CONFIG_TEMPLATE = {
    "project": "SirilLM",
    "version": "1.0.0",
    "target_apis": ["GPT-4", "Claude-3.5", "Gemini-Pro"],
    "routing_rule": "DOMAIN-SUFFIX, siri.apple.com, DIRECT_TO_LLM_PROXY",
    "status": "Ready for iOS Deployment"
}

class LocalHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/health':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({"status": "active", "service": "SirilLM-Proxy"}).encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b'Not Found')
            
    def log_message(self, format, *args):
        # تعطيل طباعة سجلات الخادم الافتراضية للحفاظ على نظافة المخرجات
        return

def run_self_test():
    print("[*] بدء الاختبار الذاتي (Self-Test) لخادم SirilLM المحلي...")
    PORT = 8090
    server_address = ('127.0.0.1', PORT)
    
    httpd = socketserver.TCPServer(server_address, LocalHandler)
    server_thread = threading.Thread(target=httpd.serve_forever)
    server_thread.daemon = True
    server_thread.start()
    
    try:
        url = f"http://127.0.0.1:{PORT}/health"
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req, timeout=3) as response:
            body = response.read().decode('utf-8')
            data = json.loads(body)
            if response.status == 200 and data.get("status") == "active":
                print("[✔] نجح الاختبار الذاتي بنجاح! الخادم المحلي يعمل ويستجيب بشكل صحيح.")
                print(f"[✔] بيانات التكوين الافتراضية الجاهزة للعملاء: {json.dumps(CONFIG_TEMPLATE, ensure_ascii=False)}")
                sys.exit(0)
            else:
                print("[✘] فشل الاختبار الذاتي: استجابة غير متوقعة من الخادم.")
                sys.exit(1)
    except Exception as e:
        print(f"[✘] فشل الاختبار الذاتي بسبب خطأ في الاتصال: {e}")
        sys.exit(1)
    finally:
        httpd.shutdown()
        httpd.server_close()

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
        run_self_test()
    else:
        print("تشغيل عام: أداة توليد قواعد SirilLM لنظام iOS.")
        print("استخدم الوسيط `--self-test` لتنفيذ الاختبار الآلي.")
        print(json.dumps(CONFIG_TEMPLATE, indent=2, ensure_ascii=False))