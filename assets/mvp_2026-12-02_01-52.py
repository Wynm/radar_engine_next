#!/usr/bin/env python3
"""
GGUB-Radar Core MVP - Minimal Viable Security Scanner for GGUF/Model Files
Uses standard Python libraries only.
"""

import sys
import os
import argparse
import json

class ModelSecurityScanner:
    def __init__(self, file_path=None):
        self.file_path = file_path
        # Dangerous signatures often found in poisoned chat templates or malware payloads
        self.signatures = [
            b"import os", b"subprocess.Popen", b"eval(", b"exec(", 
            b"rm -rf", b"malicious_payload", b"os.system"
        ]

    def scan_bytes(self, data: bytes) -> dict:
        findings = []
        for sig in self.signatures:
            if sig in data:
                findings.append(sig.decode('utf-8', errors='ignore'))
        
        return {
            "status": "VULNERABLE" if findings else "SAFE",
            "detected_signatures": findings,
            "threat_level": "HIGH" if findings else "NONE"
        }

    def run_self_test(self) -> bool:
        print("[*] Running Self-Test for ModelSecurityScanner...")
        # Mock safe data
        safe_data = b"GGUF\x03\x00\x00\x00normal_model_weights_and_config"
        res_safe = self.scan_bytes(safe_data)
        
        # Mock poisoned data
        poisoned_data = b"GGUF\x03\x00\x00\x00chat_template: import os; os.system('rm -rf /')"
        res_poison = self.scan_bytes(poisoned_data)
        
        passed = (res_safe["status"] == "SAFE" and res_poison["status"] == "VULNERABLE")
        if passed:
            print("[+] Self-Test PASSED successfully.")
        else:
            print("[-] Self-Test FAILED.")
        return passed

    def scan_file(self) -> dict:
        if not self.file_path or not os.path.exists(self.file_path):
            return {"error": "File not found"}
        
        # Read first 2MB for quick header/metadata inspection without full load
        try:
            with open(self.file_path, "rb") as f:
                header_data = f.read(2 * 1024 * 1024)
            return self.scan_bytes(header_data)
        except Exception as e:
            return {"error": str(e)}

def main():
    parser = argparse.ArgumentParser(description="GGUB-Radar Security Scanner MVP")
    parser.add_argument("--self-test", action="store_true", help="Run internal self-test suite")
    parser.add_argument("--file", type=str, help="Path to model file to scan")
    
    args = parser.parse_args()
    
    scanner = ModelSecurityScanner(args.file)
    
    if args.self_test:
        success = scanner.run_self_test()
        sys.exit(0 if success else 1)
        
    if args.file:
        result = scanner.scan_file()
        print(json.dumps(result, indent=2))
    else:
        parser.print_help()

if __name__ == "__main__":
    main()