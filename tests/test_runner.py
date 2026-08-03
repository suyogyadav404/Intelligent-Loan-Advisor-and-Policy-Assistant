import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

try:
    import pytest
except ImportError:
    pytest = None
    class _DummyFixture:
        def __call__(self, *args, **kwargs):
            def wrapper(fn):
                return fn
            return wrapper

    class _DummyMark:
        def parametrize(self, *args, **kwargs):
            def wrapper(fn):
                return fn
            return wrapper

    class _DummyPytest:
        fixture = _DummyFixture()
        mark = _DummyMark()

    pytest = _DummyPytest()

from backend.agent import LoanAdvisorAgent
from backend.tools import LoanAdvisorTools
from backend.logging_utils import log_test_result

TEST_CASES_PATH = Path(__file__).parent / "test_cases.json"


def load_test_cases():
    with open(TEST_CASES_PATH, "r", encoding="utf-8") as handle:
        return json.load(handle)


@pytest.fixture(scope="module")
def tools():
    return LoanAdvisorTools()


@pytest.fixture(scope="module")
def agent():
    return LoanAdvisorAgent()


@pytest.mark.parametrize("case", load_test_cases()["tool_tests"])
def test_tool_cases(case, tools):
    tool_name = case["tool"]
    expected_status = case["expected_status"]
    expected_keys = case["expected_keys"]

    if tool_name == "get_loan_products":
        result = tools.get_loan_products()
    elif tool_name == "policy_lookup":
        result = tools.policy_lookup(case["query"], loan_type=case.get("loan_type"))
    elif tool_name == "check_eligibility":
        result = tools.check_eligibility(
            loan_type=case["loan_type"],
            age=case.get("age"),
            annual_income=case.get("annual_income"),
            employment_type=case.get("employment_type"),
            years_employed=case.get("years_employed")
        )
    else:
        result = getattr(tools, tool_name)(case["loan_type"])

    actual = {
        "query": case.get("query"),
        "tool_name": tool_name,
        "status": result.status,
        "data_keys": sorted(list(result.data.keys())),
        "confidence": result.confidence,
    }

    passed_status = result.status == expected_status
    passed_keys = all(key in result.data for key in expected_keys)
    notes = None
    if not passed_status or not passed_keys:
        notes = "Status or output keys did not match expected values"

    log_test_result(case["name"], passed_status and passed_keys, {"status": expected_status, "expected_keys": expected_keys}, actual, notes)

    assert passed_status, f"Tool {tool_name} returned status {result.status}, expected {expected_status}"
    assert passed_keys, f"Tool {tool_name} output missing expected keys: {expected_keys}"


def run_query_test(case, agent):
    result = agent.process_query(case["query"])
    expected_status = case["expected_status"]
    expected_keys = case["expected_response_keys"]
    expected_confidence = case["expected_confidence_min"]

    actual = {
        "query": case["query"],
        "status": result.get("status"),
        "confidence": result.get("confidence"),
        "response_keys": sorted(list(result.keys())),
    }

    passed_status = result.get("status") == expected_status
    passed_keys = all(key in result for key in expected_keys)
    passed_confidence = result.get("confidence", 0.0) >= expected_confidence
    notes = None
    if not passed_status or not passed_keys or not passed_confidence:
        notes = "Query result did not meet expected status, keys, or confidence threshold"

    log_test_result(case["name"], passed_status and passed_keys and passed_confidence, {"status": expected_status, "expected_keys": expected_keys, "min_confidence": expected_confidence}, actual, notes)

    assert passed_status, f"Query '{case['query']}' returned status {result.get('status')}, expected {expected_status}"
    assert passed_keys, f"Query '{case['query']}' missing expected keys: {expected_keys}"
    assert passed_confidence, f"Query '{case['query']}' confidence {result.get('confidence')} below threshold {expected_confidence}"


@pytest.mark.parametrize("case", load_test_cases()["query_tests"])
def test_query_cases(case, agent):
    result = agent.process_query(case["query"])
    expected_status = case["expected_status"]
    expected_keys = case["expected_response_keys"]
    expected_confidence = case["expected_confidence_min"]

    actual = {
        "status": result.get("status"),
        "confidence": result.get("confidence"),
        "response_keys": sorted(list(result.keys())),
    }

    passed_status = result.get("status") == expected_status
    passed_keys = all(key in result for key in expected_keys)
    passed_confidence = result.get("confidence", 0.0) >= expected_confidence
    notes = None
    if not passed_status or not passed_keys or not passed_confidence:
        notes = "Query result did not meet expected status, keys, or confidence threshold"

    log_test_result(case["name"], passed_status and passed_keys and passed_confidence, {"status": expected_status, "expected_keys": expected_keys, "min_confidence": expected_confidence}, actual, notes)

    assert passed_status, f"Query '{case['query']}' returned status {result.get('status')}, expected {expected_status}"
    assert passed_keys, f"Query '{case['query']}' missing expected keys: {expected_keys}"
    assert passed_confidence, f"Query '{case['query']}' confidence {result.get('confidence')} below threshold {expected_confidence}"


def run_all_tests():
    cases = load_test_cases()
    tools = LoanAdvisorTools()
    agent = LoanAdvisorAgent()
    failures = 0

    print("\n=== Running tool tests ===\n")
    for case in cases["tool_tests"]:
        try:
            test_tool_cases(case, tools)
            print(f"PASS: {case['name']}")
        except AssertionError as e:
            failures += 1
            print(f"FAIL: {case['name']} - {e}")

    print("\n=== Running query tests ===\n")
    for case in cases["query_tests"]:
        try:
            run_query_test(case, agent)
            print(f"PASS: {case['name']}")
        except AssertionError as e:
            failures += 1
            print(f"FAIL: {case['name']} - {e}")

    print(f"\nTest run complete. Failures: {failures}")
    return failures


if __name__ == "__main__":
    exit(run_all_tests())
