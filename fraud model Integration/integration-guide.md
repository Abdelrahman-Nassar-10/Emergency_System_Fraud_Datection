# دليل التكامل - Fraud Detection API

## 📡 معلومات الـ API

- **العنوان**: `http://localhost:5001`
- **النوع**: REST API
- **التنسيق**: JSON

---

## 🔍 Endpoints المتاحة

### 1. فحص صحة الـ API

**الطلب:**
```http
GET /health
```

**الاستجابة:**
```json
{
  "status": "healthy",
  "model_loaded": true,
  "timestamp": "2024-01-15T10:30:00"
}
```

---

### 2. التنبؤ بالاحتيال (الأساسي)

**الطلب:**
```http
POST /predict
Content-Type: application/json

{
  "injured_people": 3,
  "location_source_numeric": 2,
  "has_photo": 1,
  "response_time_seconds": 45.5,
  "hour_of_day": 14,
  "is_rush_hour": 0,
  "is_night": 0
}
```

**الاستجابة الناجحة:**
```json
{
  "success": true,
  "prediction": {
    "is_fraud": 0,
    "fraud_probability": 0.23,
    "risk_level": "LOW",
    "risk_factors": [],
    "recommendation": {
      "action": "DISPATCH_IMMEDIATELY",
      "message": "خطر منخفض - يمكن إرسال الإسعاف مباشرة"
    },
    "timestamp": "2024-01-15T10:30:00"
  }
}
```

**الاستجابة في حالة الخطر العالي:**
```json
{
  "success": true,
  "prediction": {
    "is_fraud": 1,
    "fraud_probability": 0.87,
    "risk_level": "CRITICAL",
    "risk_factors": [
      {
        "factor": "وقت استجابة سريع جداً (15.2s)",
        "severity": "high"
      },
      {
        "factor": "صفر إصابات (ممكن يكون مزحة)",
        "severity": "medium"
      }
    ],
    "recommendation": {
      "action": "BLOCK_REPORT",
      "message": "خطر حرج - البلاغ مشبوه جداً"
    }
  }
}
```

---

## 🔗 التكامل مع Node.js

### مثال بسيط (Express.js):
```javascript
const axios = require('axios');

// عند استقبال بلاغ جديد
app.post('/api/submit-report', async (req, res) => {
  try {
    const reportData = req.body;
    
    // تحضير البيانات للـ Fraud API
    const fraudCheckData = {
      injured_people: parseInt(reportData.injured_people) || 0,
      location_source_numeric: reportData.locationSource === 'gps' ? 2 : 1,
      has_photo: reportData.photo ? 1 : 0,
      response_time_seconds: reportData.responseTime,
      hour_of_day: new Date().getHours(),
      is_rush_hour: [7, 8, 9, 15, 16, 17].includes(new Date().getHours()) ? 1 : 0,
      is_night: [0, 1, 2, 3, 4, 5, 22, 23].includes(new Date().getHours()) ? 1 : 0
    };
    
    // استدعاء Fraud Detection API
    const fraudCheck = await axios.post(
      'http://localhost:5001/predict',
      fraudCheckData,
      { timeout: 5000 }
    );
    
    const result = fraudCheck.data;
    
    // التعامل مع النتيجة
    if (result.success && result.prediction.risk_level === 'CRITICAL') {
      return res.status(403).json({
        success: false,
        message: 'تم رفض البلاغ - يبدو مشبوهاً',
        reason: result.prediction.recommendation.message
      });
    }
    
    if (result.success && result.prediction.risk_level === 'HIGH') {
      // حفظ البلاغ مع علامة "يحتاج تحقق"
      reportData.requiresVerification = true;
      reportData.fraudProbability = result.prediction.fraud_probability;
    }
    
    // حفظ البلاغ في قاعدة البيانات
    const savedReport = await Report.create({
      ...reportData,
      fraudScore: result.prediction.fraud_probability,
      riskLevel: result.prediction.risk_level
    });
    
    res.json({
      success: true,
      reportId: savedReport.id,
      message: result.prediction.recommendation.message
    });
    
  } catch (error) {
    console.error('خطأ في فحص الاحتيال:', error);
    
    // في حالة فشل الـ API، لا نمنع البلاغ (fail-open)
    // نحفظ البلاغ بدون فحص
    const savedReport = await Report.create({
      ...req.body,
      fraudScore: null,
      riskLevel: 'UNKNOWN'
    });
    
    res.json({
      success: true,
      reportId: savedReport.id,
      warning: 'تم حفظ البلاغ بدون فحص الاحتيال'
    });
  }
});
```

