#!/usr/bin/env python3
"""
AI Mentor - Main entry point
"""

import sys
import os

# Add src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from api.app import app

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8000)
