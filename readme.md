
# Create virtual env & install deps

1. python -m venv .venv
2. source .venv/bin/activate        # Windows: .venv\Scripts\activate
3. pip install -r requirements.txt


# Run project
1. export FLASK_ENV=development  # optional
2. python run.py


# API on http://127.0.0.1:5000/health