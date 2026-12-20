from dotenv import load_dotenv
import os
from google import genai
from pathlib import Path
from typing import Optional

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

load_dotenv()

ROOT = Path(__file__).resolve().parent
MODEL_PATH = ROOT / "model_v4_results" / "diabetes_risk_v4.joblib"

if not MODEL_PATH.exists():
    raise FileNotFoundError(
        "V4 model not found. Keep model_v4_results/diabetes_risk_v4.joblib beside main.py."
    )

bundle = joblib.load(MODEL_PATH)

model = bundle["model"]
imputer = bundle["imputer"]
numeric_features = bundle["numeric_features"]
categorical_features = bundle["categorical_features"]
categorical_columns = bundle["categorical_columns"]
transformer = bundle["transformer"]
spline_features = bundle["spline_features"]
linear_features = bundle["linear_features"]
selected_features = bundle["selected_features"]
scaler = bundle["scaler"]

app = FastAPI(title="DiabetesCare V4", version="1.0")


# -------------------------------
# WEBSITE PAGES
# -------------------------------

@app.get("/")
def home():
    return FileResponse(ROOT / "index.html")


@app.get("/assessment")
def assessment():
    return FileResponse(ROOT / "assessment.html")


@app.get("/results")
def results():
    return FileResponse(ROOT / "results.html")


@app.get("/processing")
def processing():
    return FileResponse(ROOT / "processing.html")


@app.get("/static/style.css")
def stylesheet():
    return FileResponse(ROOT / "style.css", media_type="text/css")


@app.get("/static/app.js")
def javascript():
    return FileResponse(ROOT / "app.js", media_type="application/javascript")


@app.get("/static/chatbot.js")
def chatbot_javascript():
    return FileResponse(ROOT / "chatbot.js", media_type="application/javascript")


# -------------------------------
# ASSESSMENT INPUT MODEL
# -------------------------------

class Assessment(BaseModel):
    age: float = Field(gt=0, le=120)
    sex: str
    bmi: Optional[float] = Field(default=None, gt=0, le=100)
    ethanol: Optional[float] = Field(default=None, ge=0, le=2000)
    fatty_liver: Optional[int] = None
    exercise: Optional[int] = None
    alt: Optional[float] = Field(default=None, ge=0, le=2000)
    ast: Optional[float] = Field(default=None, ge=0, le=2000)
    ggt: Optional[float] = Field(default=None, ge=0, le=3000)
    hdl: Optional[float] = Field(default=None, gt=0, le=200)
    total_cholesterol: Optional[float] = Field(default=None, gt=0, le=700)
    triglycerides: Optional[float] = Field(default=None, gt=0, le=3000)
    hba1c: Optional[float] = Field(default=None, gt=0, le=25)
    smoking: Optional[int] = None
    fasting_glucose: Optional[float] = Field(default=None, gt=0, le=700)
    systolic_bp: Optional[float] = Field(default=None, gt=0, le=300)
    diastolic_bp: Optional[float] = Field(default=None, gt=0, le=200)
    horizon_years: int = Field(default=3)


# -------------------------------
# CHATBOT INPUT MODEL
# -------------------------------

class ChatMessage(BaseModel):
    message: str = Field(min_length=1, max_length=1000)


# -------------------------------
# PREDICTION API
# -------------------------------

