"""Mock order database. """

from datetime import date
from typing import Literal
from pydantic import BaseModel, Field, ValidationError

class Order(BaseModel):
    order_id: str = Field(pattern=r"^\d{5}$")
    status: Literal["processing", "shipped", "out_for_delivery", "delivered", "cancelled"]
    items: list[str]
    estimated_delivery: date | None = None 
    delivered_on: date | None = None

RAW_ORDERS = [
    {"order_id": "12345", "status": "shipped", "items": ["Wireless headphones"],
     "estimated_delivery": "2026-12-04"},
    {"order_id": "67890", "status": "processing", "items": ["Kettle", "Toaster"],
     "estimated_delivery": "2026-12-09"},
    {"order_id": "13579", "status": "out_for_delivery", "items": ["Winter coat"],
     "estimated_delivery": "2026-12-01"},
    {"order_id": "24680", "status": "delivered", "items": ["Desk lamp"],
     "delivered_on": "2026-11-28"},
    {"order_id": "11111", "status": "cancelled", "items": ["Running trainers"]},
]

ORDERS: dict[str, Order] = {}
for raw in RAW_ORDERS:
    order = Order(**raw)         
    ORDERS[order.order_id] = order

def find_order(order_id: str) -> Order | None:
    return ORDERS.get(order_id)

if __name__ == "__main__":
    print(f"Loaded {len(ORDERS)} orders: {list(ORDERS)}\n")

    print("Look up 12345:", find_order("12345"))
    print("Look up 99999:", find_order("99999"), "\n")

   
    print("As a dictionary:", find_order("67890").model_dump(), "\n")

    
    bad_examples = [
        {"order_id": "12A45", "status": "shipped", "items": []},      # letter in the ID
        {"order_id": "12345", "status": "lost", "items": []},         # status not allowed
        {"order_id": "12345", "status": "shipped", "items": [],
         "estimated_delivery": "next week"},                          # not a real date
    ]
    for bad in bad_examples:
        try:
            Order(**bad)
            print("Accepted (unexpected!):", bad)
        except ValidationError as error:
            first = error.errors()[0]
            print(f"Rejected {bad['order_id']!r}: field '{first['loc'][0]}' -> {first['msg']}")