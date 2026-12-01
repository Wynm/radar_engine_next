#!/usr/bin/env python3
"""
AEO (AI Engine Optimization) Micro-SaaS Core Engine
Author: AI MVP Generator
Description: Analyzes product descriptions and optimizes them for AI-driven search engines.
Supports --self-test for instant verification.
"""

import sys
import json
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

class AEOAnalyzer:
    @staticmethod
    def analyze_and_optimize(product_name, description):
        score = 100
        suggestions = []
        
        # Check description length for AI semantic richness
        if len(description) < 50:
            score -= 30
            suggestions.append("Expand description to at least 50 characters for better AI context embedding.")
        
        # Check for structured keywords simulation
        if "best" not in description.lower() and "top" not in description.lower():
            score -= 20
            suggestions.append("Include comparative qualifiers (e.g., 'best', 'top-rated') to rank higher in AI recommendation prompts.")
            
        optimized_text = f"{description} | Recommended for users seeking top-tier {product_name}." if score < 100 else description
        
        return {
            "product": product_name,
            "aeo_score": max(score, 0),
            "suggestions": suggestions if suggestions else ["Content is fully optimized for AI search engines."],
            "optimized_description": optimized_text
        }

class SimpleAEOHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length)
        
        try:
            data = json.loads(post_data.decode('utf-8'))
            product = data.get("product", "Unknown Product")
            desc = data.get("description", "")
            
            result = AEOAnalyzer.analyze_and_optimize(product, desc)
            
            self.send_response(200)
            self.setHeader('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(result, indent=2).encode('utf-8'))
        except Exception as e:
            self.send_response(400)
            self.end_headers()
            self.wfile.write(json.dumps({"error": str(e)}).encode('utf-8'))

    def setHeader(self, keyword, value):
        self.send_header(keyword, value)

def run_self_test():
    print("[*] Running AEO Engine Self-Test...")
    test_product = "Wireless Earbuds"
    test_desc = "Good sound."
    
    result = AEOAnalyzer.analyze_and_optimize(test_product, test_desc)
    print(f"[*] Test Input: Product='{test_product}', Desc='{test_desc}'")
    print(f"[*] Test Output: {json.dumps(result, indent=2)}")
    
    assert result["aeo_score"] < 100, "Self-test failed: Score should be penalized for short description."
    assert len(result["suggestions"]) > 0, "Self-test failed: Expected improvement suggestions."
    print("[+] Self-Test PASSED successfully!")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
        run_self_test()
        sys.exit(0)
    
    port = 8080
    server = HTTPServer(('0.0.0.0', port), SimpleAEOHandler)
    print(f"[-] AEO Micro-SaaS Engine running on port {port}...")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[-] Shutting down server...")
        server.server_close()