# ------------------------------------------------------------------------------------
# Developed by Carpathian, LLC.
# ------------------------------------------------------------------------------------
# Legal Notice: Distribution Not Authorized.
# ------------------------------------------------------------------------------------
# Notes:
# - Simple launcher script for the Flask application
# - Use this to start the server: python run.py
# ------------------------------------------------------------------------------------

"""
Run the Flask application
"""

import sys
import os

# Add src directory to path so we can import app
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from app import app

if __name__ == '__main__':
    print("=" * 60)
    print("Starting Carpathian Flask Test Application")
    print("=" * 60)
    print("Access the app at: http://localhost:3005")
    print("Press CTRL+C to stop the server")
    print("=" * 60)
    app.run(host='0.0.0.0', port=3005, debug=False)
