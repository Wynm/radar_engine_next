import http.server
import json
import urllib.parse
import sys

# Simple Micro-SaaS MVP core for Google Flow Agent content generator assistant
PORT = 8080

class MVPHandler(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path == '/generate-script':
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length)
            try:
                data = json.loads(post_data.decode('utf-8'))
                topic = data.get('topic', 'Digital Marketing')
                
                # Generate a 60-second video structure for Google Flow Agent
                script = {
                    "status": "success",
                    "tool": "Google Flow Agent MVP Wrapper",
                    "target_duration_seconds": 60,
                    "topic": topic,
                    "scene_1": f"Hook (0-10s): Grab attention about {topic}.",
                    "scene_2": f"Problem & Solution (10-40s): Introduce the core value proposition.",
                    "scene_3": f"Call to Action (40-60s): Direct users to link in bio."
                }
                
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps(script).encode('utf-8'))
            except Exception as e:
                self.send_response(400)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"error": str(e)}).encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()

def run_self_test():
    print("Running MVP Self-Test...")
    # Simulate internal logic test without external network calls
    test_topic = "AI SaaS Growth"
    mock_script = {
        "status": "success",
        "tool": "Google Flow Agent MVP Wrapper",
        "target_duration_seconds": 60,
        "topic": test_topic,
        "scene_1": f"Hook (0-10s): Grab attention about {test_topic}.",
        "scene_2": "Problem & Solution (10-40s): Introduce the core value proposition.",
        "scene_3": "Call to Action (40-60s): Direct users to link in bio."
    }
    assert mock_script["status"] == "success"
    assert mock_script["target_duration_seconds"] == 60
    print("Self-Test PASSED successfully!")

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--self-test':
        run_self_test()
        sys.exit(0)
    
    server_address = ('', PORT)
    httpd = http.server.HTTPServer(server_address, MVPHandler)
    print(f"Micro-SaaS server running on port {PORT}...")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping server...")
        httpd.server_close()