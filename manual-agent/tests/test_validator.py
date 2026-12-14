import pytest

from agent.errors import DecisionError
from agent.validator import validate_decision


def test_valid_lookup():
    validate_decision({"action": "lookup_http_status", "arguments": {"code": "404"}})


@pytest.mark.parametrize("decision", [
    {"action": "delete_files", "arguments": {}},                  # дії немає у whitelist
    {"action": "lookup_http_status", "arguments": {}},            # бракує аргументу
    {"action": "lookup_http_status", "arguments": {"code": 404}},  # хибний тип: число, не рядок
    {"action": "lookup_http_status", "arguments": {"code": "  "}},  # порожній рядок
    {"action": "finish"},                                         # немає arguments
])
def test_invalid_decisions(decision):
    with pytest.raises(DecisionError):
        validate_decision(decision)
