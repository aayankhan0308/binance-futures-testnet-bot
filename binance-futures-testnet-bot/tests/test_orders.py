from decimal import Decimal
import unittest

from bot.orders import OrderRequest, build_response_summary


class OrderTests(unittest.TestCase):
    def test_limit_order_payload_contains_price_and_tif(self) -> None:
        order = OrderRequest(
            symbol="BTCUSDT",
            side="BUY",
            order_type="LIMIT",
            quantity=Decimal("0.0100"),
            price=Decimal("62000.00"),
        )

        self.assertEqual(
            order.to_api_params(),
            {
                "symbol": "BTCUSDT",
                "side": "BUY",
                "type": "LIMIT",
                "quantity": "0.01",
                "timeInForce": "GTC",
                "price": "62000",
            },
        )

    def test_response_summary_calculates_avg_price_when_missing(self) -> None:
        summary = build_response_summary(
            {
                "orderId": 12345,
                "status": "FILLED",
                "executedQty": "0.010",
                "cumQuote": "620.50",
                "avgPrice": "0.00",
            }
        )

        self.assertEqual(summary["orderId"], "12345")
        self.assertEqual(summary["status"], "FILLED")
        self.assertEqual(summary["executedQty"], "0.010")
        self.assertEqual(summary["avgPrice"], "62050")


if __name__ == "__main__":
    unittest.main()
