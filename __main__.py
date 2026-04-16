"""
Entry point for running the web application

Usage:
    python -m scripts.app
    or
    mica-web  (after pip install -e .)
"""
from scripts.app import app

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
