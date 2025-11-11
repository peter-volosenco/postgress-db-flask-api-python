
# Create virtual env & install deps

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt


# Run project
export FLASK_ENV=development  # optional
python run.py
# API on http://127.0.0.1:5000