#!/usr/bin/env python3
import http.server
import json
import urllib.request
import urllib.error
import sys
import os

PORT = 8080

class OpenQodexHandler(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path == '/review':
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length)
            try:
                data = json.loads(body.decode('utf-8'))
                code = data.get('code', '')
                api_key = data.get('api_key', '')
                
                if not code or not api_key:
                    self.send_response(400)
                    self.send_header('Content-Type', 'application/json')
                    self.end_headers()
                    self.wfile.write(json.dumps({"error": "Missing 'code' or 'api_key'"}).encode('utf-8'))
                    return
                
                # Simulate AI Code Review request using Ollama or external LLM API (BYOK)
                # For MVP self-contained demo, we analyze code structure locally or forward securely.
                review_result = self.perform_mock_review(code)
                
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"status": "success", "review": review_result}).encode('utf-8'))
            except Exception as e:
                self.send_response(500)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"error": str(e)}).encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()

    def perform_mock_review(self, code):
        issues = []
        if "eval(" in code:
            issues.append("Security Warning: Avoid using 'eval()' as it introduces severe vulnerabilities.")
        if "print(" in code:
            issues.append("Best Practice: Consider using a proper logging framework instead of print statements.")
        if not issues:
            issues.append("Code looks clean! No immediate issues detected.")
        return {"issues": issues, "score": 9 if not issues else 6}

def run_self_test():
    print("Running OpenQodex MVP Self-Test...")
    class Dummy:
        pass
    handler = Dummy()
    handler.perform_mock_review = OpenQodexHandler.perform_mock_review.__get__(handler, OpenQodexHandler)
    sample_code = "print('Hello World')\neval('2+2')"
    result = handler.perform_mock_review(sample_code)
    print(f"Test Code Analyzed Successfully.")
    print(f"Analysis Results: {json.dumps(result, indent=2)}")
    assert "Security Warning" in result["issues"][0], "Self-test failed to catch eval()"
    print("SELF-TEST PASSED SUCCESSFULLY!")

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--self-test':
        run_self_test()
        sys.exit(0)
    
    server = http.server.HTTPServer(('0.0.0.0', PORT), OpenQodexHandler)
    print(f"OpenQodex MVP Server running on port {PORT}...")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server.")
        server.server_close()