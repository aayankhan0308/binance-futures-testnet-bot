from decimal import Decimal
import unittest

from bot.exceptions import ConfigurationError, ValidationError
from bot.orders import OrderRequest
from bot.validators import (
    resolve_credentials,
    validate_decimal,
    validate_order_request,
    validate_order_type,
    validate_side,
    validate_symbol,
)


class ValidatorTests(unittest.TestCase):
    def test_symbol_is_normalized(self) -> None:
        self.assertEqual(validate_symbol("btcusdt"), "BTCUSDT")

    def test_invalid_side_raises(self) -> None:
        with self.assertRaises(ValidationError):
            validate_side("hold")

    def test_invalid_order_type_raises(self) -> None:
        with self.assertRaises(ValidationError):
            validate_order_type("oco")

    def test_decimal_validation_rejects_zero(self) -> None:
        with self.assertRaises(ValidationError):
            validate_decimal("quantity", "0")

    def test_limit_order_requires_price(self) -> None:
        order = OrderRequest(
            symbol="BTCUSDT",
            side="BUY",
            order_type="LIMIT",
            quantity=Decimal("0.01"),
        )
        with self.assertRaises(ValidationError):
            validate_order_request(order)

    def test_stop_order_requires_stop_price(self) -> None:
        order = OrderRequest(
            symbol="BTCUSDT",
            side="BUY",
            order_type="STOP",
            quantity=Decimal("0.01"),
            price=Decimal("60000"),
        )
        with self.assertRaises(ValidationError):
            validate_order_request(order)

    def test_credentials_require_both_values(self) -> None:
        with self.assertRaises(ConfigurationError):
            resolve_credentials(None, None)


if __name__ == "__main__":
    unittest.main()
