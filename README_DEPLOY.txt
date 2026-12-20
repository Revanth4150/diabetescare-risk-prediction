DEPLOY THE DIABETES V4 WEBSITE

This package is prepared for Render deployment.

1. Create/sign in to GitHub.
2. Create a NEW private repository named diabetes-risk-v4.
3. Upload the CONTENTS of this folder to the repository (not the outer folder).
4. On Render, choose New + -> Web Service.
5. Connect the GitHub repository.
6. Render should detect render.yaml. If it asks for settings:
   - Runtime: Python
   - Build command: pip install -r requirements.txt
   - Start command: uvicorn main:app --host 0.0.0.0 --port $PORT
7. Deploy and wait for the service to become Live.
8. Open the Render URL and share it with your friends.

IMPORTANT:
- This app is an academic prototype, not a medical device or diagnosis.
- The training cohort is Japanese; performance is not established for all populations.
- Use fictional/sample data for demonstrations. Do not collect real health information.
- This demo does not save assessment submissions, but public endpoints can still be accessed by others.
- A free hosting service may sleep when idle and take time to wake.
- Keep your GitHub repository private if you do not want the model/code publicly visible.
