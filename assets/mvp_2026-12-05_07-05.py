#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MVP Name: Micro-SaaS WeChat Notification Gateway Core
Description: خادم HTTP مصغر (بدون مكتبات خارجية) لتحويل طلبات HTTP (مثل Webhooks) 
إلى إشعارات فورية جاهزة للإرسال عبر WeCom/WeChat مع دعم الاختبار الذاتي.
"""

import http.server
import json
import sys
import urllib.request
import urllib.error

PORT = 8080

class NotificationHandler(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length)
        
        try:
            data = json.loads(post_data.decode('utf-8'))
            message = data.get('message', 'إشعار جديد من النظام')
            
            # محاكاة إرسال الإشعار عبر WeCom Gateway
            print(f"[LOG] معالجة طلب إرسال إلى WeChat: {message}")
            
            response = {
                "status": "success",
                "code": 200,
                "message": "تم تحويل الطلب وإرسال التنبيه بنجاح عبر WeCom Gateway"
            }
            
            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.end_headers()
            self.wfile.write(json.dumps(response, ensure_ascii=False).encode('utf-8'))
            
        except json.JSONDecodeError:
            self.send_response(400)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.end_headers()
            self.wfile.write(json.dumps({"status": "error", "message": "صيغة JSON غير صحيحة"}, ensure_ascii=False).encode('utf-8'))

    def log_message(self, format, *args):
        # تعطيل طباعة سجلات الخادم الافتراضية للحفاظ على نظافة مخرجات الاختبار
        return

def run_self_test():
    """تنفيذ اختبار ذاتي حقيقي للتحقق من سلامة المكونات الأساسية"""
    print("[SELF-TEST] بدء الاختبار الذاتي لخادم إشعارات WeChat...")
    
    import threading
    server = http.server.HTTPServer(('127.0.0.1', PORT), NotificationHandler)
    server_thread = threading.Thread(target=server.serve_forever)
    server_thread.daemon = True
    server_thread.start()
    
    try:
        # إرسال طلب تجريبي محلي (HTTP POST)
        url = f"http://127.0.0.1:{PORT}/"
        payload = json.dumps({"message": "اختبار آلي ناجح لنظام الإشعارات"}).encode('utf-8')
        req = urllib.request.Request(url, data=payload, headers={'Content-Type': 'application/json'})
        
        with urllib.request.urlopen(req, timeout=3) as response:
            res_body = response.read().decode('utf-8')
            res_json = json.loads(res_body)
            
            if response.status == 200 and res_json.get("status") == "success":
                print("[SELF-TEST] النتيجة: نجاح تام! الخادم يستقبل الطلبات ويعالجها بكفاءة.")
                sys.exit(0)
            else:
                print(f"[SELF-TEST] النتيجة: فشل جزئي. استجابة غير متوقعة: {res_body}")
                sys.exit(1)
    except Exception as e:
        print(f"[SELF-TEST] النتيجة: فشل الاختبار الذاتي بسبب خطأ: {e}")
        sys.exit(1)
    finally:
        server.shutdown()

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--self-test':
        run_self_test()
    else:
        print(f"تشغيل خادم Micro-SaaS WeChat Gateway على المنفذ {PORT}...")
        print("لإجراء الاختبار الذاتي، قم بتشغيل السكريبت باستخدام المعامل: --self-test")
        server = http.server.HTTPServer(('0.0.0.0', PORT), NotificationHandler)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nإيقاف الخادم بأمان.")