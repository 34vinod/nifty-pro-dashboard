# NIFTY PRO – Android + Windows Dashboard

## Run on Windows
1. Install Python 3.11 or newer from https://www.python.org/downloads/
2. Extract this ZIP.
3. Open Command Prompt in this folder.
4. Run:
   ```bash
   pip install -r requirements.txt
   streamlit run app.py
   ```
5. Open the local URL shown (normally http://localhost:8501).

## Run on Android
The dashboard is a web app, not a standalone APK. To use it on Android:
1. Deploy this folder to Streamlit Community Cloud (free account required) or another Python hosting service.
2. Open the deployed HTTPS URL in Chrome on Android.
3. Chrome menu (⋮) > Add to Home screen / Install app.

## Data
- Demo mode is sample data for layout testing only; it is NOT live data.
- For actual daily FII/DII cash flow and participant-wise OI, download the latest official NSE CSV reports and upload them in the dashboard.
- Column headings can vary by report version. If a CSV is not recognised, check that it contains FII Buy/Sell, DII Buy/Sell, and participant-wise Index Futures Long/Short columns.
- No Angel One credentials are needed for the FII/DII and participant report upload version.
- This version does not execute trades or provide guaranteed signals.

## Important
NSE may change report formats and access methods. Official FII/DII and participant data are generally published after market hours, so do not treat them as live intraday positioning.
