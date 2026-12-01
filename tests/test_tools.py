import pytest

from tools import execute_tool_call, get_order_status


def test_existing_order_is_found():
    result = get_order_status("12345")
    assert result["ok"] is True
    assert result["order"]["status"] == "shipped"
    assert result["order"]["estimated_delivery"] == "2026-12-04"


def test_nonexistent_order_returns_not_found():
    result = get_order_status("99999")
    assert result["ok"] is False
    assert result["error_type"] == "order_not_found"
    assert result["order_id"] == "99999"


@pytest.mark.parametrize("messy_id", [" 12345 ", "#12345", 12345])
def test_harmless_variations_are_cleaned_up(messy_id):
    result = get_order_status(messy_id)
    assert result["ok"] is True
    assert result["order"]["order_id"] == "12345"


@pytest.mark.parametrize("bad_id", ["ABC12", "1234", "123456", "null", "", None, "12 345"])
def test_invalid_order_ids_are_rejected(bad_id):
    result = get_order_status(bad_id)
    assert result["ok"] is False
    assert result["error_type"] == "invalid_order_id"


def test_wrong_argument_name_does_not_crash():
    result = execute_tool_call("get_order_status", {"order": "12345"})
    assert result["error_type"] == "bad_arguments"


def test_missing_argument_does_not_crash():
    result = execute_tool_call("get_order_status", {})
    assert result["error_type"] == "bad_arguments"


def test_unknown_tool_is_refused():
    result = execute_tool_call("delete_all_orders", {})
    assert result["error_type"] == "unknown_tool"