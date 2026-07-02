"""
main.py
---------
Entry point for the IIoT Infrastructure Monitor application.

To run in Thonny IDE:
  1. Open this file (main.py) in Thonny.
  2. Press F5 (or the "Run" button).
  3. The application window will open automatically.

Requires Python 3.8+. Tkinter is included in the standard Python
installation (and therefore in Thonny). matplotlib is optional: if it
is not installed, everything works except the "Trends" tab, which will
show installation instructions instead.
"""

import os
import sys

# Allows main.py to be run directly from Thonny without manually
# configuring PYTHONPATH: adds the project root to sys.path.
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from src.gui.app import run

if __name__ == "__main__":
    run()
