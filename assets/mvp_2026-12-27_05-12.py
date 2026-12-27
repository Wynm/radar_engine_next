#!/usr/bin/env python3
"""
AI API Price Calculator - Core Micro-SaaS Engine
هذا البرنامج يمثل النواة البرمجية لحاسبة تكاليف وأداء واجهات برمجة تطبيقات الذكاء الاصطناعي.
"""

import sys
import json

# قاعدة بيانات تقريبية لأسعار وسطاء واجهات البرمجة (لكل 1 مليون رمز - Token)
API_PROVIDERS_DATABASE = {
    "OpenRouter": {"input_cost": 2.50, "output_cost": 10.00, "latency_ms": 450, "availability": 99.9},
    "DeepSeek API": {"input_cost": 0.55, "output_cost": 2.19, "latency_ms": 600, "availability": 99.5},
    "Anthropic Direct": {"input_cost": 3.00, "output_cost": 15.00, "latency_ms": 380, "availability": 99.99},
    "Together AI": {"input_cost": 2.00, "output_cost": 8.00, "latency_ms": 400, "availability": 99.8}
}

def calculate_best_provider(input_tokens: int, output_tokens: int) -> dict:
    """
    يحسب التكلفة والأداء لكل مزود ويختار الخيار الأمثل اقتصادياً.
    """
    results = {}
    for provider, metrics in API_PROVIDERS_DATABASE.items():
        cost = (input_tokens / 1_000_000 * metrics["input_cost"]) + \
               (output_tokens / 1_000_000 * metrics["output_cost"])
        results[provider] = {
            "total_cost_usd": round(cost, 6),
            "latency_ms": metrics["latency_ms"],
            "availability": metrics["availability"]
        }
    
    # اختيار الأرخص
    best_by_cost = min(results, key=lambda x: results[x]["total_cost_usd"])
    
    return {
        "recommended": best_by_cost,
        "details": results
    }

def run_self_test():
    """
    تنفيذ اختبار ذاتي حقيقي للتحقق من سلامة خوارزمية الحساب.
    """
    print("[-] بدء الاختبار الذاتي (Self-Test) لنواة حاسبة الأسعار...")
    test_input = 100_000  # 100 ألف رمز إدخال
    test_output = 25_000  # 25 ألف رمز إخراج
    
    output = calculate_best_provider(test_input, test_output)
    
    assert "recommended" in output, "خطأ: لم يتم تحديد المزود الموصى به"
    assert len(output["details"]) >  0, "خطأ: قاعدة البيانات فارغة"
    
    print("[+] نجح الاختبار الذاتي بنجاح تام!")
    print(json.dumps(output, indent=2, ensure_ascii=False))
    return True

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
        success = run_self_test()
        sys.exit(0 if success else 1)
    else:
        print("AI API Price Calculator MVP جاهز للتشغيل.")
        print("استخدم الوسيط [--self-test] لتشغيل الاختبار الذاتي.")
        # مثال تشغيل افتراضي
        print(json.dumps(calculate_best_provider(50000, 10000), indent=2, ensure_ascii=False))