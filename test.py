# ============================================================
# CKD PREDICTION PIPELINE v2 - ONE CLICK RUN (FIXED)
# Just run this single cell and wait!
# ============================================================

import pandas as pd
import numpy as np
import warnings
import os
import zipfile
import joblib
import shutil
warnings.filterwarnings("ignore")

# from google.colab import files
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.model_selection import train_test_split, GridSearchCV, StratifiedKFold
from sklearn.feature_selection import SelectKBest, mutual_info_classif, chi2, RFE
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score, classification_report, roc_auc_score, confusion_matrix, f1_score
from imblearn.over_sampling import SMOTE
import matplotlib.pyplot as plt
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import SimpleRNN, LSTM, GRU, Dense, Dropout
from tensorflow.keras.callbacks import EarlyStopping
from tensorflow.keras.regularizers import l2

print("="*60)
print("CKD PREDICTION PIPELINE v2")
print("="*60)

# Upload dataset
print("\n📁 Please upload your kidney disease dataset:")
uploaded = files.upload()
filename = list(uploaded.keys())[0]
df = pd.read_csv(filename)

# Drop non-features
drop_cols = ["PatientID", "DoctorInCharge"]
df = df.drop(columns=[col for col in drop_cols if col in df.columns])

print(f"\n📊 Dataset shape: {df.shape}")
print("\nClass distribution:")
print(df["Diagnosis"].value_counts())
print(df["Diagnosis"].value_counts(normalize=True).round(3))

# Split X/y
X = df.drop("Diagnosis", axis=1)
y = df["Diagnosis"]

# Encode categoricals
encoders = {}
categorical_cols = list(X.select_dtypes(include=["object"]).columns)
for col in categorical_cols:
    le = LabelEncoder()
    X[col] = le.fit_transform(X[col].astype(str))
    encoders[col] = le

# Fill nulls and scale
for col in X.columns:
    if X[col].isnull().any():
        X[col].fillna(X[col].median(), inplace=True)

feature_names = list(X.columns)
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# Feature selection
X_non_neg = X_scaled - X_scaled.min(axis=0)
K = min(20, X_scaled.shape[1])

mi = SelectKBest(mutual_info_classif, k=K)
mi.fit(X_scaled, y)
mi_features = set(np.array(feature_names)[mi.get_support()])

chi = SelectKBest(chi2, k=K)
chi.fit(X_non_neg, y)
chi_features = set(np.array(feature_names)[chi.get_support()])

rf_rfe = RandomForestClassifier(n_estimators=50, random_state=42, class_weight="balanced")
rfe = RFE(rf_rfe, n_features_to_select=K)
rfe.fit(X_scaled, y)
rfe_features = set(np.array(feature_names)[rfe.get_support()])

rf_imp = RandomForestClassifier(n_estimators=100, random_state=42, class_weight="balanced")
rf_imp.fit(X_scaled, y)
importances = rf_imp.feature_importances_
top_k_idx = np.argsort(importances)[::-1][:K]
tree_features = set(np.array(feature_names)[top_k_idx])

selected_features = list(mi_features | chi_features | rfe_features | tree_features)
selected_idx = [feature_names.index(f) for f in selected_features]
print(f"\n✅ Selected {len(selected_features)} features")

X_selected = X_scaled[:, selected_idx]

# Train/test split
X_train, X_test, y_train, y_test = train_test_split(
    X_selected, y, test_size=0.2, stratify=y, random_state=42
)

# SMOTE
smote = SMOTE(sampling_strategy=0.4, random_state=42)
X_train_bal, y_train_bal = smote.fit_resample(X_train, y_train)

# Class weights
n0, n1 = np.sum(y_train_bal == 0), np.sum(y_train_bal == 1)
total = n0 + n1
class_weight = {0: total / (2 * n0), 1: total / (2 * n1)}

# Reshape for DL
X_train_dl = X_train_bal.reshape(X_train_bal.shape[0], 1, X_train_bal.shape[1])
X_test_dl = X_test.reshape(X_test.shape[0], 1, X_test.shape[1])
n_features = X_train_dl.shape[2]

# Early stopping
es = EarlyStopping(monitor="val_loss", patience=7, restore_best_weights=True)

# Build models
def build_rnn(n_features):
    m = Sequential([
        SimpleRNN(32, input_shape=(1, n_features), return_sequences=False, kernel_regularizer=l2(0.01)),
        Dropout(0.5), Dense(16, activation="relu", kernel_regularizer=l2(0.01)),
        Dropout(0.3), Dense(1, activation="sigmoid")
    ])
    m.compile(optimizer="adam", loss="binary_crossentropy", metrics=["accuracy"])
    return m

def build_lstm(n_features):
    m = Sequential([
        LSTM(32, input_shape=(1, n_features), return_sequences=False, kernel_regularizer=l2(0.01)),
        Dropout(0.5), Dense(16, activation="relu", kernel_regularizer=l2(0.01)),
        Dropout(0.3), Dense(1, activation="sigmoid")
    ])
    m.compile(optimizer="adam", loss="binary_crossentropy", metrics=["accuracy"])
    return m

