from agent.environment import NOT_FOUND, lookup_http_status


def test_existing_status():
    assert lookup_http_status("404").startswith("404:")


def test_code_is_normalized():
    assert lookup_http_status(" HTTP 401 Unauthorized ").startswith("401:")


def test_unknown_status():
    assert lookup_http_status("429").startswith(NOT_FOUND)
