"""Low-level Binance Futures testnet REST client."""

from __future__ import annotations

import hashlib
import hmac
import json
import time
from typing import Any
from urllib.parse import urlencode

import httpx

from bot.exceptions import BinanceAPIError, NetworkError
from bot.logging_config import log_event


class BinanceFuturesTestnetClient:
    """Minimal signed REST client for Binance USDT-M Futures testnet."""

    def __init__(
        self,
        api_key: str,
        api_secret: str,
        base_url: str,
        timeout: float,
        logger,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url.rstrip("/")
        self.logger = logger
        self._client = httpx.Client(base_url=self.base_url, timeout=timeout, transport=transport)

    def close(self) -> None:
        self._client.close()

    def create_order(self, params: dict[str, str]) -> dict[str, Any]:
        payload = {
            **params,
            "recvWindow": "5000",
            "timestamp": str(int(time.time() * 1000)),
            "newOrderRespType": "RESULT",
        }
        payload["signature"] = self._sign(payload)

        safe_payload = {key: value for key, value in payload.items() if key != "signature"}
        log_event(
            self.logger,
            "api_request",
            method="POST",
            endpoint="/fapi/v1/order",
            base_url=self.base_url,
            params=safe_payload,
        )

        try:
            response = self._client.post(
                "/fapi/v1/order",
                data=payload,
                headers={"X-MBX-APIKEY": self.api_key},
            )
        except httpx.RequestError as exc:
            log_event(self.logger, "network_error", error=str(exc))
            raise NetworkError(f"network failure while calling Binance: {exc}") from exc

        response_body = self._parse_response_body(response)
        log_event(
            self.logger,
            "api_response",
            status_code=response.status_code,
            body=response_body,
        )

        if response.is_error:
            message = response_body.get("msg", response.text) if isinstance(response_body, dict) else response.text
            error_code = response_body.get("code") if isinstance(response_body, dict) else None
            raise BinanceAPIError(
                f"Binance API error ({response.status_code}): {message}",
                status_code=response.status_code,
                error_code=error_code,
            )

        if not isinstance(response_body, dict):
            raise BinanceAPIError(
                "Binance API returned a non-JSON success response",
                status_code=response.status_code,
            )

        return response_body

    def _sign(self, payload: dict[str, str]) -> str:
        query_string = urlencode(payload)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        return signature

    @staticmethod
    def _parse_response_body(response: httpx.Response) -> dict[str, Any] | str:
        try:
            return response.json()
        except json.JSONDecodeError:
            return response.text