@app.post("/api/predict")
def predict(payload: Assessment):

    if payload.sex not in ("male", "female"):
        raise HTTPException(
            status_code=400,
            detail="Select male or female. The training dataset contains only these two sex categories."
        )

    if payload.horizon_years not in (1, 3, 5):
        raise HTTPException(
            status_code=400,
            detail="Choose 1, 3 or 5 years."
        )

    sex_code = 1 if payload.sex == "male" else 2

    raw = {
        "sex": sex_code,
        "age": payload.age,
        "ethanol": payload.ethanol,
        "fatty_liver": payload.fatty_liver,
        "bmi": payload.bmi,
        "exercise": payload.exercise,
        "alt": payload.alt,
        "ast": payload.ast,
        "ggt": payload.ggt,
        "hdl": payload.hdl,
        "total_cholesterol": payload.total_cholesterol,
        "triglycerides": payload.triglycerides,
        "hba1c": payload.hba1c,
        "smoking": payload.smoking,
        "fasting_glucose": payload.fasting_glucose,
        "systolic_bp": payload.systolic_bp,
        "diastolic_bp": payload.diastolic_bp,
    }

    row = pd.DataFrame([raw])

    num = pd.DataFrame(
        imputer.transform(row[numeric_features]),
        columns=numeric_features
    )

    cat = pd.DataFrame(
        0.0,
        index=[0],
        columns=categorical_columns
    )

    for column in categorical_features:
        value = (
            str(int(row.iloc[0][column]))
            if pd.notna(row.iloc[0][column])
            else "-1"
        )

        dummy_name = f"{column}_{value}"

        if dummy_name in cat.columns:
            cat.loc[0, dummy_name] = 1.0

    base = pd.concat(
        [num.reset_index(drop=True), cat],
        axis=1
    ).astype(float)

    splines = transformer.transform(base[spline_features])

    spline_names = [
        f"spline_{i}" for i in range(splines.shape[1])
    ]

    spline_frame = pd.DataFrame(
        splines,
        columns=spline_names
    )

    linear_frame = base[linear_features].reset_index(drop=True)

    model_input = pd.concat(
        [spline_frame, linear_frame],
        axis=1
    )

    model_input = model_input.reindex(
        columns=selected_features,
        fill_value=0
    )

    scaled = pd.DataFrame(
        scaler.transform(model_input),
        columns=selected_features
    )

    day = {
        1: 365,
        3: 1095,
        5: 1825
    }[payload.horizon_years]

    survival = float(
        model.predict_survival_function(
            scaled,
            times=[day]
        ).iloc[0, 0]
    )

    risk = max(0.0, min(1.0, 1.0 - survival))

    return {
        "risk_percent": risk * 100,
        "horizon_years": payload.horizon_years,
        "model_version": "V4 leakage-safe spline Cox",
        "disclaimer": (
            "Educational research prototype only; "
            "not a diagnosis or medical advice."
        )
    }


# -------------------------------
# DIABETESCARE AI CHATBOT API
# -------------------------------

@app.post("/api/chat")
def diabetes_chat(payload: ChatMessage):

    message = payload.message.strip()

    diabetes_keywords = [
    "diabetes",
    "blood sugar",
    "glucose",
    "insulin",
    "hba1c",
    "type 1",
    "type 2",
    "prediabetes",
    "diabetic",
    "pancreas",
    "fasting sugar",
    "gestational diabetes",
    "diabetes risk",
    "diabetes symptoms",
    "diabetes prevention",
    "model",
    "prediction",
    "predict",
    "risk score",
    "risk assessment",
    "survival",
    "cox",
    "v4",
    "assessment",
    "how does it work",
    "methodology",
    "features",
    "accuracy"
]

    if not any(word in message.lower() for word in diabetes_keywords):
        return {
            "reply": (
                "I'm DiabetesCare AI. I can only answer questions "
                "related to diabetes. Please ask me a diabetes-related question."
            )
        }

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise HTTPException(
            status_code=503,
            detail="Chatbot API key is not configured."
        )

    try:
        client = genai.Client(api_key=api_key)

        prompt = f"""
        You are DiabetesCare AI, an educational assistant.

        Answer questions related to diabetes, the DiabetesCare
        V4 prediction model, its methodology, features, predictions,
        risk scores, and how the system works.
        Use simple language.
        Do not diagnose or prescribe medicines.
        Encourage consultation with a healthcare professional
        for personal medical concerns.

        User question: {message}
        """

        response = client.models.generate_content(
            model="gemini-3.5-flash",
            contents=prompt
        )

        return {"reply": response.text}

    except Exception as error:
        print("GEMINI ERROR:", repr(error))
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )

# -------------------------------
# RUN SERVER
# -------------------------------

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8000,
        reload=False
    )