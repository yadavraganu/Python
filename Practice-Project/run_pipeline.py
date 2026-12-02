from pathlib import Path
import sys

# Allow the project to run directly from the extracted folder without installation.
PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from order_pipeline.cli import main


if __name__ == "__main__":
    main()
