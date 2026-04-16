"""CLI entry point for placing Binance Futures testnet orders."""

from __future__ import annotations

import argparse
import sys

from bot.client import BinanceFuturesTestnetClient
from bot.exceptions import BinanceAPIError, ConfigurationError, NetworkError, TradingBotError, ValidationError
from bot.logging_config import configure_logging, log_event
from bot.orders import OrderRequest, build_response_summary
from bot.validators import (
    resolve_credentials,
    validate_decimal,
    validate_order_request,
    validate_order_type,
    validate_side,
    validate_symbol,
)


DEFAULT_BASE_URL = "https://testnet.binancefuture.com"
DEFAULT_LOG_FILE = "logs/trading_bot.log"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Place Binance USDT-M Futures Testnet orders from the command line."
    )
    parser.add_argument("symbol", help="Trading pair symbol, e.g. BTCUSDT")
    parser.add_argument("side", help="Order side: BUY or SELL")
    parser.add_argument("order_type", help="Order type: MARKET, LIMIT, or STOP")
    parser.add_argument("quantity", help="Order quantity, e.g. 0.001")
    parser.add_argument("--price", help="Limit price. Required for LIMIT and STOP orders.")
    parser.add_argument("--stop-price", help="Trigger price. Required for STOP orders.")
    parser.add_argument("--api-key", help="Binance testnet API key. Defaults to BINANCE_API_KEY.")
    parser.add_argument("--api-secret", help="Binance testnet API secret. Defaults to BINANCE_API_SECRET.")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL, help=f"Binance base URL. Defaults to {DEFAULT_BASE_URL}")
    parser.add_argument("--timeout", type=float, default=15.0, help="HTTP timeout in seconds. Defaults to 15.")
    parser.add_argument("--log-file", default=DEFAULT_LOG_FILE, help=f"Log file path. Defaults to {DEFAULT_LOG_FILE}")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate and print the request without sending it to Binance.",
    )
    return parser


def print_request_summary(order: OrderRequest, base_url: str, log_file: str) -> None:
    print("Order Request Summary")
    print(f"  symbol: {order.symbol}")
    print(f"  side: {order.side}")
    print(f"  order_type: {order.order_type}")
    print(f"  quantity: {order.quantity}")
    if order.price is not None:
        print(f"  price: {order.price}")
    if order.stop_price is not None:
        print(f"  stop_price: {order.stop_price}")
    print(f"  base_url: {base_url}")
    print(f"  log_file: {log_file}")


def print_response_summary(summary: dict[str, str]) -> None:
    print("\nOrder Response Details")
    for key in ("orderId", "status", "executedQty", "avgPrice"):
        if key in summary:
            print(f"  {key}: {summary[key]}")


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    logger = configure_logging(args.log_file)

    try:
        quantity = validate_decimal("quantity", args.quantity)
        if quantity is None:
            raise ValidationError("quantity is required")

        order = OrderRequest(
            symbol=validate_symbol(args.symbol),
            side=validate_side(args.side),
            order_type=validate_order_type(args.order_type),
            quantity=quantity,
            price=validate_decimal("price", args.price),
            stop_price=validate_decimal("stop price", args.stop_price),
        )
        validate_order_request(order)

        print_request_summary(order, args.base_url, args.log_file)
        log_event(logger, "validated_order_request", order=order.to_api_params(), dry_run=args.dry_run)

        if args.dry_run:
            print("\nSuccess: request validated in dry-run mode. No order was sent.")
            return 0

        api_key, api_secret = resolve_credentials(args.api_key, args.api_secret)
        client = BinanceFuturesTestnetClient(
            api_key=api_key,
            api_secret=api_secret,
            base_url=args.base_url,
            timeout=args.timeout,
            logger=logger,
        )
        try:
            response = client.create_order(order.to_api_params())
        finally:
            client.close()

        summary = build_response_summary(response)
        print_response_summary(summary)
        print("\nSuccess: order placed on Binance Futures Testnet.")
        return 0

    except (ValidationError, ConfigurationError) as exc:
        log_event(logger, "validation_or_configuration_error", error=str(exc))
        print(f"\nFailure: {exc}", file=sys.stderr)
        return 2
    except (BinanceAPIError, NetworkError) as exc:
        log_event(logger, "api_or_network_error", error=str(exc))
        print(f"\nFailure: {exc}", file=sys.stderr)
        return 1
    except TradingBotError as exc:
        log_event(logger, "trading_bot_error", error=str(exc))
        print(f"\nFailure: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:  # pragma: no cover
        log_event(logger, "unexpected_error", error=str(exc), error_type=type(exc).__name__)
        print(f"\nFailure: unexpected error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
