# SupplyBridge AI — Full Prototype Starter

This is a functional local prototype for a community supply-and-demand bridge. It supports general products and a special food-surplus redistribution use case.

## Included working features
- Add supply and demand listings.
- Persist listings and requests in SQLite (`supplybridge.db` is created automatically).
- Browse and search the community board.
- Generate explainable product matches using product, unit, location, urgency and best-before information.
- Send interest requests.
- Track listings and community activity.
- Export listings to CSV.
- English, Tamil and Hindi interface labels.
- Browser text-to-speech guidance.
- Optional browser speech-to-text input using `streamlit-mic-recorder`.

## Run on Windows
1. Install Python 3.10 or newer.
2. Extract this ZIP.
3. Open Command Prompt inside the `supplybridge_ai` folder.
4. Run:
   `python -m venv .venv`
5. Activate:
   `.venv\Scripts\activate`
6. Install:
   `python -m pip install -r requirements.txt`
7. Run:
   `python -m streamlit run app.py`
8. Open the local URL shown in Command Prompt (usually http://localhost:8501).

## Voice notes
- Voice input depends on browser support and microphone permission. Chrome or Edge is recommended.
- Spoken guidance uses the browser's speech synthesis voices. Tamil/Hindi voice availability depends on the device.
- If the optional microphone component fails to install or the browser does not support it, the rest of the application still works using typed input.

## Important prototype limitations
- This is a local demonstration app, not a public production service.
- It does not provide secure user authentication, verified identities, live GPS, route optimization, payments, messaging delivery, or real AI/ML forecasting.
- The match score is a transparent heuristic, not a trained AI model. It is intended to explain a suggested match.
- Distance is a user-entered estimate, not live map distance.
- Product quality, safety, freshness and delivery must be verified by participants.
- Do not enter sensitive personal information. Use demo names and sample data.

## Suggested demo
1. In Settings, set a display name (e.g. "Avadi Farm").
2. Add a Supply listing: Tomato, 100 kg, Avadi.
3. Change display name to "Community Kitchen" and add Demand: Tomato, 70 kg, Avadi.
4. Open Smart Matches and show the suggested 70 kg match.
5. Open Impact and show listings and activity.
6. Try Tamil interface and spoken guidance.
