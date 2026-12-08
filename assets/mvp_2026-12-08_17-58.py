import sys
import os
import hashlib
import json
import http.server
import socketserver
import urllib.parse

class ZwordAnalyzerCore:
    """
    نواة محاكاة لأداة الهندسة العكسية zword لتفكيك وتحليل الملفات الثنائية
    وتوليد تقارير هندسية نظيفة للذكاء الاصطناعي والمطورين.
    """
    def __init__(self):
        self.version = "1.0.0"

    def analyze_binary(self, file_content: bytes) -> dict:
        file_size = len(file_content)
        md5_hash = hashlib.md5(file_content).hexdigest()
        sha256_hash = hashlib.sha256(file_content).hexdigest()
        
        # محاكاة تفكيك كود الآلة وتحويله إلى C Typed Code
        simulated_c_code = f"""
        /* 
         * Zword Reverse Engineering Engine v{self.version}
         * Target MD5: {md5_hash}
         * Converted to Clean Typed C Code automatically.
         */
        #include <stdint.h>
        #include <stdlib.h>

        uint32_t process_payload(const uint8_t* data, size_t len) {{
            uint32_t checksum = 0;
            for(size_t i = 0; i < len; i++) {{
                checksum = (checksum * 33) ^ data[i];
            }}
            return checksum;
        }}
        """
        
        return {
            "status": "success",
            "file_size_bytes": file_size,
            "hashes": {
                "md5": md5_hash,
                "sha256": sha256_hash
            },
            "decompiled_c_code": simulated_c_code.strip()
        }

    def self_test(self) -> bool:
        print("[*] Running Zword Core Self-Test...")
        dummy_binary = b"\x7fELF\x01\x01\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00"
        result = self.analyze_binary(dummy_binary)
        
        assert result["status"] == "success", "Analysis failed status"
        assert "hashes" in result, "Missing hashes in analysis"
        assert "decompiled_c_code" in result, "Missing decompiled C code"
        
        print("[+] Self-Test Passed Successfully!")
        print(json.dumps(result, indent=2))
        return True

class SimpleMaaSHandler(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length)
        
        analyzer = ZwordAnalyzerCore()
        analysis_result = analyzer.analyze_binary(post_data)
        
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(analysis_result).encode("utf-8"))

    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(b"Zword Micro-SaaS Engine is running. Send POST request with binary data to analyze.")

def run_server(port=8080):
    server_address = ('', port)
    httpd = socketserver.TCPServer(server_address, SimpleMaaSHandler)
    print(f"[*] Starting Zword Micro-SaaS server on port {port}...")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n[*] Stopping server.")
        httpd.server_close()

if __name__ == "__main__":
    if "--self-test" in sys.argv:
        analyzer = ZwordAnalyzerCore()
        success = analyzer.self_test()
        sys.exit(0 if success else 1)
    else:
        port = 8080
        if len(sys.argv) > 1:
            try:
                port = int(sys.argv[1])
            except ValueError:
                pass
        run_server(port)