
FloatChat Enhanced Prototype
===========================

How to run:

1. Install deps:
   pip install -r requirements.txt

2. Run backend from repository root:
   uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000

3. Run frontend:
   streamlit run frontend/app.py

Then open the Streamlit UI and click 'Run Query' to see map and profile plots.
