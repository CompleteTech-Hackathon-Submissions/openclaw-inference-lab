"""Entry point for one native tool call; run with Python -I -B -S."""

from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parent))

from inference_lab.native import main

if __name__ == "__main__":
    sys.exit(main())
