document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('predictionForm');
    const steps = document.querySelectorAll('.form-step');
    const stepIndicators = document.querySelectorAll('.step');
    const nextBtn = document.getElementById('nextBtn');
    const prevBtn = document.getElementById('prevBtn');
    const loadingOverlay = document.getElementById('loadingOverlay');
    const resultView = document.getElementById('resultView');
    const resetBtn = document.getElementById('resetBtn');
    const downloadAnchor = document.getElementById('downloadAnchor');
    const downloadProofBtn = document.getElementById('downloadProofBtn');
    let lastData = null;
    let selectedSampleData = null; // Full 51-feature data from dropdown

    const samplePatients = [
        {"name": "✅ HEALTHY (Low Risk)", "data": {"Age": 32, "Gender": 1, "Ethnicity": 3, "SocioeconomicStatus": 3, "EducationLevel": 4, "BMI": 22.0, "Smoking": 0, "AlcoholConsumption": 1, "PhysicalActivity": 4, "DietQuality": 4, "SleepQuality": 8, "FamilyHistoryKidneyDisease": 0, "FamilyHistoryHypertension": 0, "FamilyHistoryDiabetes": 0, "PreviousAcuteKidneyInjury": 0, "UrinaryTractInfections": 0, "SystolicBP": 118, "DiastolicBP": 78, "FastingBloodSugar": 85, "HbA1c": 5.1, "SerumCreatinine": 0.8, "BUNLevels": 12, "GFR": 95, "ProteinInUrine": 0, "ACR": 10, "SerumElectrolytesSodium": 140, "SerumElectrolytesPotassium": 4.0, "SerumElectrolytesCalcium": 9.5, "SerumElectrolytesPhosphorus": 3.5, "HemoglobinLevels": 14.0, "CholesterolTotal": 170, "CholesterolLDL": 95, "CholesterolHDL": 55, "CholesterolTriglycerides": 100, "ACEInhibitors": 0, "Diuretics": 0, "NSAIDsUse": 0, "Statins": 0, "AntidiabeticMedications": 0, "Edema": 0, "FatigueLevels": 2, "NauseaVomiting": 0, "MuscleCramps": 0, "Itching": 0, "QualityOfLifeScore": 90, "HeavyMetalsExposure": 0, "OccupationalExposureChemicals": 0, "WaterQuality": 2, "MedicalCheckupsFrequency": 3, "MedicationAdherence": 9, "HealthLiteracy": 8}},
        {"name": "⚠️ EARLY CKD (Moderate Risk)", "data": {"Age": 48, "Gender": 0, "Ethnicity": 2, "SocioeconomicStatus": 2, "EducationLevel": 2, "BMI": 29.0, "Smoking": 1, "AlcoholConsumption": 2, "PhysicalActivity": 2, "DietQuality": 3, "SleepQuality": 6, "FamilyHistoryKidneyDisease": 1, "FamilyHistoryHypertension": 1, "FamilyHistoryDiabetes": 0, "PreviousAcuteKidneyInjury": 0, "UrinaryTractInfections": 1, "SystolicBP": 135, "DiastolicBP": 85, "FastingBloodSugar": 105, "HbA1c": 5.8, "SerumCreatinine": 1.2, "BUNLevels": 18, "GFR": 75, "ProteinInUrine": 1, "ACR": 30, "SerumElectrolytesSodium": 139, "SerumElectrolytesPotassium": 4.3, "SerumElectrolytesCalcium": 9.2, "SerumElectrolytesPhosphorus": 3.8, "HemoglobinLevels": 13.0, "CholesterolTotal": 195, "CholesterolLDL": 115, "CholesterolHDL": 48, "CholesterolTriglycerides": 160, "ACEInhibitors": 1, "Diuretics": 0, "NSAIDsUse": 1, "Statins": 0, "AntidiabeticMedications": 0, "Edema": 0, "FatigueLevels": 4, "NauseaVomiting": 1, "MuscleCramps": 1, "Itching": 1, "QualityOfLifeScore": 75, "HeavyMetalsExposure": 0, "OccupationalExposureChemicals": 0, "WaterQuality": 1, "MedicalCheckupsFrequency": 2, "MedicationAdherence": 7, "HealthLiteracy": 6}},
        {"name": "🟠 MODERATE CKD (High Risk)", "data": {"Age": 62, "Gender": 1, "Ethnicity": 1, "SocioeconomicStatus": 1, "EducationLevel": 2, "BMI": 33.5, "Smoking": 1, "AlcoholConsumption": 1, "PhysicalActivity": 1, "DietQuality": 2, "SleepQuality": 5, "FamilyHistoryKidneyDisease": 1, "FamilyHistoryHypertension": 1, "FamilyHistoryDiabetes": 1, "PreviousAcuteKidneyInjury": 1, "UrinaryTractInfections": 2, "SystolicBP": 148, "DiastolicBP": 92, "FastingBloodSugar": 125, "HbA1c": 6.8, "SerumCreatinine": 1.9, "BUNLevels": 25, "GFR": 52, "ProteinInUrine": 2, "ACR": 80, "SerumElectrolytesSodium": 136, "SerumElectrolytesPotassium": 4.8, "SerumElectrolytesCalcium": 8.8, "SerumElectrolytesPhosphorus": 4.2, "HemoglobinLevels": 11.0, "CholesterolTotal": 225, "CholesterolLDL": 145, "CholesterolHDL": 38, "CholesterolTriglycerides": 210, "ACEInhibitors": 1, "Diuretics": 1, "NSAIDsUse": 0, "Statins": 1, "AntidiabeticMedications": 1, "Edema": 1, "FatigueLevels": 7, "NauseaVomiting": 2, "MuscleCramps": 3, "Itching": 2, "QualityOfLifeScore": 55, "HeavyMetalsExposure": 0, "OccupationalExposureChemicals": 1, "WaterQuality": 0, "MedicalCheckupsFrequency": 1, "MedicationAdherence": 5, "HealthLiteracy": 4}},
        {"name": "🔴 SEVERE CKD (Very High Risk)", "data": {"Age": 75, "Gender": 0, "Ethnicity": 0, "SocioeconomicStatus": 1, "EducationLevel": 1, "BMI": 35.0, "Smoking": 2, "AlcoholConsumption": 3, "PhysicalActivity": 1, "DietQuality": 1, "SleepQuality": 3, "FamilyHistoryKidneyDisease": 1, "FamilyHistoryHypertension": 1, "FamilyHistoryDiabetes": 1, "PreviousAcuteKidneyInjury": 1, "UrinaryTractInfections": 3, "SystolicBP": 165, "DiastolicBP": 98, "FastingBloodSugar": 145, "HbA1c": 7.5, "SerumCreatinine": 3.2, "BUNLevels": 38, "GFR": 28, "ProteinInUrine": 3, "ACR": 150, "SerumElectrolytesSodium": 133, "SerumElectrolytesPotassium": 5.3, "SerumElectrolytesCalcium": 8.2, "SerumElectrolytesPhosphorus": 4.8, "HemoglobinLevels": 9.5, "CholesterolTotal": 245, "CholesterolLDL": 165, "CholesterolHDL": 32, "CholesterolTriglycerides": 240, "ACEInhibitors": 1, "Diuretics": 1, "NSAIDsUse": 0, "Statins": 1, "AntidiabeticMedications": 1, "Edema": 2, "FatigueLevels": 9, "NauseaVomiting": 4, "MuscleCramps": 5, "Itching": 4, "QualityOfLifeScore": 30, "HeavyMetalsExposure": 1, "OccupationalExposureChemicals": 1, "WaterQuality": 0, "MedicalCheckupsFrequency": 0, "MedicationAdherence": 3, "HealthLiteracy": 2}},
        {"name": "🩸 DIABETIC RISK CASE", "data": {"Age": 58, "Gender": 1, "Ethnicity": 3, "SocioeconomicStatus": 2, "EducationLevel": 3, "BMI": 31.0, "Smoking": 0, "AlcoholConsumption": 1, "PhysicalActivity": 2, "DietQuality": 2, "SleepQuality": 6, "FamilyHistoryKidneyDisease": 0, "FamilyHistoryHypertension": 1, "FamilyHistoryDiabetes": 1, "PreviousAcuteKidneyInjury": 0, "UrinaryTractInfections": 2, "SystolicBP": 142, "DiastolicBP": 88, "FastingBloodSugar": 160, "HbA1c": 7.8, "SerumCreatinine": 1.6, "BUNLevels": 22, "GFR": 60, "ProteinInUrine": 1, "ACR": 45, "SerumElectrolytesSodium": 137, "SerumElectrolytesPotassium": 4.6, "SerumElectrolytesCalcium": 9.0, "SerumElectrolytesPhosphorus": 4.0, "HemoglobinLevels": 12.0, "CholesterolTotal": 215, "CholesterolLDL": 135, "CholesterolHDL": 42, "CholesterolTriglycerides": 190, "ACEInhibitors": 1, "Diuretics": 0, "NSAIDsUse": 0, "Statins": 1, "AntidiabeticMedications": 1, "Edema": 1, "FatigueLevels": 6, "NauseaVomiting": 1, "MuscleCramps": 2, "Itching": 1, "QualityOfLifeScore": 60, "HeavyMetalsExposure": 0, "OccupationalExposureChemicals": 0, "WaterQuality": 1, "MedicalCheckupsFrequency": 2, "MedicationAdherence": 6, "HealthLiteracy": 5}},
        {"name": "⚡ HYPERTENSIVE RISK CASE", "data": {"Age": 68, "Gender": 0, "Ethnicity": 1, "SocioeconomicStatus": 2, "EducationLevel": 2, "BMI": 30.5, "Smoking": 1, "AlcoholConsumption": 2, "PhysicalActivity": 2, "DietQuality": 3, "SleepQuality": 5, "FamilyHistoryKidneyDisease": 1, "FamilyHistoryHypertension": 1, "FamilyHistoryDiabetes": 0, "PreviousAcuteKidneyInjury": 0, "UrinaryTractInfections": 1, "SystolicBP": 158, "DiastolicBP": 96, "FastingBloodSugar": 108, "HbA1c": 5.9, "SerumCreatinine": 1.7, "BUNLevels": 24, "GFR": 58, "ProteinInUrine": 1, "ACR": 55, "SerumElectrolytesSodium": 138, "SerumElectrolytesPotassium": 4.4, "SerumElectrolytesCalcium": 9.1, "SerumElectrolytesPhosphorus": 4.1, "HemoglobinLevels": 12.5, "CholesterolTotal": 205, "CholesterolLDL": 125, "CholesterolHDL": 45, "CholesterolTriglycerides": 175, "ACEInhibitors": 1, "Diuretics": 1, "NSAIDsUse": 0, "Statins": 1, "AntidiabeticMedications": 0, "Edema": 1, "FatigueLevels": 5, "NauseaVomiting": 1, "MuscleCramps": 2, "Itching": 1, "QualityOfLifeScore": 65, "HeavyMetalsExposure": 0, "OccupationalExposureChemicals": 0, "WaterQuality": 1, "MedicalCheckupsFrequency": 2, "MedicationAdherence": 6, "HealthLiteracy": 5}}
    ];

    // Populate dropdown
    function initSampleSelector() {
        samplePatients.forEach((patient, index) => {
            const option = document.createElement('option');
            option.value = index;
            option.textContent = patient.name;
            sampleSelector.appendChild(option);
        });
    }

    initSampleSelector();

    let currentStep = 0;

    // Handle range inputs display
    const ranges = document.querySelectorAll('input[type="range"]');
    ranges.forEach(range => {
        const label = range.previousElementSibling;
        const originalText = label.innerText;
        label.innerText = `${originalText}: ${range.value}`;
        
        range.addEventListener('input', () => {
            label.innerText = `${originalText}: ${range.value}`;
        });
    });

    sampleSelector.addEventListener('change', (e) => {
        const index = e.target.value;
        if (index === "") {
            selectedSampleData = null;
            return;
        }

        // Store full 51-feature data for direct submission
        selectedSampleData = samplePatients[index].data;

        // Also populate visible form fields for display
        Object.keys(selectedSampleData).forEach(key => {
            const input = form.querySelector(`[name="${key}"]`);
            if (input) {
                input.value = selectedSampleData[key];
                if (input.type === 'range') {
                    input.dispatchEvent(new Event('input'));
                }
            }
        });
    });

    // Navigation logic
    nextBtn.addEventListener('click', () => {
        if (currentStep < steps.length - 1) {
            steps[currentStep].classList.remove('active');
            stepIndicators[currentStep].classList.remove('active');
            currentStep++;
            steps[currentStep].classList.add('active');
            stepIndicators[currentStep].classList.add('active');
            
            if (currentStep === steps.length - 1) {
                nextBtn.innerText = 'Analyze';
                nextBtn.classList.add('btn-analyze');
            }
            prevBtn.disabled = false;
        } else {
            submitForm();
        }
    });

    prevBtn.addEventListener('click', () => {
        if (currentStep > 0) {
            steps[currentStep].classList.remove('active');
            stepIndicators[currentStep].classList.remove('active');
            currentStep--;
            steps[currentStep].classList.add('active');
            stepIndicators[currentStep].classList.add('active');
            
            nextBtn.innerText = 'Next';
            nextBtn.classList.remove('btn-analyze');
            
            if (currentStep === 0) {
                prevBtn.disabled = true;
            }
        }
    });

    async function submitForm() {
        let data;

        if (selectedSampleData) {
            // Use the FULL 51-feature scenario data directly — no fields lost
            data = { ...selectedSampleData };
        } else {
            // Manual form: collect only the visible fields
            const formData = new FormData(form);
            data = {};
            formData.forEach((value, key) => {
                data[key] = isNaN(value) ? value : parseFloat(value);
            });
        }

        // Show loading
        loadingOverlay.classList.remove('hidden');
        form.classList.add('hidden');

        try {
            lastData = data;
            document.getElementById('rawInput').textContent = JSON.stringify(data, null, 2);

            const response = await fetch('http://localhost:8000/predict', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ data })
            });

            if (!response.ok) throw new Error('Prediction failed');

            const result = await response.json();
            document.getElementById('rawOutput').textContent = JSON.stringify(result, null, 2);
            showResults(result);
        } catch (error) {
            console.error(error);
            alert('Error connecting to prediction server. Make sure the backend is running.');
            loadingOverlay.classList.add('hidden');
            form.classList.remove('hidden');
        }
    }

    function showResults(result) {
        loadingOverlay.classList.add('hidden');
        resultView.classList.remove('hidden');

        // Update score ring
        const metaScore = Math.round(result.probabilities.meta_svm * 100);
        document.getElementById('metaScore').innerText = `${metaScore}%`;
        
        const circle = document.querySelector('.score-ring .meter');
        const offset = 283 - (283 * metaScore) / 100;
        circle.style.strokeDashoffset = offset;

        // Update text
        const predictionText = document.getElementById('predictionText');
        predictionText.innerText = result.prediction;
        predictionText.style.color = result.prediction_code === 1 ? '#ff4d4d' : '#00e676';

        // Update model bars
        updateBar('rnn', result.probabilities.rnn);
        updateBar('lstm', result.probabilities.lstm);
        updateBar('gru', result.probabilities.gru);
    }

    function updateBar(id, value) {
        const percent = Math.round(value * 100);
        document.getElementById(`${id}Bar`).style.width = `${percent}%`;
        document.getElementById(`${id}Val`).innerText = `${percent}%`;
    }

    resetBtn.addEventListener('click', () => {
        resultView.classList.add('hidden');
        form.classList.remove('hidden');
        form.reset();
        currentStep = 0;
        steps.forEach((s, i) => {
            s.classList.toggle('active', i === 0);
            stepIndicators[i].classList.toggle('active', i === 0);
        });
        nextBtn.innerText = 'Next';
        prevBtn.disabled = true;
    });
    // Toggle Debug Panel
    const toggleDebug = document.getElementById('toggleDebug');
    const debugContent = document.getElementById('debugContent');
    
    toggleDebug.addEventListener('click', () => {
        debugContent.classList.toggle('hidden');
        toggleDebug.innerText = debugContent.classList.contains('hidden') ? 'View Raw Model Data ↓' : 'Hide Raw Model Data ↑';
    });

    // Download Proof Script
    downloadProofBtn.addEventListener('click', () => {
        if (!lastData) return;
        
        const pythonCode = `import os
import pickle
import pandas as pd
import numpy as np
import tensorflow as tf

# Load Models (Relative to root)
MODELS_DIR = "ckd_models"

def load_models():
    models = {}
    models["rnn"] = tf.keras.models.load_model(os.path.join(MODELS_DIR, "rnn_model.keras"))
    models["lstm"] = tf.keras.models.load_model(os.path.join(MODELS_DIR, "lstm_model.keras"))
    models["gru"] = tf.keras.models.load_model(os.path.join(MODELS_DIR, "gru_model.keras"))
    
    with open(os.path.join(MODELS_DIR, "svm_meta.pkl"), "rb") as f:
        models["svm_meta"] = pickle.load(f)
    with open(os.path.join(MODELS_DIR, "scaler.pkl"), "rb") as f:
        models["scaler"] = pickle.load(f)
    with open(os.path.join(MODELS_DIR, "selected_idx.pkl"), "rb") as f:
        models["selected_idx"] = pickle.load(f)
    with open(os.path.join(MODELS_DIR, "threshold.pkl"), "rb") as f:
        models["threshold"] = pickle.load(f)
    with open(os.path.join(MODELS_DIR, "feature_names.pkl"), "rb") as f:
        models["feature_names"] = pickle.load(f)
    return models

# The EXACT data from the UI
patient_data = ${JSON.stringify(lastData, null, 4)}

# PREDICTION LOGIC
models = load_models()
feature_names = models["feature_names"]
df = pd.DataFrame([patient_data])

# Fill missing with realistic defaults (matching backend)
defaults = {
    "SerumElectrolytesSodium": 140,
    "SerumElectrolytesPotassium": 4.0,
    "SerumElectrolytesCalcium": 9.5,
    "SerumElectrolytesPhosphorus": 3.5,
    "HemoglobinLevels": 14.0,
    "CholesterolTotal": 180,
    "CholesterolLDL": 100,
    "CholesterolHDL": 50,
    "CholesterolTriglycerides": 150,
}

for col in feature_names:
    if col not in df.columns:
        df[col] = defaults.get(col, 0)

df = df[feature_names].astype(float)
scaled = models["scaler"].transform(df)
selected = scaled[:, models["selected_idx"]]
dl_input = selected.reshape(1, 1, -1)

# Get Base Probabilities
p_rnn = float(models["rnn"].predict(dl_input, verbose=0)[0][0])
p_lstm = float(models["lstm"].predict(dl_input, verbose=0)[0][0])
p_gru = float(models["gru"].predict(dl_input, verbose=0)[0][0])

# Meta Prediction
stacked = np.array([[p_rnn, p_lstm, p_gru]])
p_meta = float(models["svm_meta"].predict_proba(stacked)[0][1])

print("="*40)
print("ULTIMATE PROOF RESULTS")
print("="*40)
print(f"RNN Prob:   {p_rnn:.4f}")
print(f"LSTM Prob:  {p_lstm:.4f}")
print(f"GRU Prob:   {p_gru:.4f}")
print(f"META PROB:  {p_meta:.4f}")
print(f"THRESHOLD:  {models['threshold']:.2f}")
print(f"PREDICTION: {'CKD Detected' if p_meta >= models['threshold'] else 'No CKD Detected'}")
print("="*40)
`;
        
        const blob = new Blob([pythonCode], { type: 'text/plain' });
        const url = window.URL.createObjectURL(blob);
        downloadAnchor.href = url;
        downloadAnchor.download = "ckd_proof_test.py";
        downloadAnchor.click();
        window.URL.revokeObjectURL(url);
    });
});
