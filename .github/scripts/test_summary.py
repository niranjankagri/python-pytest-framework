"""Tests of summary.py. They need no browser and no demo site: python -m pytest .github/scripts"""

from pathlib import Path

from summary import build_summary

# What pytest 9.2 writes for five tests. One failed and then broke in teardown as well, so it is in
# the file twice and the tag says tests="6"
FIVE_TESTS = """<testsuites><testsuite errors="2" failures="2" skipped="1" tests="6" time="12.4">
<testcase classname="tests.t" name="test_ok" />
<testcase classname="tests.t" name="test_fail"><failure message="assert False" /></testcase>
<testcase classname="tests.t" name="test_fail_and_teardown"><failure message="assert False" /></testcase>
<testcase classname="tests.t" name="test_fail_and_teardown"><error message="teardown" /></testcase>
<testcase classname="tests.t" name="test_pass_and_teardown"><error message="teardown" /></testcase>
<testcase classname="tests.t" name="test_skip"><skipped message="reason" /></testcase>
</testsuite></testsuites>"""


def summary_of(tmp_path: Path, xml: str) -> str:
    """The summary of a results file with this content."""
    results = tmp_path / "junit.xml"
    results.write_text(xml, encoding="utf-8")
    return build_summary("API tests", results)


def test_a_test_that_fails_and_breaks_in_teardown_counts_once(tmp_path):
    summary = summary_of(tmp_path, FIVE_TESTS)
    assert "| 5 | 1 | 3 | 1 | 12 s |" in summary
    assert summary.count("`tests.t.test_fail_and_teardown`") == 1


def test_a_test_that_only_breaks_in_teardown_is_listed_as_failed(tmp_path):
    assert "- `tests.t.test_pass_and_teardown`" in summary_of(tmp_path, FIVE_TESTS)


def test_a_green_run_has_no_failed_list(tmp_path):
    xml = '<testsuites><testsuite time="1.6"><testcase classname="t" name="a" /></testsuite></testsuites>'
    summary = summary_of(tmp_path, xml)
    assert "| 1 | 1 | 0 | 0 | 2 s |" in summary
    assert "Failed:" not in summary


def test_a_missing_results_file_is_reported(tmp_path):
    assert "No results file" in build_summary("API tests", tmp_path / "none.xml")
