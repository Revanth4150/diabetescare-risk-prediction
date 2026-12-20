DIABETESCARE - V4 CONNECTED WEBSITE

FILES
- index.html and style.css: your website interface (existing design retained)
- app.js: sends the form to the local Python backend
- main.py: loads the V4 model and returns 1-, 3- or 5-year estimated risk
- model_v4_results/diabetes_risk_v4.joblib: your trained V4 model bundle

SETUP (Windows / VS Code)
1. Extract this ZIP to a new folder, for example C:\diabetes-connected-v4.
2. Open PowerShell in that folder.
3. Install dependencies once:
   python -m pip install -r requirements.txt
4. Start the website:
   python -m uvicorn main:app --host 127.0.0.1 --port 8000
5. Open http://127.0.0.1:8000 in your browser.

You can also double-click START_WEBSITE.bat after installing dependencies.

IMPORTANT
- Keep the model_v4_results folder beside main.py.
- Do not open index.html directly as a file; use the localhost address.
- This is an academic research prototype, not a medical device or diagnosis.
- Model training data is a Japanese cohort. Predictions are not validated for all populations.
- Missing optional numeric inputs are imputed using medians learned from the training data.
- The model was trained with male/female categories only; the interface asks for one of those categories to run this specific model.
- The model does not use family history, PCOS, gestational diabetes, waist circumference, height, or OGTT. BMI is calculated from height and weight.
- No assessment data is saved by this local backend.
