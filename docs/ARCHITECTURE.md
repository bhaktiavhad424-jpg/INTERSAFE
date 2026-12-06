# INTERSAFE Architecture
User -> Streamlit UI (main.py) -> Clean (utils.py) -> MCA Check (mca_api.py) -> Features -> Detector + ML (detector.py + model.py) -> Ghost Score + Report
ML: RandomForest, Features: age, directors, filings_missing, address_changes, capital. False Positive Protection: MCA strong record = Genuine.
