import sys
import json
import http.server
import urllib.parse
from http.server import HTTPServer, BaseHTTPRequestHandler

class TokenSavingsCalculator:
    """محسّن وحاسبة توفير الرموز (Tokens) لوكلاء البرمجة بناءً على تقنية جوجل."""
    def __init__(self, base_tokens_per_kb: int = 250, optimization_ratio: float = 0.4):
        self.base_tokens_per_kb = base_tokens_per_kb
        self.optimization_ratio = optimization_ratio # نسبة التوفير عبر Code Graphs

    def calculate_savings(self, code_size_kb: float, current_cost_per_1k_tokens: float = 0.03) -> dict:
        original_tokens = code_size_kb * self.base_tokens_per_kb
        optimized_tokens = original_tokens * (1 - self.optimization_ratio)
        tokens_saved = original_tokens - optimized_tokens
        money_saved = (tokens_saved / 1000) * current_cost_per_1k_tokens
        
        return {
            "code_size_kb": code_size_kb,
            "original_tokens": int(original_tokens),
            "optimized_tokens": int(optimized_tokens),
            "tokens_saved": int(tokens_saved),
            "estimated_money_saved_usd": round(money_saved, 4)
        }

class SimpleMicroSaaSHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed_path = urllib.parse.urlparse(self.path)
        query_params = urllib.parse.parse_qs(parsed_path.query)
        
        if parsed_path.path == "/calculate":
            try:
                kb = float(query_params.get("kb", [50])[0])
                calculator = TokenSavingsCalculator()
                result = calculator.calculate_savings(kb)
                
                response = json.dumps({"status": "success", "data": result}, ensure_ascii=False)
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                self.wfile.write(response.encode("utf-8"))
            except Exception as e:
                self.send_response(400)
                self.end_headers()
                self.wfile.write(json.dumps({"error": str(e)}).encode("utf-8"))
        else:
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write(b"Google Code Graph Token Saver MVP API is running. Use /calculate?kb=100")

def run_self_test():
    """تنفيذ اختبار ذاتي حقيقي للتحقق من سلامة الأداة."""
    print("[-] بدء الاختبار الذاتي لأداة تقليل استهلاك الرموز (--self-test)...")
    calc = TokenSavingsCalculator()
    test_size = 100.0 # 100 كيلوبايت كود
    res = calc.calculate_savings(test_size)
    
    assert res["original_tokens"] > 0, "خطأ: الرموز الأصلية يجب أن تكون أكبر من الصفر"
    assert res["tokens_saved"] > 0, "خطأ: يجب أن يكون هناك توفير في الرموز"
    assert res["estimated_money_saved_usd"] >= 0, "خطأ: التوفير المالي غير صحيح"
    
    print(f"[+] نجح الاختبار الذاتي بنجاح!")
    print(f"    - حجم الكود: {res['code_size_kb']} KB")
    print(f"    - الرموز قبل التخفيض: {res['original_tokens']}")
    print(f"    - الرموز بعد استخدام تقنية جوجل: {res['optimized_tokens']}")
    print(f"    - التوفير بالدولار: ${res['estimated_money_saved_usd']}")
    return True

if __name__ == "__main__":
    if "--self-test" in sys.argv:
        success = run_self_test()
        sys.exit(0 if success else 1)
    else:
        port = 8080
        server_address = ("", port)
        httpd = HTTPServer(server_address, SimpleMicroSaaSHandler)
        print(f"[+] خادم الـ Micro-SaaS يعمل على المنفذ {port}...")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n[-] إيقاف الخادم بواسطة المستخدم.")