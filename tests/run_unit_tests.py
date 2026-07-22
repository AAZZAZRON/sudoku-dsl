import sys
from collections import defaultdict
from pathlib import Path

import pytest


class PerFileSummary:
    def __init__(self):
        self.counts = defaultdict(lambda: {"passed": 0, "failed": 0})

    def pytest_runtest_logreport(self, report):
        if report.when != "call" or report.outcome not in ("passed", "failed"):
            return
        file = report.nodeid.split("::")[0]
        self.counts[file][report.outcome] += 1

    def pytest_terminal_summary(self, terminalreporter):
        terminalreporter.write_sep("=", "results by file")
        for file, counts in sorted(self.counts.items()):
            terminalreporter.write_line(
                f"{file} - {counts['passed']} passed, {counts['failed']} failed"
            )


if __name__ == "__main__":
    repo_root = Path(__file__).resolve().parent.parent
    plugin = PerFileSummary()
    sys.exit(pytest.main(["-q", str(repo_root / "tests")], plugins=[plugin]))
