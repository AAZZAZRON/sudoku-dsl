import sys
from pathlib import Path

import pytest

if __name__ == "__main__":
    repo_root = Path(__file__).resolve().parent.parent
    sys.exit(pytest.main(["-q", str(repo_root / "tests")]))
