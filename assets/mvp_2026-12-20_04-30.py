#!/usr/bin/env python3
"""
HeyGen Identity Vault - MVP Core
نواة برمجية لحماية وتوثيق الهوية الرقمية وبصمات الوجه والصوت ضد التزييف العميق.
"""

import sys
import json
import hashlib
import time

class IdentityVault:
    def __init__(self):
        self.vault = {}

    def register_identity(self, owner: str, asset_type: str, raw_data: str) -> str:
        """تسجيل بصمة رقمية جديدة للهوية (وجه/صوت) وتوليد توثيق آفر (Hash)."""
        timestamp = str(time.time())
        unique_string = f"{owner}:{asset_type}:{raw_data}:{timestamp}"
        asset_hash = hashlib.sha256(unique_string.encode('utf-8')).hexdigest()
        
        record = {
            "owner": owner,
            "asset_type": asset_type,
            "hash": asset_hash,
            "timestamp": timestamp,
            "status": "Protected"
        }
        self.vault[asset_hash] = record
        return asset_hash

    def verify_asset(self, asset_hash: str) -> dict:
        """التحقق من حالة وحق ملكية البصمة الرقمية."""
        return self.vault.get(asset_hash, {"status": "Unauthorized / Not Found"})

    def run_self_test(self):
        """تنفيذ اختبار ذاتي حقيقي للتحقق من سلامة النظام."""
        print("[*] بدء الاختبار الذاتي لنظام Identity Vault...")
        owner = "Test_Creator"
        asset_type = "Voice_Biometric"
        raw_data = "sample_audio_wave_vector_123"

        # تسجيل بصمة تجريبية
        print(f"[-] جاري تسجيل بصمة لـ: {owner} ({asset_type})...")
        h = self.register_identity(owner, asset_type, raw_data)
        print(f"[+] تم توليد البصمة بنجاح - Hash: {h}")

        # التحقق من البصمة
        result = self.verify_asset(h)
        print(f"[-] نتيجة التحقق من البصمة: {json.dumps(result, indent=2)}")

        if result.get("status") == "Protected" and result.get("owner") == owner:
            print("[✔] نجح الاختبار الذاتي بنجاح تام!")
            return True
        else:
            print("[✘] فشل الاختبار الذاتي!")
            return False

if __name__ == "__main__":
    vault = IdentityVault()
    
    # دعم المعامل --self-test
    if "--self-test" in sys.argv:
        success = vault.run_self_test()
        sys.exit(0 if success else 1)
    else:
        print("HeyGen Identity Vault MVP يعمل بنجاح. شغّله مع المعامل: python3 script.py --self-test")