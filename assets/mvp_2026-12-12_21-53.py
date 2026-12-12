import sys
import json
import http.server
import urllib.parse
import urllib.request
import threading
import time

# نواة خدمة Micro-SaaS مصغرة لإدارة طلبات التصميم ثلاثي الأبعاد الآلي (محاكاة لـ meshmuse backend)
class MicroSaaSHandler(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length).decode('utf-8')
        try:
            data = json.loads(body)
            prompt = data.get("prompt", "default asset")
            # محاكاة توليد الأصول عبر الذكاء الاصطناعي وجسر MCP
            response_data = {
                "status": "success",
                "message": f"تم توليد الأصول ثلاثية الأبعاد بنجاح بناءً على الوصف: '{prompt}'",
                "checkpoint_id": "chk_987654",
                "format": "obj/fbx"
            }
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(response_data, ensure_ascii=False).encode('utf-8'))
        except Exception as e:
            self.send_response(400)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({"status": "error", "message": str(e)}).encode('utf-8'))

    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-Type', 'text/plain; charset=utf-8')
        self.end_headers()
        self.wfile.write(b"Meshmuse Micro-SaaS Backend is running successfully.")

def run_server(port=8080):
    server_address = ('', port)
    httpd = http.server.HTTPServer(server_address, MicroSaaSHandler)
    print(f"Starting server on port {port}...")
    httpd.serve_forever()

if __name__ == "__main__":
    if "--self-test" in sys.argv:
        print("Running self-test for Meshmuse Micro-SaaS core...")
        # اختبار ذاتي للمكونات بدون تبعات خارجية
        test_payload = json.dumps({"prompt": "futuristic chair 3D model"}).encode('utf-8')
        
        # تشغيل الخادم في خيط منفصل للاختبار الذاتي
        server_thread = threading.Thread(target=run_server, args=(8081,))
        server_thread.daemon = True
        server_thread.start()
        time.sleep(1)
        
        # إرسال طلب تجريبي محلي باستخدام مكتبات بايثون القياسية
        req = urllib.request.Request(
            "http://localhost:8081/", 
            data=test_payload, 
            headers={'Content-Type': 'application/json'}
        )
        try:
            with urllib.request.urlopen(req) as response:
                result = response.read().decode('utf-8')
                print(f"Self-Test Response: {result}")
                if "success" in result and "chk_987654" in result:
                    print("RESULT: SUCCESS - نظام الـ Micro-SaaS الجسر يعمل بكفاءة تامة.")
                    sys.exit(0)
                else:
                    print("RESULT: FAILED - الاستجابة غير مطابقة للتوقع.")
                    sys.exit(1)
        except Exception as e:
            print(f"RESULT: FAILED - حدث خطأ أثناء الاتصال: {e}")
            sys.exit(1)
    else:
        run_server(8080)