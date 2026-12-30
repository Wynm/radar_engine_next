import sys
import json
import hashlib
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

class PalmSDKMicroSaaS:
    """
    نواة خدمة Micro-SaaS لمحاكاة SDK التعرف على كف اليد (محلي بالكامل بدون مكتبات خارجية).
    تتيح تسجيل بصمة الكف (512-byte digital signature) والمطابقة (1:1).
    """
    def __init__(self):
        self.db = {} # تخزين محلي تجريبي للبصمات

    def extract_palm_feature(self, raw_data: str) -> str:
        """محاكاة استخراج بصمة رقمية بحجم ثابت من البيانات المدخلة."""
        return hashlib.sha256(raw_data.encode('utf-8')).hexdigest()

    def register_user(self, user_id: str, raw_data: str) -> bool:
        feature = self.extract_palm_feature(raw_data)
        self.db[user_id] = feature
        return True

    def verify_user(self, user_id: str, raw_data: str) -> bool:
        if user_id not in self.db:
            return False
        current_feature = self.extract_palm_feature(raw_data)
        return self.db[user_id] == current_feature

# خادم HTTP مصغر لتقديم الخدمة برمجياً
class SaaSHandler(BaseHTTPRequestHandler):
    sdk = PalmSDKMicroSaaS()

    def do_POST(self):
        parsed_path = urlparse(self.path)
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length).decode('utf-8')
        
        try:
            data = json.loads(body) if body else {}
        except json.JSONDecodeError:
            self.send_response(400)
            self.end_headers()
            self.wfile.write(b'{"error": "Invalid JSON"}')
            return

        if parsed_path.path == '/api/register':
            user_id = data.get('user_id')
            raw_data = data.get('palm_data')
            if user_id and raw_data:
                success = self.sdk.register_user(user_id, raw_data)
                self.send_response(200)
                self.end_headers()
                self.wfile.write(json.dumps({"success": success, "message": "Registered successfully"}).encode())
                return

        elif parsed_path.path == '/api/verify':
            user_id = data.get('user_id')
            raw_data = data.get('palm_data')
            if user_id and raw_data:
                is_match = self.sdk.verify_user(user_id, raw_data)
                self.send_response(200)
                self.end_headers()
                self.wfile.write(json.dumps({"match": is_match}).encode())
                return

        self.send_response(404)
        self.end_headers()
        self.wfile.write(b'{"error": "Not Found"}')

    def log_message(self, format, *args):
        # تعطيل سجلات الخادم الافتراضية للحفاظ على نظافة المخرجات
        pass

def run_self_test():
    """تنفيذ اختبار ذاتي حقيقي للتحقق من سلامة النواة."""
    print("[*] بدء الاختبار الذاتي (Self-Test) لـ PalmSDK Micro-SaaS...")
    sdk = PalmSDKMicroSaaS()
    
    # 1. اختبار التسجيل
    uid = "employee_001"
    sample_scan = "sensor_matrix_data_xyz_123"
    reg_res = sdk.register_user(uid, sample_scan)
    assert reg_res == True, "فشل في عملية التسجيل!"
    print("[+] اختبار التسجيل: نجح ✓")

    # 2. اختبار المطابقة الصحيحة (1:1)
    match_res = sdk.verify_user(uid, sample_scan)
    assert match_res == True, "فشل في مطابقة البصمة الصحيحة!"
    print("[+] اختبار المطابقة الناجحة: نجح ✓")

    # 3. اختبار المطابقة الخاطئة
    wrong_match = sdk.verify_user(uid, "wrong_sensor_data")
    assert wrong_match == False, "تم قبول بصمة غير صحيحة خطأً!"
    print("[+] اختبار رفض البصمة الخاطئة: نجح ✓")

    print("[🎉] اجتازت الأداة جميع اختبارات التشغيل الذاتي بنجاح تام (0 أخطاء).")

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--self-test':
        run_self_test()
    else:
        port = 8080
        server = HTTPServer(('127.0.0.1', port), SaaSHandler)
        print(f"[*] خادم Micro-SaaS يعمل الآن على http://127.0.0.1:{port}")
        print("[*] لتنفيذ الاختبار الذاتي شغل الكود بالطريقة التالية: python script.py --self-test")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\n[*] إيقاف الخادم.")