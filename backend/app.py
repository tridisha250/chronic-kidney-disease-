import os
import joblib
import numpy as np
import pandas as pd
import tensorflow as tf
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, Any
from fastapi.middleware.cors import CORSMiddleware

# Initialize FastAPI app
app = FastAPI(title="CKD Prediction API")

# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Paths
MODELS_DIR = os.path.join(os.path.dirname(__file__), "..", "ckd_models")

# Global variables for models and tools
models = {}
tools = {}

@app.on_event("startup")
def load_models():
    try:
        # Load Deep Learning Models
        models["rnn"] = tf.keras.models.load_model(os.path.join(MODELS_DIR, "rnn_model.keras"))
        models["lstm"] = tf.keras.models.load_model(os.path.join(MODELS_DIR, "lstm_model.keras"))
        models["gru"] = tf.keras.models.load_model(os.path.join(MODELS_DIR, "gru_model.keras"))
        
        # Load Scikit-learn models and tools
        models["svm"] = joblib.load(os.path.join(MODELS_DIR, "svm_meta.pkl"))
        tools["scaler"] = joblib.load(os.path.join(MODELS_DIR, "scaler.pkl"))
        tools["encoders"] = joblib.load(os.path.join(MODELS_DIR, "encoders.pkl"))
        tools["selected_idx"] = joblib.load(os.path.join(MODELS_DIR, "selected_idx.pkl"))
        tools["feature_names"] = joblib.load(os.path.join(MODELS_DIR, "feature_names.pkl"))
        tools["categorical_cols"] = joblib.load(os.path.join(MODELS_DIR, "categorical_cols.pkl"))
        tools["threshold"] = joblib.load(os.path.join(MODELS_DIR, "threshold.pkl"))
        
        print("All models and tools loaded successfully.")
    except Exception as e:
        print(f"Error loading models: {str(e)}")
        raise e

class PatientData(BaseModel):
    data: Dict[str, Any]

@app.get("/")
def read_root():
    return {"message": "CKD Prediction API is running"}

@app.get("/info")
def get_info():
    return {
        "features": tools["feature_names"],
        "categorical_cols": tools["categorical_cols"],
        "threshold": float(tools["threshold"])
    }

@app.post("/predict")
def predict(patient: PatientData):
    try:
        input_dict = patient.data
        input_df = pd.DataFrame([input_dict])

        # Encode categoricals (only if value is a string label, not already numeric)
        for col in tools["categorical_cols"]:
            if col in input_df.columns:
                val = input_df[col].values[0]
                # If already numeric, trust it and leave it alone
                try:
                    input_df[col] = int(float(val))
                except (ValueError, TypeError):
                    # It's a string label — encode it
                    le = tools["encoders"][col]
                    val_str = str(val)
                    if val_str in le.classes_:
                        input_df[col] = le.transform([val_str])[0]
                    else:
                        input_df[col] = 0

        # Realistic physiological defaults for missing features
        DEFAULTS = {
            "BMI": 25.0,
            "SleepQuality": 7,
            "UrinaryTractInfections": 0,
            "ProteinInUrine": 0,
            "ACR": 15,
            "SerumElectrolytesSodium": 140,
            "SerumElectrolytesPotassium": 4.0,
            "SerumElectrolytesCalcium": 9.5,
            "SerumElectrolytesPhosphorus": 3.5,
            "HemoglobinLevels": 14.0,
            "CholesterolTotal": 180,
            "CholesterolLDL": 100,
            "CholesterolHDL": 50,
            "CholesterolTriglycerides": 150,
            "ACEInhibitors": 0,
            "Diuretics": 0,
            "NSAIDsUse": 0,
            "Statins": 0,
            "AntidiabeticMedications": 0,
            "Edema": 0,
            "NauseaVomiting": 0,
            "MuscleCramps": 0,
            "Itching": 0,
            "HeavyMetalsExposure": 0,
            "OccupationalExposureChemicals": 0,
            "WaterQuality": 1,
            "MedicalCheckupsFrequency": 2,
            "MedicationAdherence": 7,
            "HealthLiteracy": 5,
        }

        # Ensure all features are present with proper defaults
        for col in tools["feature_names"]:
            if col not in input_df.columns:
                input_df[col] = DEFAULTS.get(col, 0)
        
        input_df = input_df[tools["feature_names"]]
        
        # Scale and select features
        input_scaled = tools["scaler"].transform(input_df)
        input_selected = input_scaled[:, tools["selected_idx"]]
        input_dl = input_selected.reshape(1, 1, input_selected.shape[1])

        # Get DL probabilities
        p1 = float(models["rnn"].predict(input_dl, verbose=0)[0][0])
        p2 = float(models["lstm"].predict(input_dl, verbose=0)[0][0])
        p3 = float(models["gru"].predict(input_dl, verbose=0)[0][0])

        # Meta-SVM prediction
        stacked = np.array([[p1, p2, p3]])
        final_proba = float(models["svm"].predict_proba(stacked)[0][1])
        final_pred = 1 if final_proba >= tools["threshold"] else 0

        return {
            "probabilities": {
                "rnn": round(p1, 4),
                "lstm": round(p2, 4),
                "gru": round(p3, 4),
                "meta_svm": round(final_proba, 4)
            },
            "threshold": round(float(tools["threshold"]), 2),
            "prediction": "CKD Detected" if final_pred == 1 else "No CKD Detected",
            "prediction_code": int(final_pred)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
