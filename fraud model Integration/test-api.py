import requests
import json

API_URL = "http://localhost:5001"

def test_health():
    """اختبار صحة الـ API"""
    print("\n" + "="*60)
    print("🔍 اختبار /health")
    print("="*60)
    
    response = requests.get(f"{API_URL}/health")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")

def test_legitimate_report():
    """اختبار بلاغ عادي"""
    print("\n" + "="*60)
    print("✅ اختبار بلاغ عادي (متوقع: LOW risk)")
    print("="*60)
    
    data = {
        "injured_people": 2,
        "location_source_numeric": 2,  # GPS
        "has_photo": 1,
        "response_time_seconds": 60.5,
        "hour_of_day": 10,
        "is_rush_hour": 0,
        "is_night": 0
    }
    
    response = requests.post(f"{API_URL}/predict", json=data)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")

def test_suspicious_report():
    """اختبار بلاغ مشبوه"""
    print("\n" + "="*60)
    print("⚠️ اختبار بلاغ مشبوه (متوقع: HIGH/CRITICAL risk)")
    print("="*60)
    
    data = {
        "injured_people": 0,  # صفر إصابات
        "location_source_numeric": 1,  # نقر على الخريطة
        "has_photo": 0,  # بدون صورة
        "response_time_seconds": 15.2,  # سريع جداً
        "hour_of_day": 3,  # في الليل
        "is_rush_hour": 0,
        "is_night": 1
    }
    
    response = requests.post(f"{API_URL}/predict", json=data)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")

def test_feature_importance():
    """اختبار شرح الـ Features"""
    print("\n" + "="*60)
    print("📊 اختبار /explain")
    print("="*60)
    
    response = requests.post(f"{API_URL}/explain")
    print(f"Status Code: {response.status_code}")
    result = response.json()
    
    if result['success']:
        print("\n🎯 أهمية Features (مرتبة):")
        for item in result['feature_importance'][:5]:
            print(f"  - {item['feature']}: {item['importance']:.3f}")
            print(f"    {item['description']}")

if __name__ == "__main__":
    print("🚀 بدء اختبار Fraud Detection API")
    print("تأكد من تشغيل الـ API أولاً: python fraud_api.py")
    
    try:
        test_health()
        test_legitimate_report()
        test_suspicious_report()
        test_feature_importance()
        
        print("\n" + "="*60)
        print("✅ انتهت جميع الاختبارات بنجاح!")
        print("="*60)
        
    except requests.exceptions.ConnectionError:
        print("\n❌ خطأ: لا يمكن الاتصال بالـ API")
        print("تأكد من تشغيل: python fraud_api.py")
    except Exception as e:
        print(f"\n❌ خطأ: {str(e)}")