---

## ⚠️ معالجة الأخطاء

### الأخطاء المحتملة:

1. **API غير متاح:**
```javascript
try {
  const result = await axios.post('http://localhost:5001/predict', data);
} catch (error) {
  if (error.code === 'ECONNREFUSED') {
    console.error('Fraud API غير شغال!');
    // استمر بدون فحص (fail-open)
  }
}
```

2. **Features مفقودة:**
```json
{
  "success": false,
  "error": "Features مفقودة: ['injured_people', 'has_photo']"
}
```

3. **خطأ داخلي:**
```json
{
  "success": false,
  "error": "Internal server error"
}
```

---

## 📊 مستويات الخطر وإجراءاتها

| Risk Level | Fraud Probability | الإجراء المطلوب | الرسالة |
|-----------|-------------------|-----------------|---------|
| **LOW** | < 0.3 | DISPATCH_IMMEDIATELY | إرسال الإسعاف مباشرة |
| **MEDIUM** | 0.3 - 0.6 | FLAG_FOR_REVIEW | مراجعة سريعة |
| **HIGH** | 0.6 - 0.8 | VERIFY_BEFORE_DISPATCH | اتصال للتحقق |
| **CRITICAL** | > 0.8 | BLOCK_REPORT | رفض البلاغ |

---

## 🧪 اختبار الـ API

### باستخدام cURL:
```bash
# فحص الصحة
curl http://localhost:5001/health

# تنبؤ ببلاغ عادي
curl -X POST http://localhost:5001/predict \
  -H "Content-Type: application/json" \
  -d '{
    "injured_people": 2,
    "location_source_numeric": 2,
    "has_photo": 1,
    "response_time_seconds": 60,
    "hour_of_day": 10,
    "is_rush_hour": 0,
    "is_night": 0
  }'

# تنبؤ ببلاغ مشبوه
curl -X POST http://localhost:5001/predict \
  -H "Content-Type: application/json" \
  -d '{
    "injured_people": 0,
    "location_source_numeric": 1,
    "has_photo": 0,
    "response_time_seconds": 15,
    "hour_of_day": 3,
    "is_rush_hour": 0,
    "is_night": 1
  }'
```

---

## 📁 الملفات المطلوبة

يجب تسليم هذه الملفات للـ Backend Developer:

1. ✅ `fraud_detection_model.pkl` - النموذج المدرب
2. ✅ `feature_names.pkl` - أسماء الـ Features
3. ✅ `fraud_api.py` - كود الـ API
4. ✅ `requirements.txt` - المكتبات المطلوبة
5. ✅ `INTEGRATION_GUIDE.md` - هذا الدليل

---

## 🚀 التشغيل في Production

### باستخدام Gunicorn:
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5001 fraud_api:app
```

### باستخدام Docker:
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY fraud_api.py .
COPY fraud_detection_model.pkl .
COPY feature_names.pkl .

EXPOSE 5001

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5001", "fraud_api:app"]
```
```bash
docker build -t fraud-detection-api .
docker run -p 5001:5001 fraud-detection-api
```

---

## 📞 الدعم

في حالة وجود مشاكل، تواصل مع فريق الـ ML.
```

---

## 📦 **الخطوة 6: تجميع كل الملفات للتسليم**

### **أنشئ مجلد جديد اسمه `fraud_detection_api`:**
```
fraud_detection_api/
├── fraud_detection_model.pkl      # النموذج
├── feature_names.pkl               # أسماء الـ Features
├── fraud_api.py                    # كود الـ API
├── requirements.txt                # المكتبات
├── INTEGRATION_GUIDE.md            # دليل التكامل
├── test_api.py                     # اختبار الـ API
└── README.md                       # شرح عام