"""Custom exceptions used by the trading bot."""


class TradingBotError(Exception):
    """Base exception for the application."""


class ConfigurationError(TradingBotError):
    """Raised when required configuration is missing or invalid."""


class ValidationError(TradingBotError):
    """Raised when CLI input fails validation."""


class NetworkError(TradingBotError):
    """Raised when the Binance API cannot be reached."""


class BinanceAPIError(TradingBotError):
    """Raised when Binance returns an error response."""

    def __init__(self, message: str, status_code: int | None = None, error_code: int | None = None):
        super().__init__(message)
        self.status_code = status_code
        self.error_code = error_code
