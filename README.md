# 🧠 Fraud Detection Model Documentation
## توثيق نموذج كشف البلاغات الكاذبة

---

## 📋 **Table of Contents**

1. [Overview](#overview)
2. [Data & Features](#data--features)
3. [Model Used](#model-used)
4. [Performance & Accuracy](#performance--accuracy)
5. [How It Works](#how-it-works)
6. [Use Cases](#use-cases)
7. [System Integration](#system-integration)
8. [FAQ](#faq)

---

## 🎯 **Overview**

### **Problem:**
The incident reporting system is prone to:
- 🎭 False/joke reports
- 🚨 Exaggerated reports
- 🤖 Automated spam reports
- 🎯 Reports intended to distract emergency services

### **Solution:**
An AI model analyzes the reporter’s behavior and report content to determine:
- Is the report real?
- What is the risk level?
- What is the appropriate action?

### **Benefits:**
- ⏱️ Saves reviewer time
- 🚑 Protects emergency resources
- 🎯 Prioritizes genuine cases
- 📊 Provides statistics on report patterns

---

## 📊 **Data & Features**

### **Data Source:**
- Synthetic data generated based on:
  - Realistic behavioral patterns
  - Statistical distributions for Cairo incidents
  - Expertise in fraud patterns

### **Data Size:**
- Total samples: **5,000 reports**
- Real reports: **3,250 (65%)**
- Fraudulent reports: **1,750 (35%)**

### **Features Used (7 features):**

| # | Feature | Type | Description | Values | Feature Importance |
|---|---------|------|------------|-------|------------------|
| 1 | `injured_people` | Numeric | Number of injured people | 0-50 | ⭐⭐⭐⭐⭐ High |
| 2 | `location_source_numeric` | Categorical | How location was determined | 1=Click, 2=GPS | ⭐⭐⭐⭐ Medium-High |
| 3 | `has_photo` | Binary | Photo present | 0=No, 1=Yes | ⭐⭐⭐⭐⭐ Very High |
| 4 | `response_time_seconds` | Numeric | Response time | 1-300+ seconds | ⭐⭐⭐⭐ High |
| 5 | `hour_of_day` | Numeric | Hour of report | 0-23 | ⭐⭐⭐ Medium |
| 6 | `is_rush_hour` | Binary | Rush hour | 0=No, 1=Yes | ⭐⭐ Low |
| 7 | `is_night` | Binary | Night time | 0=No, 1=Yes | ⭐⭐ Low |

### **Detected Fraud Patterns:**

#### **1. "Quick Joke" Pattern**
```python
injured_people = 0
has_photo = 0
response_time_seconds < 30
→ High probability of fraud
```

#### **2. "Exaggeration" Pattern**
```python
injured_people > 8
location_source = 1 (map_click)
has_photo = 0
→ Medium-High probability of fraud
```

#### **3. "Suspicious Night" Pattern**
```python
is_night = 1
injured_people = 0
response_time < 20
→ High probability of fraud
```

---

## 🤖 **Model Used**

### **Algorithm: Random Forest Classifier**

#### **Why Random Forest?**

| Criteria | Random Forest | Alternatives |
|---------|---------------|--------------|
| **Data Size** | ✅ Suitable for 5000 samples | Logistic Regression (too simple), Neural Networks (needs more) |
| **Data Type** | ✅ Tabular | Neural Networks (images/text) |
| **Interpretability** | ✅ Feature Importance available | Neural Networks (black-box) |
| **Training Speed** | ✅ Minutes | XGBoost (slower) |
| **Overfitting Resistance** | ✅ Ensemble reduces overfitting | Decision Tree (prone to overfitting) |
| **Mixed Feature Types** | ✅ Handles numeric + categorical | Logistic Regression (needs encoding) |

#### **Hyperparameters:**
```python
RandomForestClassifier(
    n_estimators=100,        # 100 decision trees
    max_depth=10,            # Max depth 10 to prevent overfitting
    class_weight='balanced', # Balance classes (65% vs 35%)
    random_state=51,         # For reproducibility
    oob_score=True            # Out-of-Bag Score for evaluation
)
```

**Parameter Explanation:**

- **`n_estimators=100`**: Number of trees
  - Each tree learns different patterns
  - Majority vote improves accuracy
  - 100 trees balance speed and performance

- **`max_depth=10`**: Tree depth
  - Prevents overfitting
  - 10 levels sufficient for complex patterns
  - Deeper = slower + overfitting

- **`class_weight='balanced'`**: Balance classes
  - Gives more weight to minority class (fraud 35%)
  - Prevents ignoring minority
  - Weight formula: `n_samples / (n_classes * n_samples_per_class)`

- **`random_state=51`**: Reproducibility
  - Same results each run
  - Important for debugging/comparison

- **`oob_score=True`**: Out-of-Bag score
  - Auto evaluation on unseen samples
  - Alternative to cross-validation
  - Achieved OOB Score: **0.9301 (93%)**

---

## 📈 **Performance & Accuracy**

### **Evaluation Results (Test Set - 25% = 1250 samples):**
```
              precision    recall  f1-score   support

           0       0.97      0.95      0.96       827  (Real reports)
           1       0.90      0.94      0.92       423  (Fraud reports)

    accuracy                           0.95      1250
   macro avg       0.94      0.95      0.94      1250
weighted avg       0.95      0.95      0.95      1250
```

### **Confusion Matrix:**
```
                 Predicted
                Legit  Fraud
Actual  Legit    783     44    ← 783 correct, 44 false positives
        Fraud     24    399    ← 399 correct, 24 false negatives
```

### **Metrics Explanation:**

| Metric | Value | Description |
|--------|-------|-------------|
| **Accuracy** | 95% | Overall correct classification |
| **Precision (Fraud)** | 90% | When flagged fraud, correct 90% |
| **Recall (Fraud)** | 94% | Detects 94% of fraudulent reports |
| **F1-Score** | 0.92 | Balanced avg of Precision & Recall |
| **OOB Score** | 0.93 | Out-of-Bag accuracy |

### **Practical Impact (per 100 reports, 10 frauds):**

| Scenario | Count | Percentage |
|----------|-------|-----------|
| Fraud detected | 9-10 / 10 | 94% ✅ |
| Fraud missed | 0-1 / 10 | 6% ⚠️ |
| Real reports passed | 86 / 90 | 95% ✅ |
| Real reports flagged | 4 / 90 | 5% ⚠️ |

**Summary:**
- ✅ 9 out of 10 frauds detected
- ⚠️ 4 real reports flagged (acceptable)
- 🎯 Overall: 95 out of 100 reports handled correctly

---

## ⚙️ **How It Works**

### **1. Training Phase:**
```
Raw data (5000 reports)
    ↓
Split 75% train / 25% test
    ↓
Train Random Forest (100 trees)
    ↓
Evaluate on test set
    ↓
Save model (.pkl)
```

### **2. Prediction Phase:**
```
New report from user
    ↓
Extract 7 features
    ↓
Send to model
    ↓
Model computes P(fraud) 0-1
    ↓
Classify risk level:
  • < 0.3 → LOW
  • 0.3-0.6 → MEDIUM
  • 0.6-0.8 → HIGH
  • > 0.8 → CRITICAL
    ↓
Action recommendation
```

### **3. Prediction Example:**

#### **Example 1: Real Report**
```json
{
  "injured_people": 3,
  "location_source_numeric": 2,  // GPS
  "has_photo": 1,
  "response_time_seconds": 60,
  "hour_of_day": 14,
  "is_rush_hour": 0,
  "is_night": 0
}
```

**Model Process:**
- 85 trees vote "Real", 15 vote "Fraud"
- P(fraud) = 15/100 = 0.15

**Output:**
```json
{
  "is_fraud": 0,
  "fraud_probability": 0.15,
  "risk_level": "LOW",
  "recommendation": {
    "action": "DISPATCH_IMMEDIATELY",
    "message": "Low risk - dispatch ambulance immediately"
  }
}
```

#### **Example 2: Suspicious Report**
```json
{
  "injured_people": 0,
  "location_source_numeric": 1,  // Map click
  "has_photo": 0,
  "response_time_seconds": 18,
  "hour_of_day": 3,
  "is_rush_hour": 0,
  "is_night": 1
}
```

**Model Process:**
- 88 trees vote "Fraud", 12 vote "Real"
- P(fraud) = 0.88

**Output:**
```json
{
  "is_fraud": 1,
  "fraud_probability": 0.88,
  "risk_level": "CRITICAL",
  "risk_factors": [
    {"factor": "No injuries", "severity": "medium"},
    {"factor": "Very fast response (18s)", "severity": "high"},
    {"factor": "Map click without photo", "severity": "medium"}
  ],
  "recommendation": {
    "action": "BLOCK_REPORT",
    "message": "Critical risk - report highly suspicious"
  }
}
```

---

## 🎬 **Use Cases**

### **Scenario 1: Normal Report ✅**
- Real user, uses GPS, uploads photo, detailed description
- Risk Level: LOW (15%)
- Action: DISPATCH_IMMEDIATELY
- Model confidence high (85% real)
- Time < 200ms

### **Scenario 2: Suspicious Report ⚠️**
- New user, claims 15 injuries, no photo, fast response
- Risk Level: HIGH (72%)
- Action: VERIFY_BEFORE_DISPATCH
- Reviewer calls user (30s)
- Time: 1-2 minutes

### **Scenario 3: Fake Report 🚫**
- Teen testing system, 0 injuries, no photo, 8s response, midnight
- Risk Level: CRITICAL (91%)
- Action: BLOCK_REPORT
- Resource saving: 1 ambulance + 15-30 mins

### **Scenario 4: Fail-Safe 🔄**
- Real report, Fraud API down
- FAIL OPEN: allow report
- Log error for review

---

## 🔗 **System Integration**

### **Architecture:**
```
Frontend (JS) → Node.js Backend → Python API → ML Model (.pkl)
```

### **Data Flow:**
1. User fills form
2. JS collects data
3. Send to Node.js backend
4. Format data for AI
5. Send to Python API
6. Model predicts
7. Node.js decides action
8. Return result to user

### **Response Time:**

| Stage | Time |
|-------|------|
| JS → Node.js | ~10ms |
| Node.js → Python | ~20ms |
| Prediction | ~50-150ms |
| Python → Node.js | ~20ms |
| Node.js → Frontend | ~10ms |
| **Total** | **~110-210ms** |

---

## 📊 **Feature Importance**
```python
feature_importance = [
    ('has_photo', 0.32),              
    ('injured_people', 0.24),
    ('response_time_seconds', 0.18),
    ('location_source_numeric', 0.14),
    ('hour_of_day', 0.06),
    ('is_rush_hour', 0.03),
    ('is_night', 0.03)
]
```

**Interpretation:**  
- `has_photo` most important (32%), strong indicator  
- `injured_people` critical (24%), 0 = joke, >8 = exaggeration  
- `response_time_seconds` (18%), <20s = suspicious  
- `location_source_numeric` (14%), GPS more credible  
- Time features secondary (12%)

---

## ❓ **FAQ**

**Q1:** Why Random Forest, not Neural Network?  
**A:** RF better for tabular data, small features, interpretable, fast. Neural Networks need 50k+ samples.

**Q2:** What if fraudsters learn to bypass model?  
**A:** Continuous monitoring, monthly retraining, new features, ensemble models.

**Q3:** How to handle false positives?  
**A:** Tiered risk: LOW → direct pass, MEDIUM → quick review, HIGH → verify, CRITICAL → block.

**Q4:** Difference from ID verification?  
**A:** ID verification checks identity at registration; fraud detection checks report behavior.

**Q5:** Can model improve over time?  
**A:** Yes, active learning with monthly retraining; accuracy can go 95% → 97%+

**Q6:** What if report real but user errors?  
**A:** Threshold allows minor mistakes, MEDIUM/HIGH reviewed, only CRITICAL blocked.

**Q7:** Is model biased?  
**A:** No, neutral features, class_weight='balanced' prevents bias.

**Q8:** Cost to run model?  
**A:** Low: ~5% CPU, 150MB RAM, 3MB storage, 50-150ms per prediction, $5-10/month VPS.
