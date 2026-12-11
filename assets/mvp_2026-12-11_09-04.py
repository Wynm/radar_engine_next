#!/usr/bin/env python3
import sys
import math
import http.server
import json
import urllib.parse

# Core Quant Trading Math Library (Built-in Standard Modules Only)
class QuantMathCore:
    @staticmethod
    def calculate_returns(prices):
        """Calculate percentage returns from a list of prices."""
        if len(prices) < 2:
            return []
        return [(prices[i] - prices[i-1]) / prices[i-1] for i in range(1, len(prices))]

    @staticmethod
    def moving_average(data, window):
        """Calculate Simple Moving Average (SMA)."""
        if window <= 0 or len(data) < window:
            return []
        return [sum(data[i:i+window])/window for i in range(len(data)-window+1)]

    @staticmethod
    def volatility(returns):
        """Calculate historical volatility (standard deviation of returns)."""
        if not returns:
            return 0.0
        mean = sum(returns) / len(returns)
        variance = sum((r - mean) ** 2 for r in returns) / len(returns)
        return math.sqrt(variance)

    @staticmethod
    def sharpe_ratio(returns, risk_free_rate=0.0):
        """Calculate annualized Sharpe Ratio assuming daily returns."""
        vol = QuantMathCore.volatility(returns)
        if vol == 0:
            return 0.0
        mean_return = sum(returns) / len(returns)
        # Annualized factor for daily data (252 trading days)
        return ((mean_return - risk_free_rate) / vol) * math.sqrt(252)

# Lightweight HTTP Server for Micro-SaaS Quant API
class QuantAPIHandler(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path == '/analyze':
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length)
            try:
                data = json.loads(post_data.decode('utf-8'))
                prices = data.get('prices', [])
                
                if not prices or not isinstance(prices, list):
                    self.send_response(400)
                    self.send_header('Content-Type', 'application/json')
                    self.end_headers()
                    self.wfile.write(json.dumps({"error": "Invalid or missing 'prices' list"}).encode('utf-8'))
                    return

                returns = QuantMathCore.calculate_returns(prices)
                sma = QuantMathCore.moving_average(prices, window=3)
                vol = QuantMathCore.volatility(returns)
                sharpe = QuantMathCore.sharpe_ratio(returns)

                response = {
                    "status": "success",
                    "metrics": {
                        "returns": returns,
                        "moving_average_3": sma,
                        "volatility": vol,
                        "sharpe_ratio": sharpe
                    }
                }
                
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps(response).encode('utf-8'))
            except Exception as e:
                self.send_response(500)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"error": str(e)}).encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()

    def do_GET(self):
        if self.path == '/health':
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({"status": "healthy", "service": "Quant-Trading-Math Micro-SaaS"}).encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()

def run_self_test():
    """Run comprehensive unit tests without external frameworks."""
    print("Running QuantMathCore Self-Test...")
    sample_prices = [100.0, 102.5, 101.0, 105.0, 107.2, 106.0]
    
    # Test Returns
    returns = QuantMathCore.calculate_returns(sample_prices)
    assert len(returns) == 5, f"Expected 5 returns, got {len(returns)}"
    
    # Test Moving Average
    sma = QuantMathCore.moving_average(sample_prices, 3)
    assert len(sma) == 4, f"Expected 4 SMA values, got {len(sma)}"
    
    # Test Volatility & Sharpe
    vol = QuantMathCore.volatility(returns)
    sharpe = QuantMathCore.sharpe_ratio(returns)
    assert isinstance(vol, float) and vol >= 0, "Invalid volatility calculation"
    assert isinstance(sharpe, float), "Invalid Sharpe ratio calculation"
    
    print("[SUCCESS] All QuantMathCore unit tests passed successfully!")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
        run_self_test()
        sys.exit(0)
    
    port = 8080
    server_address = ('', port)
    httpd = http.server.HTTPServer(server_address, QuantAPIHandler)
    print(f"Quant Trading Math Micro-SaaS running on port {port}...")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server.")
        httpd.server_close()