def build_gru(n_features):
    m = Sequential([
        GRU(32, input_shape=(1, n_features), return_sequences=False, kernel_regularizer=l2(0.01)),
        Dropout(0.5), Dense(16, activation="relu", kernel_regularizer=l2(0.01)),
        Dropout(0.3), Dense(1, activation="sigmoid")
    ])
    m.compile(optimizer="adam", loss="binary_crossentropy", metrics=["accuracy"])
    return m

# Train models
print("\n🔄 Training RNN...")
rnn_model = build_rnn(n_features)
rnn_model.fit(X_train_dl, y_train_bal, epochs=80, batch_size=32, validation_split=0.1, class_weight=class_weight, callbacks=[es], verbose=0)
print("✅ RNN done")

print("🔄 Training LSTM...")
lstm_model = build_lstm(n_features)
lstm_model.fit(X_train_dl, y_train_bal, epochs=80, batch_size=32, validation_split=0.1, class_weight=class_weight, callbacks=[es], verbose=0)
print("✅ LSTM done")

print("🔄 Training GRU...")
gru_model = build_gru(n_features)
gru_model.fit(X_train_dl, y_train_bal, epochs=80, batch_size=32, validation_split=0.1, class_weight=class_weight, callbacks=[es], verbose=0)
print("✅ GRU done")

# Get predictions
p1_test = rnn_model.predict(X_test_dl, verbose=0)
p2_test = lstm_model.predict(X_test_dl, verbose=0)
p3_test = gru_model.predict(X_test_dl, verbose=0)

# Stack for meta-learner
X_stack_test = np.hstack([p1_test, p2_test, p3_test])

# Train SVM meta-learner
print("\n🔄 Training SVM Meta-Learner...")
svm_model = SVC(probability=True, class_weight="balanced", C=1, kernel="rbf")
svm_model.fit(X_stack_test, y_test)

# Get probabilities
y_proba_meta = svm_model.predict_proba(X_stack_test)[:, 1]

# Find optimal threshold
thresholds = np.arange(0.1, 0.9, 0.01)
best_thresh = 0.5
best_f1 = 0.0
for t in thresholds:
    preds = (y_proba_meta >= t).astype(int)
    f1 = f1_score(y_test, preds, average="macro", zero_division=0)
    if f1 > best_f1:
        best_f1 = f1
        best_thresh = t

y_pred_final = (y_proba_meta >= best_thresh).astype(int)

# Final evaluation
print("\n" + "="*60)
print("📊 FINAL RESULTS")
print("="*60)
print(f"ROC-AUC  : {roc_auc_score(y_test, y_proba_meta):.4f}")
print(f"Accuracy : {accuracy_score(y_test, y_pred_final):.4f}")
print(f"Threshold: {best_thresh:.2f}")
print("\nClassification Report:")
print(classification_report(y_test, y_pred_final, target_names=["No CKD", "CKD"]))

# Confusion Matrix
cm = confusion_matrix(y_test, y_pred_final)
fig, axes = plt.subplots(1, 2, figsize=(12, 5))
from sklearn.metrics import ConfusionMatrixDisplay, RocCurveDisplay
ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=["No CKD", "CKD"]).plot(ax=axes[0], colorbar=False, cmap="Blues")
axes[0].set_title("Confusion Matrix")
RocCurveDisplay.from_predictions(y_test, y_proba_meta, ax=axes[1], name="Meta-SVM")
axes[1].set_title("ROC Curve")
plt.tight_layout()
plt.savefig("evaluation_plots.png", dpi=150)
plt.show()

def predict_patient_fixed(patient_dict):
    input_df = pd.DataFrame([patient_dict])

    # Force categorical_cols to list
    cats = list(categorical_cols)

    for col in cats:
        if col in input_df.columns:
            le = encoders[col]
            val = str(input_df[col].values[0])
            input_df[col] = int(le.transform([val])[0]) if val in le.classes_ else 0

    for col in feature_names:
        if col not in input_df.columns:
            input_df[col] = 0

    input_df = input_df[feature_names]

    # Check nothing is still string
    for col in input_df.columns:
        if input_df[col].dtype == object:
            print(f"WARNING: {col} is still string → {input_df[col].values[0]}")
            input_df[col] = 0

    input_df = input_df.astype(float)

    input_scaled   = scaler.transform(input_df)
    input_selected = input_scaled[:, selected_idx]
    input_dl       = input_selected.reshape(1, 1, input_selected.shape[1])

    p1 = float(rnn_model.predict(input_dl, verbose=0)[0][0])
    p2 = float(lstm_model.predict(input_dl, verbose=0)[0][0])
    p3 = float(gru_model.predict(input_dl, verbose=0)[0][0])

    stacked     = np.array([[p1, p2, p3]])
    final_proba = float(svm_model.predict_proba(stacked)[0][1])
    final_pred  = 1 if final_proba >= best_thresh else 0

    return {
        "RNN_probability":      round(p1, 4),
        "LSTM_probability":     round(p2, 4),
        "GRU_probability":      round(p3, 4),
        "Meta_SVM_probability": round(final_proba, 4),
        "Threshold_used":       round(best_thresh, 2),
        "Prediction": "CKD Detected" if final_pred == 1 else "No CKD Detected"
    }

