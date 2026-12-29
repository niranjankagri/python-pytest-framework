"""Writes a Markdown pass/fail table from a pytest JUnit XML file, for the GitHub Actions summary.

Usage: python .github/scripts/summary.py "<title>" reports/junit.xml >> "$GITHUB_STEP_SUMMARY"
"""

import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def results_by_test(suite: ET.Element) -> dict[str, str]:
    """Maps each test's name to "passed", "failed" or "skipped", in run order.

    The totals in the <testsuite> tag cannot be used: when a test fails and its fixture then breaks
    in teardown, pytest writes two <testcase> elements with the same name and counts both. Here that
    is one failed test. A test that passed but broke in teardown counts as failed too.
    """
    results: dict[str, str] = {}
    for case in suite.iter("testcase"):
        name = f"{case.get('classname')}.{case.get('name')}"
        if case.find("failure") is not None or case.find("error") is not None:
            results[name] = "failed"
        elif case.find("skipped") is not None:
            results.setdefault(name, "skipped")
        else:
            results.setdefault(name, "passed")
    return results


def build_summary(title: str, path: Path) -> str:
    """Returns the table for one JUnit XML file: totals, then the names of the failed tests."""
    lines = [f"### {title}", ""]
    if not path.exists():
        return "\n".join([*lines, "No results file: the tests did not run (see the job log)."])
    root = ET.parse(path).getroot()
    # pytest writes <testsuites><testsuite time=..><testcase ..>
    suite = root if root.tag == "testsuite" else root.find("testsuite")
    results = results_by_test(suite)
    outcomes = list(results.values())
    passed, failed, skipped = (outcomes.count(outcome) for outcome in ("passed", "failed", "skipped"))
    lines += [
        "| Total | Passed | Failed | Skipped | Time |",
        "|---|---|---|---|---|",
        f"| {len(results)} | {passed} | {failed} | {skipped} | {float(suite.get('time', 0)):.0f} s |",
    ]
    if failed:
        lines += ["", "Failed:"]
        lines += [f"- `{name}`" for name, outcome in results.items() if outcome == "failed"]
    return "\n".join([*lines, "", "HTML report: see the run's artifacts."])


if __name__ == "__main__":
    print(build_summary(sys.argv[1], Path(sys.argv[2])))
