# fraud_api.py
from flask import Flask, request, jsonify
from flask_cors import CORS
import joblib
import numpy as np
from datetime import datetime

app = Flask(__name__)
CORS(app)  # للسماح بطلبات من Node.js

# تحميل النموذج عند بدء التشغيل
print("⏳ جاري تحميل النموذج...")
model = joblib.load('fraud_detection_model.pkl')
feature_names = joblib.load('feature_names.pkl')
print("✅ تم تحميل النموذج بنجاح!")
print(f"📊 Features المطلوبة: {feature_names}")

@app.route('/health', methods=['GET'])
def health_check():
    """
    للتأكد من أن الـ API شغال
    """
    return jsonify({
        'status': 'healthy',
        'model_loaded': True,
        'timestamp': datetime.now().isoformat()
    })

@app.route('/predict', methods=['POST'])
def predict_fraud():
    """
    نقطة الدخول الرئيسية للتنبؤ بالاحتيال
    
    المدخلات المطلوبة (JSON):
    {
        "injured_people": 3,
        "location_source_numeric": 2,
        "has_photo": 1,
        "response_time_seconds": 45.5,
        "hour_of_day": 14,
        "is_rush_hour": 0,
        "is_night": 0
    }
    """
    try:
        # الحصول على البيانات من الطلب
        data = request.json
        
        # التحقق من وجود جميع الـ Features المطلوبة
        missing_features = [f for f in feature_names if f not in data]
        if missing_features:
            return jsonify({
                'success': False,
                'error': f'Features مفقودة: {missing_features}'
            }), 400
        
        # ترتيب الـ Features حسب ترتيب النموذج (مهم جداً!)
        features = [data[name] for name in feature_names]
        features_array = np.array([features])
        
        # التنبؤ
        fraud_prediction = model.predict(features_array)[0]  # 0 أو 1
        fraud_probability = model.predict_proba(features_array)[0][1]  # احتمال الاحتيال (0-1)
        
        # تحديد مستوى الخطر
        if fraud_probability < 0.3:
            risk_level = 'LOW'
            action = 'DISPATCH_IMMEDIATELY'
            message = 'خطر منخفض - يمكن إرسال الإسعاف مباشرة'
        elif fraud_probability < 0.6:
            risk_level = 'MEDIUM'
            action = 'FLAG_FOR_REVIEW'
            message = 'خطر متوسط - يُفضل المراجعة السريعة'
        elif fraud_probability < 0.8:
            risk_level = 'HIGH'
            action = 'VERIFY_BEFORE_DISPATCH'
            message = 'خطر عالي - يجب الاتصال بالمُبلغ للتحقق'
        else:
            risk_level = 'CRITICAL'
            action = 'BLOCK_REPORT'
            message = 'خطر حرج - البلاغ مشبوه جداً'
        
        # تحديد العوامل المشبوهة
        risk_factors = []
        
        if data['injured_people'] == 0:
            risk_factors.append({
                'factor': 'صفر إصابات (ممكن يكون مزحة)',
                'severity': 'medium'
            })
        elif data['injured_people'] > 8:
            risk_factors.append({
                'factor': f'إصابات كثيرة جداً ({data["injured_people"]}) - مبالغة',
                'severity': 'high'
            })
        
        if data['location_source_numeric'] == 1 and data['has_photo'] == 0:
            risk_factors.append({
                'factor': 'نقر على الخريطة بدون صور - مشبوه',
                'severity': 'medium'
            })
        
        if data['response_time_seconds'] < 30:
            risk_factors.append({
                'factor': f'وقت استجابة سريع جداً ({data["response_time_seconds"]:.1f}s)',
                'severity': 'high'
            })
        
        if data['response_time_seconds'] > 180:
            risk_factors.append({
                'factor': f'وقت استجابة بطيء جداً ({data["response_time_seconds"]:.1f}s)',
                'severity': 'medium'
            })
        
        # النتيجة النهائية
        result = {
            'success': True,
            'prediction': {
                'is_fraud': int(fraud_prediction),
                'fraud_probability': float(fraud_probability),
                'risk_level': risk_level,
                'risk_factors': risk_factors,
                'recommendation': {
                    'action': action,
                    'message': message
                },
                'timestamp': datetime.now().isoformat()
            }
        }
        
        print(f"✅ تنبؤ ناجح: {risk_level} (احتمال: {fraud_probability:.2%})")
        return jsonify(result)
        
    except Exception as e:
        print(f"❌ خطأ: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/explain', methods=['POST'])
def explain_features():
    """
    شرح أهمية كل Feature في النموذج
    """
    try:
        feature_importance = model.feature_importances_
        
        importance_list = [
            {
                'feature': name,
                'importance': float(imp),
                'description': get_feature_description(name)
            }
            for name, imp in zip(feature_names, feature_importance)
        ]
        
        # ترتيب حسب الأهمية
        importance_list.sort(key=lambda x: x['importance'], reverse=True)
        
        return jsonify({
            'success': True,
            'feature_importance': importance_list
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

def get_feature_description(feature_name):
    """وصف كل Feature بالعربي"""
    descriptions = {
        'injured_people': 'عدد المصابين في الحادث',
        'location_source_numeric': 'طريقة تحديد الموقع (1=نقر، 2=GPS)',
        'has_photo': 'هل تم إرفاق صورة؟',
        'response_time_seconds': 'الوقت المستغرق لإرسال البلاغ',
        'hour_of_day': 'ساعة اليوم (0-23)',
        'is_rush_hour': 'هل في وقت الذروة؟',
        'is_night': 'هل في الليل؟'
    }
    return descriptions.get(feature_name, 'غير معروف')

if __name__ == '__main__':
    print("=" * 60)
    print("🚀 بدء تشغيل Fraud Detection API")
    print("=" * 60)
    print(f"📍 العنوان: http://localhost:5001")
    print(f"📊 Endpoints:")
    print(f"   - GET  /health     : فحص صحة الـ API")
    print(f"   - POST /predict    : التنبؤ بالاحتيال")
    print(f"   - POST /explain    : شرح أهمية الـ Features")
    print("=" * 60)
    
    app.run(host='0.0.0.0', port=5001, debug=True)