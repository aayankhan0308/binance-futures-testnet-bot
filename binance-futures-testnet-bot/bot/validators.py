"""Validation helpers for CLI inputs."""

from __future__ import annotations

import os
import re
from decimal import Decimal, InvalidOperation

from bot.exceptions import ConfigurationError, ValidationError
from bot.orders import OrderRequest, SUPPORTED_ORDER_TYPES


SYMBOL_PATTERN = re.compile(r"^[A-Z0-9]{5,20}$")
SUPPORTED_SIDES = {"BUY", "SELL"}


def validate_symbol(symbol: str) -> str:
    value = symbol.strip().upper()
    if not SYMBOL_PATTERN.fullmatch(value):
        raise ValidationError("symbol must be uppercase letters/numbers like BTCUSDT")
    return value


def validate_side(side: str) -> str:
    value = side.strip().upper()
    if value not in SUPPORTED_SIDES:
        raise ValidationError("side must be BUY or SELL")
    return value


def validate_order_type(order_type: str) -> str:
    value = order_type.strip().upper()
    if value not in SUPPORTED_ORDER_TYPES:
        raise ValidationError(f"order type must be one of: {', '.join(sorted(SUPPORTED_ORDER_TYPES))}")
    return value


def validate_decimal(name: str, raw_value: str | None) -> Decimal | None:
    if raw_value is None:
        return None
    try:
        value = Decimal(raw_value)
    except InvalidOperation as exc:
        raise ValidationError(f"{name} must be a valid decimal number") from exc
    if value <= 0:
        raise ValidationError(f"{name} must be greater than zero")
    return value


def validate_order_request(order: OrderRequest) -> OrderRequest:
    if order.order_type == "MARKET":
        if order.price is not None:
            raise ValidationError("price is not allowed for MARKET orders")
        if order.stop_price is not None:
            raise ValidationError("stop price is not allowed for MARKET orders")

    if order.order_type == "LIMIT":
        if order.price is None:
            raise ValidationError("price is required for LIMIT orders")
        if order.stop_price is not None:
            raise ValidationError("stop price is not allowed for LIMIT orders")

    if order.order_type == "STOP":
        if order.price is None:
            raise ValidationError("price is required for STOP orders")
        if order.stop_price is None:
            raise ValidationError("stop price is required for STOP orders")

    return order


def resolve_credentials(cli_api_key: str | None, cli_api_secret: str | None) -> tuple[str, str]:
    api_key = cli_api_key or os.getenv("BINANCE_API_KEY")
    api_secret = cli_api_secret or os.getenv("BINANCE_API_SECRET")

    if not api_key or not api_secret:
        raise ConfigurationError(
            "Binance credentials are required. Set BINANCE_API_KEY and BINANCE_API_SECRET or pass "
            "--api-key/--api-secret."
        )
    return api_key, api_secret
