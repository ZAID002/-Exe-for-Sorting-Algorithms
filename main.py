"""
Root launcher for SortLab Desktop Application.
"""
import sys
import os

# Ensure current working directory is in sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sortlab.main import run_app

if __name__ == "__main__":
    sys.exit(run_app())
