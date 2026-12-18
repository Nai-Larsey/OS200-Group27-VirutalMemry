"""Starts the Virtual Memory Simulator.   Run:  python main.py"""
import sys


def main():
    try:
        from gui.app import SimulatorApp
    except ModuleNotFoundError as missing:
        sys.exit(f"Missing package: {missing.name}. Install it once with:\n"
                 "    python -m pip install -r requirements.txt")
    SimulatorApp().mainloop()


if __name__ == "__main__":
    main()
