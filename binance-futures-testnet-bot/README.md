# Binance Futures Testnet Trading Bot

Small Python CLI application for placing `MARKET`, `LIMIT`, and bonus `STOP` orders on the Binance USDT-M Futures Testnet using signed REST requests.

## Features

- Places `MARKET` and `LIMIT` orders on Binance Futures Testnet
- Supports both `BUY` and `SELL`
- Bonus: supports `STOP` (stop-limit) orders
- Validates CLI input before sending requests
- Separates CLI, validation, order modeling, and API client logic
- Logs validated requests, API responses, and errors to a log file
- Handles invalid input, configuration issues, API failures, and network errors

## Project Structure

```text
binance-futures-testnet-bot/
  bot/
    __init__.py
    client.py
    exceptions.py
    logging_config.py
    orders.py
    validators.py
  logs/
    sample_limit_order.log
    sample_market_order.log
  tests/
    test_orders.py
    test_validators.py
  cli.py
  README.md
  requirements.txt
```

## Setup

1. Install Python 3.10+.
2. Create and activate a virtual environment.
3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Create Binance Futures Testnet API credentials at `https://testnet.binancefuture.com`.
5. Copy `.env.example` if you want a local reference for the variable names.
6. Export credentials:

```bash
export BINANCE_API_KEY="your_key"
export BINANCE_API_SECRET="your_secret"
```

Windows PowerShell:

```powershell
$env:BINANCE_API_KEY="your_key"
$env:BINANCE_API_SECRET="your_secret"
```

## How To Run

### Market order

```bash
python cli.py BTCUSDT BUY MARKET 0.001
```

### Limit order

```bash
python cli.py BTCUSDT SELL LIMIT 0.001 --price 70000
```

### Bonus stop-limit order

```bash
python cli.py BTCUSDT BUY STOP 0.001 --price 65000 --stop-price 65100
```

### Dry-run validation without sending an order

```bash
python cli.py BTCUSDT BUY LIMIT 0.001 --price 65000 --dry-run
```

### Custom log file

```bash
python cli.py BTCUSDT BUY MARKET 0.001 --log-file logs/market_run.log
```

## Example Output

```text
Order Request Summary
  symbol: BTCUSDT
  side: BUY
  order_type: MARKET
  quantity: 0.001
  base_url: https://testnet.binancefuture.com
  log_file: logs/trading_bot.log

Order Response Details
  orderId: 341234567
  status: FILLED
  executedQty: 0.001
  avgPrice: 64250.5

Success: order placed on Binance Futures Testnet.
```

## Running Tests

```bash
python -m unittest discover -s tests
```

## Logging

- Default log path: `logs/trading_bot.log`
- Included sample logs:
  - `logs/sample_market_order.log`
  - `logs/sample_limit_order.log`
- Each run records:
  - validated request parameters
  - outbound API request metadata
  - inbound API response payload
  - errors when validation or the API call fails

## Assumptions

- The account is already enabled for Binance USDT-M Futures Testnet.
- The user provides valid symbol names supported by the testnet.
- Quantity and price precision are accepted by Binance for the chosen symbol.
- Sample log files are included as submission artifacts; actual live execution requires your own API credentials and network access.

## Notes

- The application uses direct REST calls via `httpx`, not `python-binance`.
- The Binance testnet base URL is configurable but defaults to `https://testnet.binancefuture.com`.
- `newOrderRespType=RESULT` is used so market orders return execution details when Binance provides them.

## GitHub Deployment

```bash
git init
git add .
git commit -m "Add Binance Futures testnet trading bot submission"
git branch -M main
git remote add origin https://github.com/<your-username>/<your-repo>.git
git push -u origin main
```

If the repository already exists locally, skip `git init` and only add, commit, set the remote if needed, and push.


