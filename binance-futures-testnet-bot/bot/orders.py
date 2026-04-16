"""Order models and formatting helpers."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from typing import Any


SUPPORTED_ORDER_TYPES = {"MARKET", "LIMIT", "STOP"}


def decimal_to_str(value: Decimal) -> str:
    """Render decimals without scientific notation or trailing zeros."""
    normalized = value.normalize()
    text = format(normalized, "f")
    return text.rstrip("0").rstrip(".") if "." in text else text


@dataclass(frozen=True)
class OrderRequest:
    symbol: str
    side: str
    order_type: str
    quantity: Decimal
    price: Decimal | None = None
    stop_price: Decimal | None = None
    time_in_force: str = "GTC"

    def to_api_params(self) -> dict[str, str]:
        params = {
            "symbol": self.symbol,
            "side": self.side,
            "type": self.order_type,
            "quantity": decimal_to_str(self.quantity),
        }
        if self.order_type in {"LIMIT", "STOP"}:
            params["timeInForce"] = self.time_in_force
        if self.price is not None:
            params["price"] = decimal_to_str(self.price)
        if self.stop_price is not None:
            params["stopPrice"] = decimal_to_str(self.stop_price)
        return params


def extract_avg_price(response: dict[str, Any]) -> str | None:
    avg_price = response.get("avgPrice")
    if avg_price not in (None, "", "0", "0.0", "0.00"):
        return str(avg_price)

    try:
        executed_qty = Decimal(str(response.get("executedQty", "0")))
        cum_quote = Decimal(str(response.get("cumQuote", "0")))
    except InvalidOperation:
        return None

    if executed_qty > 0 and cum_quote > 0:
        return decimal_to_str(cum_quote / executed_qty)
    return None


def build_response_summary(response: dict[str, Any]) -> dict[str, str]:
    summary = {
        "orderId": str(response.get("orderId", "N/A")),
        "status": str(response.get("status", "UNKNOWN")),
        "executedQty": str(response.get("executedQty", "0")),
    }
    avg_price = extract_avg_price(response)
    if avg_price is not None:
        summary["avgPrice"] = avg_price
    return summary
