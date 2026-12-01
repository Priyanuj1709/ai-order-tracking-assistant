
import json

from pydantic import BaseModel, Field, ValidationError, field_validator

from orders_db import find_order



class OrderLookupArgs(BaseModel):
    order_id: str = Field(pattern=r"^\d{5}$")
    @field_validator("order_id", mode="before")
    @classmethod
    def clean_order_id(cls, value):
        if isinstance(value, int):          
            value = str(value)
        if isinstance(value, str):          
            value = value.strip().lstrip("#")
        return value                       



def get_order_status(order_id) -> dict:
    try:
        args = OrderLookupArgs(order_id=order_id)
    except ValidationError:
        return {"ok": False, "error_type": "invalid_order_id",
                "message": f"'{order_id}' is not a valid order number. "
                           "Order numbers have exactly 5 digits."}

    order = find_order(args.order_id)
    if order is None:
        return {"ok": False, "error_type": "order_not_found", "order_id": args.order_id,
                "message": f"No order with number {args.order_id} exists."}
    return {"ok": True, "order": order.model_dump(mode="json")}


GET_ORDER_STATUS_SCHEMA = {
    "type": "function",
    "function": {
        "name": "get_order_status",
        "description": (
            "Look up the current status and estimated delivery date of ONE customer order. "
            "Only use this when the customer has given an order number. "
            "If the customer mentions several order numbers, call it once for each number."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "order_id": {"type": "string",
                             "description": "The 5-digit order number, for example '12345'."}
            },
            "required": ["order_id"],
        },
    },
}
TOOL_SCHEMAS = [GET_ORDER_STATUS_SCHEMA]



AVAILABLE_TOOLS = {"get_order_status": get_order_status}


def execute_tool_call(name: str, arguments: dict) -> dict:
    
    if name not in AVAILABLE_TOOLS:
        return {"ok": False, "error_type": "unknown_tool",
                "message": f"There is no tool called '{name}'."}
    try:
        
        return AVAILABLE_TOOLS[name](**arguments)
    except TypeError:
        
        return {"ok": False, "error_type": "bad_arguments",
                "message": f"Wrong arguments for {name}: {arguments}"}



if __name__ == "__main__":
    simulated_requests = [
        ("get_order_status", {"order_id": "12345"}),     
        ("get_order_status", {"order_id": " #67890 "}),  
        ("get_order_status", {"order_id": 13579}),        
        ("get_order_status", {"order_id": "99999"}),      
        ("get_order_status", {"order_id": "ABC12"}),      
        ("get_order_status", {"order": "12345"}),         
        ("delete_all_orders", {}),  ]                      
    for name, arguments in simulated_requests:
        print(f">>> {name}({arguments})")
        print(json.dumps(execute_tool_call(name, arguments), indent=2), "\n")