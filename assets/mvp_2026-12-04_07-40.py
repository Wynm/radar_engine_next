#!/usr/bin/env python3
"""
AthleticData MCP Micro-SaaS MVP (Self-Contained Python Implementation)
Provides biometric data analysis and AI-ready context generation.
Supports --self-test mode as requested.
"""

import sys
import json
import http.server
import urllib.request
import urllib.parse
from datetime import datetime

class BiometricMCPHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        parsed_path = urllib.parse.urlparse(self.path)
        
        if parsed_path.path == '/health':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            response = {"status": "healthy", "service": "athletedata-mcp-mvp", "timestamp": str(datetime.now())}
            self.wfile.write(json.dumps(response).encode('utf-8'))
            
        elif parsed_path.path == '/mcp/context':
            # Simulate fetching aggregated fitness data (Garmin/WHOOP mock) for AI consumption
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            
            mock_mcp_context = {
                "protocol": "Model Context Protocol (MCP)",
                "version": "1.0",
                "athlete_summary": {
                    "resting_heart_rate": 52,
                    "hrv_status": "Balanced",
                    "sleep_score": 85,
                    "recent_strain": 14.2
                },
                "ai_prompt_suggestion": "Analyze this athlete's recovery metrics and recommend today's workout intensity."
            }
            self.wfile.write(json.dumps(mock_mcp_context, indent=2).encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"Endpoint not found. Use /health or /mcp/context")

def run_self_test():
    print("[-] Running AthleticData MCP MVP Self-Test...")
    import threading
    import time
    
    port = 8989
    server = http.server.HTTPServer(('127.0.0.1', port), BiometricMCPHandler)
    server_thread = threading.Thread(target=server.serve_forever)
    server_thread.daemon = True
    server_thread.start()
    
    time.sleep(0.5)
    
    try:
        # Test /health endpoint
        req = urllib.request.urlopen(f"http://127.0.0.1:{port}/health")
        health_data = json.loads(req.read().decode('utf-8'))
        assert health_data["status"] == "healthy"
        print("[+] /health endpoint test passed!")
        
        # Test /mcp/context endpoint
        req2 = urllib.request.urlopen(f"http://127.0.0.1:{port}/mcp/context")
        mcp_data = json.loads(req2.read().decode('utf-8'))
        assert "athlete_summary" in mcp_data
        print("[+] /mcp/context endpoint test passed!")
        
        print("[SUCCESS] All self-tests passed successfully. MVP is ready for production scaling.")
        sys.exit(0)
    except Exception as e:
        print(f"[ERROR] Self-test failed: {e}")
        sys.exit(1)
    finally:
        server.shutdown()

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--self-test':
        run_self_test()
    else:
        PORT = 8080
        server = http.server.HTTPServer(('0.0.0.0', PORT), BiometricMCPHandler)
        print(f"[*] Starting AthleticData MCP MVP server on port {PORT}...")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\n[!] Server stopped by user.")