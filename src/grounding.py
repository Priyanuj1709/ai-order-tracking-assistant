import calendar
import re
from datetime import date

ORDER_NUMBER = re.compile(r"\b\d{5}\b")

_MONTH_NAMES = {name.lower(): i for i, name in enumerate(calendar.month_name) if name}
_MONTH_NAMES.update({name.lower(): i for i, name in enumerate(calendar.month_abbr) if name})
_MONTH = "(" + "|".join(sorted(_MONTH_NAMES, key=len, reverse=True)) + r")\b"

DATE_PATTERNS = [
    re.compile(r"\b\d{4}-(\d{2})-(\d{2})\b"),
    re.compile(_MONTH + r"\.?\s+(\d{1,2})(?:st|nd|rd|th)?\b", re.IGNORECASE),
    re.compile(r"\b(\d{1,2})(?:st|nd|rd|th)?\s+(?:of\s+)?" + _MONTH, re.IGNORECASE),
]

STATUS_PATTERNS = {
    "processing":       r"\bprocess(?:ing|ed)\b|being prepared",
    "shipped":          r"\bshipped\b|\bdispatched\b",
    "out_for_delivery": r"out[ _]for[ _]delivery",
    "delivered":        r"\b(?:has been|was|been) delivered\b",
    "cancelled":        r"\bcancel{1,2}ed\b",
}

UNSUPPORTED_CLAIMS = {
    r"\b(?:shipped|dispatched|sent|posted)\s+(?:on|at)\b": "claims a shipping date (our data has none)",
    r"\btracking (?:number|link|code)\b": "mentions a tracking number (our data has none)",
    r"\b(?:courier|royal mail|dpd|evri|ups|fedex|dhl)\b": "mentions a courier (our data has none)",
}

STATUS_TEXT = {
    "processing": "is being prepared",
    "shipped": "has been shipped",
    "out_for_delivery": "is out for delivery",
    "delivered": "has been delivered",
    "cancelled": "has been cancelled",
}


def dates_in(text: str) -> set[tuple[int, int]]:
    found = set()
    for match in DATE_PATTERNS[0].finditer(text):
        found.add((int(match.group(1)), int(match.group(2))))
    for match in DATE_PATTERNS[1].finditer(text):
        found.add((_MONTH_NAMES[match.group(1).lower()], int(match.group(2))))
    for match in DATE_PATTERNS[2].finditer(text):
        found.add((_MONTH_NAMES[match.group(2).lower()], int(match.group(1))))
    return found


def order_dates(order: dict) -> set[tuple[int, int]]:
    result = set()
    for key in ("estimated_delivery", "delivered_on"):
        if order.get(key):
            d = date.fromisoformat(order[key])
            result.add((d.month, d.day))
    return result


def check_reply(reply: str, results: list[dict]) -> list[str]:
    problems = []
    found_orders = [r["order"] for r in results if r.get("ok")]
    known_ids = {o["order_id"] for o in found_orders} | {r["order_id"] for r in results if "order_id" in r}
    allowed_dates = set().union(*(order_dates(o) for o in found_orders)) if found_orders else set()

    for number in ORDER_NUMBER.findall(reply):
        if number not in known_ids:
            problems.append(f"mentions order {number}, which was not looked up")

    for month, day in dates_in(reply) - allowed_dates:
        problems.append(f"mentions a date ({day} {calendar.month_name[month]}) not in the order data")

    for pattern, problem in UNSUPPORTED_CLAIMS.items():
        if re.search(pattern, reply, re.IGNORECASE):
            problems.append(problem)

    real_statuses = {o["status"] for o in found_orders}
    if len(found_orders) <= 1:
        for status, pattern in STATUS_PATTERNS.items():
            if status not in real_statuses and re.search(pattern, reply, re.IGNORECASE):
                problems.append(f"claims status '{status}', which is not the real status")

    for order in found_orders:
        if order["order_id"] not in reply:
            problems.append(f"does not mention order {order['order_id']}")
        elif order_dates(order) and not (order_dates(order) & dates_in(reply)):
            problems.append(f"does not give the date for order {order['order_id']}")

    return problems


def nice_date(iso: str) -> str:
    d = date.fromisoformat(iso)
    return f"{d.day} {calendar.month_name[d.month]} {d.year}"


def template_reply(results: list[dict]) -> str:
    sentences = []
    for r in results:
        if r.get("ok"):
            o = r["order"]
            text = f"Order {o['order_id']} ({', '.join(o['items'])}) {STATUS_TEXT[o['status']]}."
            if o.get("estimated_delivery"):
                text += f" Estimated delivery: {nice_date(o['estimated_delivery'])}."
            if o.get("delivered_on"):
                text += f" It was delivered on {nice_date(o['delivered_on'])}."
            sentences.append(text)
        elif r.get("error_type") == "order_not_found":
            sentences.append(f"I couldn't find an order with the number {r['order_id']}. "
                             "Please check the number and try again.")
        elif r.get("error_type") in ("invalid_order_id", "bad_arguments"):
            sentences.append("Sorry, I couldn't look that up. Order numbers have exactly 5 digits.")
    if not sentences:
        return "I can help you track an order. Could you please give me your 5-digit order number?"
    return " ".join(sentences)


if __name__ == "__main__":
    order_12345 = {"ok": True, "order": {"order_id": "12345", "status": "shipped",
                                         "items": ["Wireless headphones"],
                                         "estimated_delivery": "2026-12-04", "delivered_on": None}}
    examples = [
        "Your order 12345 was shipped on 2026-12-04 and is expected to be delivered on that date.",
        "Your order 12345 has been shipped and should arrive on 4th December.",
        "Your order 12345 is out for delivery and arrives Dec 5.",
    ]
    for reply in examples:
        problems = check_reply(reply, [order_12345])
        print(f"\nReply:    {reply}")
        print(f"Problems: {problems or 'none - grounded'}")
        if problems:
            print(f"Template: {template_reply([order_12345])}")