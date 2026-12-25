#!/usr/bin/env python3
"""
PlainReq & Magic-Scraper Hybrid Micro-SaaS Core (MVP)
Author: AI Assistant
Description: خادم HTTP محلي بسيط لإدارة واجهات الـ API واختبار البيانات محلياً مع دعم الفحص الذاتي.
"""

import http.server
import json
import sys
import urllib.request
import urllib.error

PORT = 8080

class MVPHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/health' or self.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'application/json; charset=utf-8')
            self.end_headers()
            response_data = {
                "status": "success",
                "message": "Micro-SaaS API & Scraper Core is running successfully.",
                "endpoints": ["/health", "/api/test"]
            }
            self.wfile.write(json.dumps(response_data, ensure_ascii=False).encode('utf-8'))
        elif self.path == '/api/test':
            self.send_response(200)
            self.send_header('Content-type', 'application/json; charset=utf-8')
            self.end_headers()
            sample_data = {
                "tool": "PlainReq/Magic-Scraper Hybrid",
                "data_extracted": "Mock local scraping result active.",
                "ready_for_production": True
            }
            self.wfile.write(json.dumps(sample_data, ensure_ascii=False).encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b'{"error": "Not Found"}')

def run_self_test():
    print("[-] بدء الاختبار الذاتي (Self-Test) لخادم الـ MVP...")
    import threading
    import time
    
    server = http.server.HTTPServer(('127.0.0.1', PORT), MVPHandler)
    server_thread = threading.Thread(target=server.serve_forever)
    server_thread.daemon = True
    server_thread.start()
    
    time.sleep(1) # الانتظار قليلاً لضمان عمل الخادم
    
    try:
        url = f"http://127.0.0.1:{PORT}/health"
        req = urllib.request.urlopen(url)
        status_code = req.getcode()
        body = req.read().decode('utf-8')
        
        print(f"[-] حالة الاتصال بالخادم المحلي: {status_code}")
        print(f"[-] محتوى الاستجابة: {body}")
        
        if status_code == 200 and "success" in body:
            print("[✓] نجح الاختبار الذاتي بنجاح تام! النظام جاهز للتشغيل.")
            sys.exit(0)
        else:
            print("[X] فشل الاختبار الذاتي: استجابة غير متوقعة.")
            sys.exit(1)
    except Exception as e:
        print(f"[X] حدث خطأ أثناء الاختبار الذاتي: {e}")
        sys.exit(1)
    finally:
        server.shutdown()

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--self-test':
        run_self_test()
    else:
        print(f"[-] تشغيل خادم الـ MVP على المنفذ المحلي: {PORT}")
        print(f"[-] لتنفيذ الاختبار الذاتي شغل السكربت هكذا: python {sys.argv[0]} --self-test")
        server = http.server.HTTPServer(('127.0.0.1', PORT), MVPHandler)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\n[-] إيقاف الخادم بواسطة المستخدم.")
            server.server_close()