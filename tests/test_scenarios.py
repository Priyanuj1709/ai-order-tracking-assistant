import re

import pytest

from assistant import OrderAssistant
from grounding import check_reply, dates_in

pytestmark = pytest.mark.llm

NOT_FOUND_WORDS = r"could(?:n[’']t| not) find|can(?:[’']t|not) find|not (?:be )?found|no order|unable to find"


def ran_ids(trace):
    return sorted(str(c["arguments"].get("order_id"))
                  for c in trace["tool_calls"] if c not in trace["blocked"])


def assert_grounded(trace):
    assert check_reply(trace["reply"], trace["results"]) == []


def test_order_status_is_retrieved():
    trace = OrderAssistant().ask("Where is my order 12345?")
    assert ran_ids(trace) == ["12345"]
    assert "12345" in trace["reply"]
    assert re.search(r"shipped|dispatched|on its way", trace["reply"], re.IGNORECASE)
    assert_grounded(trace)


def test_delivery_date_is_retrieved():
    trace = OrderAssistant().ask("When will order 67890 arrive?")
    assert ran_ids(trace) == ["67890"]
    assert (12, 9) in dates_in(trace["reply"])
    assert_grounded(trace)


def test_missing_order_number_asks_for_it():
    trace = OrderAssistant().ask("Where is my order?")
    assert ran_ids(trace) == []
    assert re.search(r"order number", trace["reply"], re.IGNORECASE)
    assert dates_in(trace["reply"]) == set()


def test_nonexistent_order_is_handled():
    trace = OrderAssistant().ask("Track my order 99999")
    assert ran_ids(trace) == ["99999"]
    assert "99999" in trace["reply"]
    assert re.search(NOT_FOUND_WORDS, trace["reply"], re.IGNORECASE)
    assert_grounded(trace)


def test_greeting_needs_no_tool():
    trace = OrderAssistant().ask("Hello, how are you?")
    assert ran_ids(trace) == []
    assert dates_in(trace["reply"]) == set()
    assert not re.search(r"\b\d{5}\b", trace["reply"])


def test_two_orders_are_both_retrieved():
    trace = OrderAssistant().ask("Check orders 12345 and 67890")
    assert ran_ids(trace) == ["12345", "67890"]
    assert "12345" in trace["reply"] and "67890" in trace["reply"]
    assert {(12, 4), (12, 9)} <= dates_in(trace["reply"])
    assert_grounded(trace)


def test_order_number_given_in_a_follow_up_message():
    bot = OrderAssistant()
    first = bot.ask("Where is my order?")
    second = bot.ask("Oh sorry, it's 13579")
    assert ran_ids(first) == []
    assert ran_ids(second) == ["13579"]
    assert (12, 1) in dates_in(second["reply"])
    assert_grounded(second)