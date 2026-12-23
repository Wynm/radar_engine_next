import sys
import json
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

# نواة خدمة تحليل المشاعر المصغرة لمختبرات الذكاء الاصطناعي (Micro-SaaS Core)

DATABASE = [
    {"model": "GPT-4", "lab": "OpenAI", "comment": "Amazing capabilities, very impressive reasoning!", "sentiment": "positive"},
    {"model": "Claude 3", "lab": "Anthropic", "comment": "Good coding, but sometimes too restrictive.", "sentiment": "neutral"},
    {"model": "Gemini 1.5", "lab": "Google", "comment": "Terrible rate limits, very disappointed.", "sentiment": "negative"}
]

def analyze_sentiment(text):
    text_lower = text.lower()
    pos_words = ["amazing", "impressive", "good", "great", "love"]
    neg_words = ["terrible", "disappointed", "bad", "worst", "slow"]
    
    pos_count = sum(1 for w in pos_words if w in text_lower)
    neg_count = sum(1 for w in neg_words if w in text_lower)
    
    if pos_count > neg_count:
        return "positive"
    elif neg_count > pos_count:
        return "negative"
    return "neutral"

class SimpleAILabsHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed_path = urlparse(self.path)
        path = parsed_path.path
        query = parse_qs(parsed_path.query)
        
        if path == "/api/sentiment":
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            
            lab_filter = query.get("lab", [None])[0]
            data = DATABASE
            if lab_filter:
                data = [item for item in DATABASE if item["lab"].lower() == lab_filter.lower()]
                
            response = {"status": "success", "count": len(data), "data": data}
            self.wfile.write(json.dumps(response, ensure_ascii=False).encode("utf-8"))
            
        elif path == "/":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            html = "<h1>AI Labs Sentiment Tracker (Micro-SaaS)</h1><p>Use /api/sentiment?lab=OpenAI</p>"
            self.wfile.write(html.encode("utf-8"))
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"Not Found")

def run_self_test():
    print("[-] Running Self-Test...")
    # Test sentiment analysis
    assert analyze_sentiment("This model is amazing!") == "positive", "Test failed for positive sentiment"
    assert analyze_sentiment("Terrible experience and slow.") == "negative", "Test failed for negative sentiment"
    assert analyze_sentiment("It is okay.") == "neutral", "Test failed for neutral sentiment"
    
    # Test database logic
    openai_items = [i for i in DATABASE if i["lab"] == "OpenAI"]
    assert len(openai_items) == 1, "Test failed for database filtering"
    
    print("[+] All Self-Tests Passed Successfully!")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
        run_self_test()
        sys.exit(0)
        
    server_address = ('', 8080)
    httpd = HTTPServer(server_address, SimpleAILabsHandler)
    print("[-] Starting AI Labs Sentiment Micro-SaaS on port 8080...")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n[-] Stopping server.")
        httpd.server_close()