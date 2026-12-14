import pytest

from agent.errors import DecisionError
from agent.validator import validate_decision


def test_valid_lookup():
    validate_decision({"action": "lookup_http_status", "arguments": {"code": "404"}})


def test_valid_list_status_class():
    validate_decision({"action": "list_status_class", "arguments": {"status_class": "4xx"}})


@pytest.mark.parametrize("decision", [
    {"action": "delete_files", "arguments": {}},                  # дії немає у whitelist
    {"action": "lookup_http_status", "arguments": {}},            # бракує аргументу
    {"action": "lookup_http_status", "arguments": {"code": 404}},  # хибний тип: число, не рядок
    {"action": "lookup_http_status", "arguments": {"code": "  "}},  # порожній рядок
    {"action": "finish"},                                         # немає arguments
    {"action": "list_status_class", "arguments": {"code": "4xx"}},  # не той аргумент
])
def test_invalid_decisions(decision):
    with pytest.raises(DecisionError):
        validate_decision(decision)
