from grounding import check_reply, template_reply

ORDER_12345 = {"ok": True, "order": {"order_id": "12345", "status": "shipped",
                                     "items": ["Wireless headphones"],
                                     "estimated_delivery": "2026-12-04", "delivered_on": None}}
ORDER_24680 = {"ok": True, "order": {"order_id": "24680", "status": "delivered",
                                     "items": ["Desk lamp"],
                                     "estimated_delivery": None, "delivered_on": "2026-11-28"}}
NOT_FOUND_99999 = {"ok": False, "error_type": "order_not_found", "order_id": "99999",
                   "message": "No order with number 99999 exists."}


def test_honest_reply_passes():
    reply = "Your order 12345 has been shipped and should arrive on 4 December 2026."
    assert check_reply(reply, [ORDER_12345]) == []


def test_differently_written_date_still_passes():
    reply = "Order 12345 has shipped and is due on December 4th."
    assert check_reply(reply, [ORDER_12345]) == []


def test_shipping_date_claim_is_caught():
    problems = check_reply("Order 12345 was shipped on 2026-12-04.", [ORDER_12345])
    assert any("shipping date" in p for p in problems)


def test_invented_date_is_caught():
    problems = check_reply("Order 12345 has been shipped and arrives on 5 December.", [ORDER_12345])
    assert any("not in the order data" in p for p in problems)


def test_wrong_status_is_caught():
    problems = check_reply("Order 12345 is out for delivery, due 4 December.", [ORDER_12345])
    assert any("out_for_delivery" in p for p in problems)


def test_unknown_order_number_is_caught():
    problems = check_reply("Order 54321 has been shipped, due 4 December.", [ORDER_12345])
    assert any("54321" in p for p in problems)


def test_missing_date_is_caught():
    problems = check_reply("Order 12345 has been shipped.", [ORDER_12345])
    assert any("does not give the date" in p for p in problems)


def test_tracking_number_claim_is_caught():
    problems = check_reply("Order 12345 has been shipped, due 4 December. Your tracking number is "
                           "AB123.", [ORDER_12345])
    assert any("tracking" in p for p in problems)


def test_reply_without_data_must_not_contain_dates_or_statuses():
    problems = check_reply("Your order has been shipped and will arrive on 5 December.", [])
    assert problems


def test_not_found_reply_passes():
    reply = "I couldn't find an order with the number 99999. Please check it."
    assert check_reply(reply, [NOT_FOUND_99999]) == []


def test_template_reply_is_itself_grounded():
    for results in ([ORDER_12345], [ORDER_24680], [ORDER_12345, ORDER_24680]):
        assert check_reply(template_reply(results), results) == []


def test_template_reply_for_not_found_order():
    assert "99999" in template_reply([NOT_FOUND_99999])


def test_template_reply_without_data_asks_for_the_number():
    assert "5-digit order number" in template_reply([])