from agent.environment import NOT_FOUND, list_status_class, lookup_http_status


def test_existing_status():
    assert lookup_http_status("404").startswith("404:")


def test_code_is_normalized():
    assert lookup_http_status(" HTTP 401 Unauthorized ").startswith("401:")


def test_unknown_status():
    assert lookup_http_status("429").startswith(NOT_FOUND)


def test_list_status_class():
    result = list_status_class("4xx")
    assert result.startswith("4xx")
    assert "401 Unauthorized" in result and "403 Forbidden" in result
    assert "200 OK" not in result


def test_list_status_class_without_codes():
    # 1xx існує в RFC 9110, але в довіднику перевірених кодів цього класу немає
    assert list_status_class("1xx").startswith(NOT_FOUND)


def test_list_status_class_unknown():
    assert list_status_class("9xx").startswith(NOT_FOUND)
