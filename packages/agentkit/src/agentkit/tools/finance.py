"""Money & markets: ECB exchange rates (Frankfurter), crypto (CoinGecko), World Bank indicators."""

from __future__ import annotations

from typing import Any

from agentkit.tools._http import ToolError, get_json


def get_exchange_rates(base: str = "USD", symbols: str = "") -> dict[str, Any]:
    """Get the latest reference exchange rates published by the European Central Bank.

    Args:
        base: Base currency ISO code, e.g. "USD".
        symbols: Comma-separated target currencies, e.g. "EUR,INR,GBP" (empty = all).
    """
    data = get_json("https://api.frankfurter.dev/v1/latest",
                    params={"base": base.upper(), "symbols": symbols.upper() or None})
    return {"base": data["base"], "date": data["date"], "rates": data["rates"]}


def convert_currency(amount: float, from_currency: str, to_currency: str) -> dict[str, Any]:
    """Convert an amount between two currencies at the latest ECB rate.

    Args:
        amount: Amount of money to convert.
        from_currency: Source currency ISO code, e.g. "USD".
        to_currency: Target currency ISO code, e.g. "INR".
    """
    src, dst = from_currency.upper(), to_currency.upper()
    if src == dst:
        return {"amount": amount, "from": src, "to": dst, "rate": 1.0, "result": amount}
    rate = get_exchange_rates(src, dst)
    value = rate["rates"][dst]
    return {"amount": amount, "from": src, "to": dst, "rate": value, "date": rate["date"],
            "result": round(amount * value, 4)}


def get_historical_rates(start_date: str, end_date: str, base: str = "USD", symbols: str = "EUR") -> dict[str, Any]:
    """Get daily ECB exchange rates between two dates (YYYY-MM-DD).

    Args:
        start_date: First date, e.g. "2026-01-01".
        end_date: Last date, e.g. "2026-03-31".
        base: Base currency ISO code.
        symbols: Comma-separated target currencies.
    """
    data = get_json(f"https://api.frankfurter.dev/v1/{start_date}..{end_date}",
                    params={"base": base.upper(), "symbols": symbols.upper()})
    return {"base": data["base"], "start": data["start_date"], "end": data["end_date"], "rates": data["rates"]}


def get_crypto_prices(coin_ids: str, vs_currency: str = "usd") -> dict[str, Any]:
    """Get current crypto prices, 24h change and market cap from CoinGecko.

    Args:
        coin_ids: Comma-separated CoinGecko ids, e.g. "bitcoin,ethereum,solana".
        vs_currency: Quote currency, e.g. "usd" or "eur".
    """
    data = get_json("https://api.coingecko.com/api/v3/simple/price", params={
        "ids": coin_ids.lower().replace(" ", ""), "vs_currencies": vs_currency.lower(),
        "include_24hr_change": "true", "include_market_cap": "true", "include_last_updated_at": "true",
    })
    if not data:
        raise ToolError(f"Unknown coin ids {coin_ids!r}. Use search_crypto to find ids.")
    return data


def top_cryptocurrencies(limit: int = 10, vs_currency: str = "usd") -> list[dict[str, Any]]:
    """List the largest cryptocurrencies by market capitalisation.

    Args:
        limit: Number of coins (1-50).
        vs_currency: Quote currency, e.g. "usd".
    """
    data = get_json("https://api.coingecko.com/api/v3/coins/markets", params={
        "vs_currency": vs_currency.lower(), "order": "market_cap_desc", "per_page": max(1, min(limit, 50)), "page": 1,
    })
    return [{"id": c["id"], "symbol": c["symbol"], "name": c["name"], "price": c["current_price"],
             "market_cap": c["market_cap"], "change_24h_pct": c.get("price_change_percentage_24h")} for c in data]


def search_crypto(query: str) -> list[dict[str, Any]]:
    """Find CoinGecko coin ids by name or ticker symbol.

    Args:
        query: Coin name or symbol, e.g. "cardano" or "ADA".
    """
    data = get_json("https://api.coingecko.com/api/v3/search", params={"query": query})
    return [{"id": c["id"], "name": c["name"], "symbol": c["symbol"], "rank": c.get("market_cap_rank")}
            for c in data.get("coins", [])[:8]]


WORLD_BANK_INDICATORS = {
    "gdp": "NY.GDP.MKTP.CD", "gdp_growth": "NY.GDP.MKTP.KD.ZG", "gdp_per_capita": "NY.GDP.PCAP.CD",
    "inflation": "FP.CPI.TOTL.ZG", "population": "SP.POP.TOTL", "unemployment": "SL.UEM.TOTL.ZS",
    "internet_users": "IT.NET.USER.ZS", "life_expectancy": "SP.DYN.LE00.IN",
}


def get_world_bank_indicator(country_code: str, indicator: str = "gdp", years: int = 5) -> dict[str, Any]:
    """Get recent yearly values of a World Bank development indicator for a country.

    Args:
        country_code: ISO2/ISO3 country code, e.g. "IN" or "USA" ("WLD" = world).
        indicator: One of gdp, gdp_growth, gdp_per_capita, inflation, population, unemployment,
            internet_users, life_expectancy - or a raw World Bank indicator code.
        years: Number of most recent years (1-20).
    """
    code = WORLD_BANK_INDICATORS.get(indicator, indicator)
    data = get_json(f"https://api.worldbank.org/v2/country/{country_code}/indicator/{code}",
                    params={"format": "json", "mrnev": max(1, min(years, 20))})
    if not isinstance(data, list) or len(data) < 2 or not data[1]:
        raise ToolError(f"No World Bank data for {country_code}/{indicator}")
    rows = data[1]
    return {"country": rows[0]["country"]["value"], "indicator": rows[0]["indicator"]["value"], "code": code,
            "values": [{"year": r["date"], "value": r["value"]} for r in rows]}
