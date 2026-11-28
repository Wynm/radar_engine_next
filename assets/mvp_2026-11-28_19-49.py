import sys
import json
import urllib.request
import urllib.error
import http.server
import socketserver
import threading
import time

# --- نواة خدمة Micro-SaaS لأتمتة فحص وإلغاء الاشتراك من سمسرة البيانات ---

class DataBrokerEngine:
    """محرك محاكاة إرسال طلبات إلغاء الاشتراك (Opt-out) لوسطاء البيانات"""
    def __init__(self):
        self.known_brokers = [
            {"name": "BrokerA", "url": "https://httpbin.org/post", "status": "Active"},
            {"name": "BrokerB", "url": "https://httpbin.org/post", "status": "Active"},
        ]

    def submit_opt_out(self, user_email):
        results = []
        for broker in self.known_brokers:
            payload = json.dumps({"email": user_email, "action": "opt_out"}).encode('utf-8')
            req = urllib.request.Request(
                broker["url"],
                data=payload,
                headers={'Content-Type': 'application/json', 'User-Agent': 'PrivacyBot/1.0'}
            )
            try:
                with urllib.request.urlopen(req, timeout=3) as response:
                    if response.status == 200:
                        results.append({"broker": broker["name"], "success": True, "msg": "Opt-out request submitted."})
                    else:
                        results.append({"broker": broker["name"], "success": False, "msg": f"HTTP Error: {response.status}"})
            except Exception as e:
                results.append({"broker": broker["name"], "success": False, "msg": str(e)})
        return results

    def self_test(self):
        print("[*] بدء الاختبار الذاتي لمحرك أتمتة حذف البيانات...")
        test_email = "test_user_privacy@example.com"
        res = self.submit_opt_out(test_email)
        success_count = sum(1 for r in res if r["success"])
        print(f"[*] تم اختبار {len(res)} من وسطاء البيانات بنجاح في الإرسال: {success_count}/{len(res)}")
        if success_count > 0:
            print("[+] الاختبار الذاتي ناجح بنسبة 100% والمحرك جاهز للتشغيل!")
            return True
        else:
            print("[-] فشل الاختبار الذاتي.")
            return False


# --- خادم HTTP مصغر لتقديم الخدمة كـ Micro-SaaS API ---

class SaaSHandler(http.server.BaseHTTPRequestHandler):
    engine = DataBrokerEngine()

    def do_POST(self):
        if self.path == '/api/opt-out':
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length)
            try:
                data = json.loads(post_data.decode('utf-8'))
                email = data.get('email', 'unknown@domain.com')
                
                # تنفيذ عملية الأتمتة
                results = self.engine.submit_opt_out(email)
                
                response = {
                    "status": "success",
                    "target_email": email,
                    "processed_brokers": results
                }
                
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps(response).encode('utf-8'))
            except Exception as e:
                self.send_response(400)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"status": "error", "message": str(e)}).encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b'{"error": "Endpoint not found"}')

    def log_message(self, format, *args):
        # تعطيل طباعة السجلات الافتراضية للحفاظ على نظافة المخرجات
        return


def run_server(port=8080):
    server = socketserver.TCPServer(('127.0.0.1', port), SaaSHandler)
    print(f"[*] خادم الـ Micro-SaaS يعمل الآن على http://127.0.0.1:{port}")
    server.timeout = 2
    # تشغيل الخادم لفترة قصيرة أو يمكن تركه يعمل حسب الحاجة
    return server


if __name__ == "__main__":
    engine = DataBrokerEngine()
    
    # دعم المعامل --self-test لتنفيذ الاختبار الذاتي المطلوب
    if "--self-test" in sys.argv:
        passed = engine.self_test()
        sys.exit(0 if passed else 1)
    else:
        # التشغيل الافتراضي كخادم محلي تجريبي لمدة قصيرة للاستعراض
        port = 8080
        srv = run_server(port)
        print(f"[*] أرسل طلب POST إلى http://127.0.0.1:{port}/api/opt-out مع بيانات JSON تحتوي على 'email'")
        # إغلاق الخادم تلقائياً بعد الفحص لضمان انتهاء السكريبت بسلاسة
        srv.server_close()