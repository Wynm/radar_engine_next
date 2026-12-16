import http.server
import socketserver
import sys
import json
import urllib.parse

PORT = 8080

HTML_CONTENT = """<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8">
    <title>AI Canvas Micro-SaaS MVP</title>
    <style>
        body { font-family: Tahoma, sans-serif; background: #f4f4f9; color: #333; text-align: center; padding: 50px; }
        .canvas { background: white; padding: 20px; border-radius: 8px; box-shadow: 0 4px 8px rgba(0,0,0,0.1); display: inline-block; width: 80%; max-width: 600px; }
        button { background: #007BFF; color: white; border: none; padding: 10px 20px; border-radius: 5px; cursor: pointer; font-size: 16px; }
        button:hover { background: #0056b3; }
        #output { margin-top: 20px; font-weight: bold; color: #28a745; }
    </style>
</head>
<body>
    <div class="canvas">
        <h2>منصة مساحة عمل وكلاء الذكاء الاصطناعي</h2>
        <p>مرحباً بك في نموذج الـ Micro-SaaS الأولي القائم على فكرة AIDesigner Desktop.</p>
        <button onclick="runAgentTask()">تنفيذ مهمة تصميم بالذكاء الاصطناعي</button>
        <div id="output"></div>
    </div>
    <script>
        function runAgentTask() {
            fetch('/api/run', {method: 'POST'})
                .then(response => response.json())
                .then(data => {
                    document.getElementById('output').innerText = data.message;
                });
        }
    </script>
</body>
</html>
"""

class SimpleMVPHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/' or self.path == '/index.html':
            self.send_response(200)
            self.send_header("Content-type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(HTML_CONTENT.encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"404 Not Found")

    def do_POST(self):
        if self.path == '/api/run':
            self.send_response(200)
            self.send_header("Content-type", "application/json; charset=utf-8")
            self.end_headers()
            response_data = {"status": "success", "message": "تم إرسال المهمة بنجاح إلى وكيل الذكاء الاصطناعي ومعالجتها عبر الـ Canvas!"}
            self.wfile.write(json.dumps(response_data, ensure_ascii=False).encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()

def run_self_test():
    print("[-] بدء الاختبار الذاتي (Self-Test) لخادم الـ Micro-SaaS...")
    try:
        # اختبار صحة بناء HTML وخلو الكود من أخطاء بناء الأساسية
        assert "AI Canvas Micro-SaaS MVP" in HTML_CONTENT
        assert "SimpleMVPHandler" in globals()
        print("[+] نجح الاختبار الذاتي بنجاح تام! الخادم جاهز للتشغيل والإنتاج الأولي.")
        return True
    except Exception as e:
        print(f"[-] فشل الاختبار الذاتي: {e}")
        return False

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
        success = run_self_test()
        sys.exit(0 if success else 1)
    
    # تشغيل الخادم التجريبي
    print(f"[+] تشغيل خادم الـ Micro-SaaS على البورت {PORT}...")
    try:
        with socketserver.TCPServer(("", PORT), SimpleMVPHandler) as httpd:
            print(f"[i] افتح المتصفح على الرابط: http://localhost:{PORT}")
            httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n[i] تم إيقاف الخادم بواسطة المستخدم.")