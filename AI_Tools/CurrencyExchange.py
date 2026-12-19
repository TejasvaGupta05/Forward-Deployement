import json
from typing import Any

import httpx


class CurrencyExchange:
    definition = {
        "type": "function",
        "name": "currency_exchange",
        "description": "Convert an amount between currencies using the latest available exchange rate.",
        "parameters": {
            "type": "object",
            "properties": {
                "amount": {"type": "number"},
                "from_currency": {"type": "string"},
                "to_currency": {"type": "string"},
            },
            "required": ["amount", "from_currency", "to_currency"],
            "additionalProperties": False,
        },
        "strict": True,
    }

    def execute(self, arguments: str | dict[str, Any]) -> dict[str, Any]:
        args = json.loads(arguments) if isinstance(arguments, str) else arguments
        amount = args.get("amount")
        from_currency = args.get("from_currency")
        to_currency = args.get("to_currency")
        if (
            not isinstance(amount, (int, float))
            or isinstance(amount, bool)
            or not isinstance(from_currency, str)
            or not isinstance(to_currency, str)
        ):
            raise ValueError("Provide a numeric amount and valid currency codes.")

        from_currency = from_currency.strip().upper()
        to_currency = to_currency.strip().upper()
        if len(from_currency) != 3 or not from_currency.isascii() or not from_currency.isalpha():
            raise ValueError("Currency codes must be three letters.")
        if len(to_currency) != 3 or not to_currency.isascii() or not to_currency.isalpha():
            raise ValueError("Currency codes must be three letters.")

        if from_currency == to_currency:
            rate = 1.0
        else:
            response = httpx.get(
                "https://api.frankfurter.dev/v1/latest",
                params={"base": from_currency, "symbols": to_currency},
                timeout=10,
            )
            response.raise_for_status()
            rate = response.json().get("rates", {}).get(to_currency)
            if not isinstance(rate, (int, float)):
                raise ValueError(f"No exchange rate available for {from_currency}/{to_currency}.")

        return {
            "amount": amount,
            "from": from_currency,
            "to": to_currency,
            "rate": rate,
            "converted_amount": amount * rate,
        }