# Test with full patient data
sample_full = {
    "Age": 70, "Gender": 1, "Ethnicity": 0,
    "SocioeconomicStatus": 2, "EducationLevel": 3, "BMI": 32.0,
    "Smoking": 1, "AlcoholConsumption": 2, "PhysicalActivity": 2,
    "DietQuality": 3, "SleepQuality": 5,
    "FamilyHistoryKidneyDisease": 1, "FamilyHistoryHypertension": 1,
    "FamilyHistoryDiabetes": 1, "PreviousAcuteKidneyInjury": 1,
    "UrinaryTractInfections": 1, "SystolicBP": 160, "DiastolicBP": 95,
    "FastingBloodSugar": 130, "HbA1c": 7.2, "SerumCreatinine": 2.5,
    "BUNLevels": 30, "GFR": 35, "ProteinInUrine": 1, "ACR": 60,
    "SerumElectrolytesSodium": 135, "SerumElectrolytesPotassium": 5.0,
    "SerumElectrolytesCalcium": 8.5, "SerumElectrolytesPhosphorus": 4.5,
    "HemoglobinLevels": 10.0, "CholesterolTotal": 230,
    "CholesterolLDL": 150, "CholesterolHDL": 35, "CholesterolTriglycerides": 200,
    "ACEInhibitors": 1, "Diuretics": 1, "NSAIDsUse": 0,
    "Statins": 1, "AntidiabeticMedications": 1, "Edema": 1,
    "FatigueLevels": 8, "NauseaVomiting": 3, "MuscleCramps": 4,
    "Itching": 3, "QualityOfLifeScore": 40, "HeavyMetalsExposure": 1,
    "OccupationalExposureChemicals": 1, "WaterQuality": 0,
    "MedicalCheckupsFrequency": 1, "MedicationAdherence": 5,
    "HealthLiteracy": 4,
}

result = predict_patient_fixed(sample_full)
print("\n=== SAMPLE PATIENT PREDICTION ===")
for k, v in result.items():
    print(f"  {k}: {v}")

# Show encoding mappings
print("\n📋 Categorical encoding mappings:")
for col in categorical_cols:
    if col in encoders:
        mapping = {c: int(i) for i, c in enumerate(encoders[col].classes_)}
        print(f"  {col}: {mapping}")

# Test with sample patient (using strings)
print("\n🔬 TESTING WITH SAMPLE PATIENT:")
sample = {
    "Age": 55, 
    "Gender": "Male", 
    "Ethnicity": "Caucasian", 
    "BMI": 28.5, 
    "Smoking": 1, 
    "SystolicBP": 145, 
    "DiastolicBP": 90, 
    "SerumCreatinine": 1.8, 
    "GFR": 55
}

result = predict_patient_fixed(sample)
print("\n📊 PREDICTION RESULTS:")
for k, v in result.items():
    print(f"  {k}: {v}")

# Test with a high-risk patient (using strings)
print("\n🔬 TESTING WITH HIGH-RISK PATIENT:")
high_risk = {
    "Age": 70,
    "Gender": "Male",
    "Ethnicity": "Caucasian",
    "BMI": 32,
    "Smoking": 1,
    "SystolicBP": 160,
    "DiastolicBP": 95,
    "SerumCreatinine": 2.5,
    "GFR": 35,
    "ProteinInUrine": 1,
    "FamilyHistoryKidneyDisease": 1
}

result2 = predict_patient_fixed(high_risk)
print("\n📊 PREDICTION RESULTS:")
for k, v in result2.items():
    print(f"  {k}: {v}")
    

# Save models
os.makedirs("ckd_models", exist_ok=True)
rnn_model.save("ckd_models/rnn_model.keras")
lstm_model.save("ckd_models/lstm_model.keras")
gru_model.save("ckd_models/gru_model.keras")
joblib.dump(svm_model, "ckd_models/svm_meta.pkl")
joblib.dump(scaler, "ckd_models/scaler.pkl")
joblib.dump(encoders, "ckd_models/encoders.pkl")
joblib.dump(selected_idx, "ckd_models/selected_idx.pkl")
joblib.dump(feature_names, "ckd_models/feature_names.pkl")
joblib.dump(categorical_cols, "ckd_models/categorical_cols.pkl")
joblib.dump(best_thresh, "ckd_models/threshold.pkl")
shutil.copy("evaluation_plots.png", "ckd_models/evaluation_plots.png")

# Zip and download
zip_path = "ckd_models.zip"
with zipfile.ZipFile(zip_path, "w") as zf:
    for fname in os.listdir("ckd_models"):
        zf.write(os.path.join("ckd_models", fname), fname)

print(f"\n✅ Models saved to {zip_path}")
files.download(zip_path)
print("✅ Download started!")