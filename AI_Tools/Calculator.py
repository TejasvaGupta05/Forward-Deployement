import json
from typing import Any

class CalTool:
    definition = {
        "type": "function",
        "name": "cal",
        "description": "Calculate basic arithmetic.",
        "parameters": {
            "type": "object",
            "properties": {
                "op": {"type": "string", "enum": ["add", "subtract", "multiply", "divide"]},
                "a": {"type": "number"},
                "b": {"type": "number"},
            },
            "required": ["op", "a", "b"],
            "additionalProperties": False,
        },
        "strict": True,
    }

    def execute(self, arguments: str | dict[str, Any]) -> int | float:
        args = json.loads(arguments) if isinstance(arguments, str) else arguments
        return self.cal(args["op"], args["a"], args["b"])

    def cal(self, op: str, a: int | float, b: int | float) -> int | float:
        if not isinstance(op, str):
            raise TypeError("Operation must be a string.")
        if not isinstance(a, (int, float)) or not isinstance(b, (int, float)):
            raise TypeError("Operands must be integers or floats.")

        print("CALCULATOR CALLED")
        operation = op.strip().lower()
        if operation in ("add", "+"):
            return a + b
        if operation in ("subtract", "sub", "-"):
            return a - b
        if operation in ("multiply", "mul", "*", "x"):
            return a * b
        if operation in ("divide", "div", "/"):
            if b == 0:
                raise ZeroDivisionError("Cannot divide by zero.")
            return a / b
        raise ValueError(f"Unsupported operation: {op}")
