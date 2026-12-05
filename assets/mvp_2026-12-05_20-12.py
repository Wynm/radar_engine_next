#!/usr/bin/env python3
"""
Crypto Portfolio Tracker MVP - Micro-SaaS Core
Standard Python Libraries Only (No external pip packages required)
"""

import sys
import json
import http.server
import socketserver
import urllib.parse
from datetime import datetime

# بيانات وهمية للمحفظة للتوضيح (تستبدل لاحقاً بربط حقيقي مع منصات التداول)
PORTFOLIO_DATA = {
    "user_id": "demo_user_1",
    "assets": [
        {"symbol": "BTC", "amount": 0.5, "buy_price": 30000.0, "current_price": 65000.0},
        {"symbol": "ETH", "amount": 4.0, "buy_price": 1800.0, "current_price": 3500.0},
        {"symbol": "SOL", "amount": 25.0, "buy_price": 40.0, "current_price": 140.0}
    ]
}

def calculate_portfolio(data):
    """حساب القيمة الإجمالية، التكلفة، والربح/الخسارة لكل أعملة وللمحفظة ككل."""
    total_cost = 0.0
    total_current_value = 0.0
    items = []
    
    for asset in data["assets"]:
        cost = asset["amount"] * asset["buy_price"]
        current_value = asset["amount"] * asset["current_price"]
        profit_loss = current_value - cost
        profit_loss_pct = (profit_loss / cost) * 100 if cost > 0 else 0.0
        
        total_cost += cost
        total_current_value += current_value
        
        items.append({
            "symbol": asset["symbol"],
            "amount": asset["amount"],
            "cost": round(cost, 2),
            "current_value": round(current_value, 2),
            "profit_loss": round(profit_loss, 2),
            "profit_loss_pct": round(profit_loss_pct, 2)
        })
        
    total_profit_loss = total_current_value - total_cost
    total_profit_loss_pct = (total_profit_loss / total_cost) * 100 if total_cost > 0 else 0.0
    
    return {
        "timestamp": datetime.utcnow().isoformat(),
        "total_cost": round(total_cost, 2),
        "total_current_value": round(total_current_value, 2),
        "total_profit_loss": round(total_profit_loss, 2),
        "total_profit_loss_pct": round(total_profit_loss_pct, 2),
        "assets": items
    }

class PortfolioHandler(http.server.BaseHTTPRequestHandler):
    """خادم HTTP مصغر لتقديم خدمة تتبع المحفظة عبر الـ API"""
    def do_GET(self):
        parsed_path = urllib.parse.urlparse(self.path)
        if parsed_path.path == "/api/portfolio":
            result = calculate_portfolio(PORTFOLIO_DATA)
            response = json.dumps(result, indent=2).encode('utf-8')
            
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(response)))
            self.end_headers()
            self.wfile.write(response)
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"404 Not Found. Use /api/portfolio")

def run_self_test():
    """تنفيذ اختبار ذاتي حقيقي وطباعة النتيجة بوضوح"""
    print("[*] Running Self-Test for Crypto Portfolio Tracker MVP...")
    try:
        result = calculate_portfolio(PORTFOLIO_DATA)
        
        # التحقق من صحة الحسابات للـ BTC (0.5 * 65000 = 32500, Cost = 15000, P&L = 17500)
        btc_asset = next(item for item in result["assets"] if item["symbol"] == "BTC")
        assert btc_asset["current_value"] == 32500.0, f"Expected 32500.0, got {btc_asset['current_value']}"
        assert btc_asset["profit_loss"] == 17500.0, f"Expected 17500.0, got {btc_asset['profit_loss']}"
        
        # التحقق من الإجماليات
        assert result["total_cost"] == 15000.0 + (4.0 * 1800.0) + (25.0 * 40.0)
        
        print("[+] Self-Test Passed Successfully!")
        print(json.dumps(result, indent=2))
        return True
    except Exception as e:
        print(f"[-] Self-Test Failed: {e}")
        return False

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
        success = run_self_test()
        sys.exit(0 if success else 1)
    else:
        PORT = 8080
        print(f"[*] Starting Crypto Portfolio Micro-SaaS Server on port {PORT}...")
        print(f"[*] Test endpoint: http://localhost:{PORT}/api/portfolio")
        print(f"[*] Run with '--self-test' to execute automated tests.")
        with socketserver.TCPServer(("", PORT), PortfolioHandler) as httpd:
            try:
                httpd.serve_forever()
            except KeyboardInterrupt:
                print("\n[*] Server stopped by user.")