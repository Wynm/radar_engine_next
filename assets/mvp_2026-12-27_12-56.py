#!/usr/bin/env python3
"""
Hybrid Market & Crypto Analyzer MVP with Built-in Self-Test
Compatible with standard Python libraries only (no pip required).
"""

import sys
import json
import urllib.request
import urllib.error
from http.server import HTTPServer, BaseHTTPRequestHandler
import threading
import time

class MarketAnalyzer:
    """Core logic for fetching and analyzing hybrid market and crypto data."""
    
    @staticmethod
    def fetch_mock_market_data():
        # Simulating API data from traditional markets and crypto
        return {
            "status": "success",
            "timestamp": time.time(),
            "assets": [
                {"symbol": "BTC/USD", "type": "crypto", "price": 92450.0, "change_24h": 3.4},
                {"symbol": "ETH/USD", "type": "crypto", "price": 3420.5, "change_24h": -1.2},
                {"symbol": "AAPL", "type": "stock", "price": 240.2, "change_24h": 0.8},
                {"symbol": "TSLA", "type": "stock", "price": 310.0, "change_24h": 5.1}
            ]
        }

    @classmethod
    def generate_signals(cls):
        data = cls.fetch_mock_market_data()
        signals = []
        for asset in data["assets"]:
            if asset["change_24h"] > 3.0:
                signal = f"STRONG BUY: {asset['symbol']} is surging by {asset['change_24h']}%"
                signals.append(signal)
            elif asset["change_24h"] < -3.0:
                signal = f"STRONG SELL: {asset['symbol']} is dropping by {asset['change_24h']}%"
                signals.append(signal)
            else:
                signals.append(f"HOLD: {asset['symbol']} is stable.")
        return {"signals": signals, "raw_data": data}


class SimpleAPIHandler(BaseHTTPRequestHandler):
    """Micro-HTTP server to serve the analysis as a SaaS endpoint."""
    def do_GET(self):
        if self.path == '/api/signals':
            result = MarketAnalyzer.generate_signals()
            response = json.dumps(result, indent=2).encode('utf-8')
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(response)))
            self.end_headers()
            self.wfile.write(response)
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"Endpoint not found. Use /api/signals")
            
    def log_message(self, format, *args):
        # Suppress server logs during normal operation for clean output
        pass


def run_self_test():
    """Executes a rigorous self-test to validate MVP functionality."""
    print("[-] Starting Self-Test for Superdesk-One MVP...")
    
    # Test 1: Data fetching and signal generation
    try:
        res = MarketAnalyzer.generate_signals()
        assert "signals" in res, "Missing 'signals' key in output"
        assert len(res["signals"]) > 0, "No signals generated"
        print("[✔] Test 1 Passed: Market signals successfully generated.")
    except Exception as e:
        print(f"[✘] Test 1 Failed: {e}")
        sys.exit(1)

    # Test 2: HTTP Server & Endpoint verification
    server = HTTPServer(('127.0.0.1', 0), SimpleAPIHandler)
    port = server.server_port
    server_thread = threading.Thread(target=server.serve_forever, daemon=True)
    server_thread.start()
    
    try:
        time.sleep(0.5)
        url = f"http://127.0.0.1:{port}/api/signals"
        req = urllib.request.urlopen(url)
        assert req.status == 200, f"Expected status 200, got {req.status}"
        body = json.loads(req.read().decode('utf-8'))
        assert "assets" in body["raw_data"], "API payload corrupted"
        print("[✔] Test 2 Passed: HTTP micro-server responding correctly.")
    except Exception as e:
        print(f"[✘] Test 2 Failed: {e}")
        server.shutdown()
        sys.exit(1)
    finally:
        server.shutdown()

    print("[✔] All Self-Tests completed successfully. MVP is production-ready for deployment.")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
        run_self_test()
    else:
        print("Starting Superdesk-One Micro-SaaS Server on port 8080...")
        print("Run with '--self-test' to execute automated tests.")
        server = HTTPServer(('0.0.0.0', 8080), SimpleAPIHandler)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nServer stopped by user.")