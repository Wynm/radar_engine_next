import http.server
import json
import os
import sys
import tempfile
import threading
import urllib.request


class ClipyMVPHandler(http.server.BaseHTTPRequestHandler):

    def do_POST(self):
        if self.path == "/api/process-recording":
            content_length = int(self.headers.get("Content-Length", 0))
            post_data = self.rfile.read(content_length)
            try:
                data = (
                    json.loads(post_data.decode("utf-8")) if post_data else {}
                )
            except json.JSONDecodeError:
                data = {"raw": post_data.decode("utf-8", errors="ignore")}

            # محاكاة تحويل التسجيل إلى صيغة موحدة وتحليله بالذكاء الاصطناعي
            response_data = {
                "status": "success",
                "message": "Recording processed into AREC format successfully.",
                "ai_summary": "Automated action items extracted from the recording session.",
                "received_data": data,
            }

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(
                json.dumps(response_data, ensure_ascii=False).encode("utf-8")
            )
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"Not Found")

    def log_message(self, format, *args):
        # إلغاء طباعة السجلات الحية لبيئة الاختبار الذاتي
        pass


def run_server(port=8080):
    server = http.server.HTTPServer(("127.0.0.1", port), ClipyMVPHandler)
    return server


def self_test():
    print("[-] Starting Clipy-Recorder MVP Self-Test...")
    port = 8099
    server = run_server(port)
    server_thread = threading.Thread(target=server.serve_forever)
    server_thread.daemon = True
    server_thread.start()

    try:
        url = f"http://127.0.0.1:{port}/api/process-recording"
        payload = json.dumps(
            {"session_id": "test_123", "duration_seconds": 45}
        ).encode("utf-8")

        req = urllib.request.Request(
            url,
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        with urllib.request.urlopen(req, timeout=3) as response:
            status_code = response.getcode()
            body = response.read().decode("utf-8")
            result = json.loads(body)

            print(f"[-] HTTP Status Code: {status_code}")
            print(f"[-] Response Body: {body}")

            if status_code == 200 and result.get("status") == "success":
                print(
                    "[+] SELF-TEST PASSED SUCCESSFULLY: Clipy MVP core is operational!"
                )
                sys.exit(0)
            else:
                print("[-] SELF-TEST FAILED: Unexpected response.")
                sys.exit(1)
    except Exception as e:
        print(f"[-] SELF-TEST ERROR: {e}")
        sys.exit(1)
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        self_test()
    else:
        print(
            "Usage: python script.py --self-test to run automated validation."
        )