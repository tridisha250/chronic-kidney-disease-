# 🧬 NephroGuard — CKD Prediction AI

A premium web-based diagnostic tool that uses a **stacking ensemble of deep learning models** (RNN, LSTM, GRU) with an **SVM meta-learner** to detect Chronic Kidney Disease from clinical biomarkers.

---

## 🚀 Features

- **Ensemble AI**: RNN + LSTM + GRU predictions stacked through an SVM meta-learner
- **51 clinical biomarkers** including GFR, Serum Creatinine, HbA1c, Blood Pressure, Electrolytes, and more
- **6 pre-loaded patient scenarios** (Healthy → Severe CKD, Diabetic, Hypertensive)
- **Real-time results** with risk gauge, per-model probability bars, and raw API debug view
- **Premium dark UI** with glassmorphism design

---

## 📁 Project Structure

```
ckd/
├── backend/
│   └── app.py              # FastAPI prediction server
├── ckd_models/             # Trained model files
│   ├── rnn_model.keras
│   ├── lstm_model.keras
│   ├── gru_model.keras
│   ├── svm_meta.pkl
│   ├── scaler.pkl
│   ├── encoders.pkl
│   ├── selected_idx.pkl
│   ├── feature_names.pkl
│   ├── categorical_cols.pkl
│   └── threshold.pkl
├── frontend/
│   ├── index.html          # Main UI
│   ├── script.js           # Frontend logic + sample data
│   └── styles.css          # Glassmorphic dark theme
├── test.py                 # Model training pipeline
├── Chronic_Kidney_Dsease_data (1).csv
└── requirements.txt
```

---

## ⚙️ Setup & Running

### 1. Create a Python 3.11 virtual environment
```bash
python3.11 -m venv .venv311
.venv311\Scripts\activate   # Windows
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Start the backend
```bash
python backend/app.py
```
Backend runs at: `http://localhost:8000`

### 4. Open the frontend
Open `frontend/index.html` directly in your browser — no server needed.

---

## 🧪 Model Performance

| Metric | Score |
|--------|-------|
| ROC-AUC | 0.8283 |
| Accuracy | 89.46% |
| Threshold | 0.81 |

---

## 📊 Sample Predictions

| Scenario | Meta-SVM Probability | Prediction |
|---|---|---|
| ✅ Healthy Patient | ~15% | No CKD |
| ⚠️ Early CKD | ~60% | No CKD |
| 🟠 Moderate CKD | ~88% | CKD Detected |
| 🔴 Severe CKD | ~97% | CKD Detected |

---

## ⚠️ Disclaimer

> This tool is for **educational and research purposes only**. It is not a substitute for professional medical advice, diagnosis, or treatment.
