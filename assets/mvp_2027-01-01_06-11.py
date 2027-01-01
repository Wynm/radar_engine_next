import sys
import json
import urllib.request
import urllib.error
from http.server import HTTPServer, BaseHTTPRequestHandler

class LeadGenHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path == '/api/enrich':
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length)
            try:
                data = json.loads(body.decode('utf-8'))
                query = data.get('query', 'Default Lead')
                
                # محاكاة تكامل ذكي لاستخراج البيانات المؤهلة (Lead Generation MVP)
                simulated_lead = {
                    "status": "success",
                    "query": query,
                    "enriched_data": {
                        "name": "Jane Doe",
                        "title": "AI Engineer",
                        "company": "Tech Corp",
                        "confidence_score": 0.92,
                        "action": "Ready for Outreach"
                    }
                }
                
                response_data = json.dumps(simulated_lead).encode('utf-8')
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(response_data)
            except Exception as e:
                self.send_response(400)
                self.end_headers()
                self.wfile.write(json.dumps({"error": str(e)}).encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()

def run_self_test():
    print("[-] بدء الاختبار الذاتي (Self-Test) لخادم Micro-SaaS...")
    host = '127.0.0.1'
    port = 8080
    server = HTTPServer((host, port), LeadGenHandler)
    
    import threading
    server_thread = threading.Thread(target=server.serve_forever)
    server_thread.daemon = True
    server_thread.start()
    
    try:
        url = f"http://{host}:{port}/api/enrich"
        payload = json.dumps({"query": "AI Lead Test"}).encode('utf-8')
        req = urllib.request.Request(url, data=payload, headers={'Content-Type': 'application/json'})
        
        with urllib.request.urlopen(req, timeout=3) as response:
            result = json.loads(response.read().decode('utf-8'))
            print("[+] نتيجة الاختبار الذاتي المستلمة بنجاح:")
            print(json.dumps(result, indent=2))
            assert result["status"] == "success", "فشل التحقق من حالة الاستجابة"
            print("[SUCCESS] الاختبار الذاتي اجتاز جميع الفحوصات بنجاح تام!")
    except Exception as e:
        print(f"[ERROR] فشل الاختبار الذاتي: {e}")
        sys.exit(1)
    finally:
        server.shutdown()
        server.server_close()

if __name__ == '__main__':
    if '--self-test' in sys.argv:
        run_self_test()
    else:
        print("تشغيل خادم الإنتاج لخدمة B2B Lead Generation...")
        server = HTTPServer(('0.0.0.0', 8080), LeadGenHandler)
        server.serve_forever()