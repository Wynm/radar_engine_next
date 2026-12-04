#!/usr/bin/env python3
"""
Mikama for Stripe - Micro-SaaS Core MVP
Author: AI Assistant
Description: A lightweight engine to parse, categorize, and generate accounting books from payment transactions.
"""

import sys
import json
import http.server
import socketserver
from urllib.parse import urlparse, parse_qs

# Sample database of transactions simulating Stripe exports
TRANSACTIONS_DB = [
    {"id": "txn_1", "amount": 99.00, "currency": "USD", "type": "subscription", "customer": "acme_corp", "status": "succeeded"},
    {"id": "txn_2", "amount": 1500.00, "currency": "USD", "type": "invoice", "customer": "globex", "status": "succeeded"},
    {"id": "txn_3", "amount": 29.00, "currency": "USD", "type": "subscription", "customer": "indie_dev", "status": "refunded"},
]

def generate_ledger(transactions):
    """Processes raw transactions into a full set of accounting books."""
    total_revenue = 0.0
    total_refunds = 0.0
    ledger_entries = []

    for tx in transactions:
        amount = tx["amount"]
        if tx["status"] == "succeeded":
            if tx["type"] in ["subscription", "invoice"]:
                total_revenue += amount
                ledger_entries.append({"entry": f"Credit Revenue from {tx['customer']}", "amount": amount})
        elif tx["status"] == "refunded":
            total_refunds += amount
            ledger_entries.append({"entry": f"Debit Refund to {tx['customer']}", "amount": amount})

    net_income = total_revenue - total_refunds
    return {
        "total_revenue": round(total_revenue, 2),
        "total_refunds": round(total_refunds, 2),
        "net_income": round(net_income, 2),
        "entries_count": len(ledger_entries),
        "ledger": ledger_entries
    }

class AccountingHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        parsed_url = urlparse(self.path)
        if parsed_url.path == "/api/ledger":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            report = generate_ledger(TRANSACTIONS_DB)
            self.wfile.write(json.dumps(report, indent=2).encode("utf-8"))
        else:
            self.send_response(404)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"error": "Endpoint not found. Use /api/ledger"}).encode("utf-8"))

    def log_message(self, format, *args):
        # Suppress server logs during test for clean output
        return

def run_self_test():
    """Executes a real self-test of the accounting engine."""
    print("[*] Running Mikama MVP Self-Test...")
    report = generate_ledger(TRANSACTIONS_DB)
    
    assert report["total_revenue"] == 1599.00, f"Expected 1599.00, got {report['total_revenue']}"
    assert report["total_refunds"] == 29.00, f"Expected 29.00, got {report['total_refunds']}"
    assert report["net_income"] == 1570.00, f"Expected 1570.00, got {report['net_income']}"
    
    print("[+] Self-Test Passed Successfully!")
    print(f"[+] Generated Financial Summary: {json.dumps(report, indent=2)}")
    return True

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
        success = run_self_test()
        sys.exit(0 if success else 1)
    
    PORT = 8080
    with socketserver.TCPServer(("", PORT), AccountingHandler) as httpd:
        print(f"[*] Mikama Micro-SaaS Server running on port {PORT}...")
        print(f"[*] Access the ledger at: http://localhost:{PORT}/api/ledger")
        print(f"[*] Run self-test using: python {sys.argv[0]} --self-test")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n[*] Shutting down server.")