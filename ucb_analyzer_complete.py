import os
import re
import gc
import ssl
import json
import email
import imaplib
import sqlite3
import getpass
import webbrowser
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
from email.header import decode_header
from pypdf import PdfReader

# Use the folder containing this script on both Windows and macOS.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PDF_DIR = os.path.join(BASE_DIR, "pdfs")
DB_PATH = os.path.join(BASE_DIR, "portfolio.db")
HTML_PATH = os.path.join(BASE_DIR, "dashboard.html")

EMAIL_USER = "saiful.quadir@yahoo.com"
EMAIL_APP_PASS = os.environ.get("YAHOO_APP_PASS", "")
IMAP_HOST = "imap.mail.yahoo.com"
IMAP_PORT = 993
SENDER_FILTER = "ucbstock.com.bd"
MONTHS_BACK = 6
DELETE_PDF_AFTER_PARSE = False

os.makedirs(PDF_DIR, exist_ok=True)

NEWS_RSS_SOURCES = [
    {"source": "CNBC Economy", "url": "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=20910258"},
    {"source": "CNBC Markets", "url": "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=15839069"},
    {"source": "CNBC World", "url": "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=100727362"},
    {"source": "Yahoo Finance", "url": "https://finance.yahoo.com/news/rssindex"},
    {"source": "Investing.com", "url": "https://www.investing.com/rss/news_25.rss"},
    {"source": "CNN Business", "url": "http://rss.cnn.com/rss/money_latest.rss"},
]

TIER1_FED_RATES_INFLATION = [
    "federal reserve", "the fed", " fed ", "fomc", "powell", "warsh",
    "interest rate", "interest rates", "rate hike", "rate cut", "rate decision",
    "inflation", "cpi", "pce", "consumer prices", "producer prices",
    "treasury yield", "yields", "central bank", "monetary policy"
]

TIER2_GEOPOLITICS = [
    "geopolit", "war", "sanction", "sanctions", "tariff", "tariffs",
    "iran", "middle east", "israel", "russia", "ukraine", "china", "taiwan",
    "strait of hormuz", "opec", "supply shock", "trade war", "ceasefire", "strike"
]

TIER3_MARKET_ASSETS = [
    "market", "markets", "stock", "stocks", "nasdaq", "s&p 500", "dow", "tsx",
    "gold", "silver", "crude", "oil", "wti", "brent", "dollar", "usd", "gdp", "recession"
]

NOISE_PENALTY_TERMS = [
    "celebrity", "movie", "box office", "fashion", "recipe", "lifestyle", "dating", "horoscope"
]

TOP30_US_MEGA_CAP = [
    {"symbol": "AAPL", "tv": "NASDAQ:AAPL", "yf": "AAPL", "name": "Apple", "tier": "MAG7 / MEGA"},
    {"symbol": "MSFT", "tv": "NASDAQ:MSFT", "yf": "MSFT", "name": "Microsoft", "tier": "MAG7 / MEGA"},
    {"symbol": "NVDA", "tv": "NASDAQ:NVDA", "yf": "NVDA", "name": "NVIDIA", "tier": "MAG7 / MEGA"},
    {"symbol": "GOOGL", "tv": "NASDAQ:GOOGL", "yf": "GOOGL", "name": "Alphabet", "tier": "MAG7 / MEGA"},
    {"symbol": "AMZN", "tv": "NASDAQ:AMZN", "yf": "AMZN", "name": "Amazon", "tier": "MAG7 / MEGA"},
    {"symbol": "META", "tv": "NASDAQ:META", "yf": "META", "name": "Meta", "tier": "MAG7 / MEGA"},
    {"symbol": "TSLA", "tv": "NASDAQ:TSLA", "yf": "TSLA", "name": "Tesla", "tier": "MAG7 / MEGA"},
    {"symbol": "AVGO", "tv": "NASDAQ:AVGO", "yf": "AVGO", "name": "Broadcom", "tier": "MEGA"},
    {"symbol": "BRK-B", "tv": "NYSE:BRK.B", "yf": "BRK-B", "name": "Berkshire B", "tier": "MEGA"},
    {"symbol": "LLY", "tv": "NYSE:LLY", "yf": "LLY", "name": "Eli Lilly", "tier": "MEGA"},
    {"symbol": "JPM", "tv": "NYSE:JPM", "yf": "JPM", "name": "JPMorgan", "tier": "MEGA"},
    {"symbol": "WMT", "tv": "NYSE:WMT", "yf": "WMT", "name": "Walmart", "tier": "MEGA"},
    {"symbol": "V", "tv": "NYSE:V", "yf": "V", "name": "Visa", "tier": "MEGA"},
    {"symbol": "XOM", "tv": "NYSE:XOM", "yf": "XOM", "name": "Exxon Mobil", "tier": "MEGA"},
    {"symbol": "MA", "tv": "NYSE:MA", "yf": "MA", "name": "Mastercard", "tier": "MEGA"},
    {"symbol": "COST", "tv": "NASDAQ:COST", "yf": "COST", "name": "Costco", "tier": "MEGA"},
    {"symbol": "UNH", "tv": "NYSE:UNH", "yf": "UNH", "name": "UnitedHealth", "tier": "MEGA"},
    {"symbol": "ORCL", "tv": "NYSE:ORCL", "yf": "ORCL", "name": "Oracle", "tier": "MEGA"},
    {"symbol": "HD", "tv": "NYSE:HD", "yf": "HD", "name": "Home Depot", "tier": "MEGA"},
    {"symbol": "PG", "tv": "NYSE:PG", "yf": "PG", "name": "Procter & Gamble", "tier": "MEGA"},
    {"symbol": "NFLX", "tv": "NASDAQ:NFLX", "yf": "NFLX", "name": "Netflix", "tier": "MEGA"},
    {"symbol": "JNJ", "tv": "NYSE:JNJ", "yf": "JNJ", "name": "Johnson & Johnson", "tier": "MEGA"},
    {"symbol": "BAC", "tv": "NYSE:BAC", "yf": "BAC", "name": "Bank of America", "tier": "MEGA"},
    {"symbol": "ABBV", "tv": "NYSE:ABBV", "yf": "ABBV", "name": "AbbVie", "tier": "MEGA"},
    {"symbol": "CRM", "tv": "NYSE:CRM", "yf": "CRM", "name": "Salesforce", "tier": "MEGA"},
    {"symbol": "KO", "tv": "NYSE:KO", "yf": "KO", "name": "Coca-Cola", "tier": "MEGA"},
    {"symbol": "MRK", "tv": "NYSE:MRK", "yf": "MRK", "name": "Merck", "tier": "MEGA"},
    {"symbol": "CVX", "tv": "NYSE:CVX", "yf": "CVX", "name": "Chevron", "tier": "MEGA"},
    {"symbol": "AMD", "tv": "NASDAQ:AMD", "yf": "AMD", "name": "AMD", "tier": "MEGA"},
    {"symbol": "PLTR", "tv": "NASDAQ:PLTR", "yf": "PLTR", "name": "Palantir", "tier": "MEGA"},
]

MACRO_CARDS = [
    {"id": "mkt-gold", "title": "Gold (XAU/USD)", "symbol": "XAUUSD", "tv": "OANDA:XAUUSD", "yf": "XAUUSD=X", "session": "24H", "badge": "🪙 XAU", "map_key": "globe", "decimals": 2},
    {"id": "mkt-silver", "title": "Silver (XAG/USD)", "symbol": "XAGUSD", "tv": "TVC:SILVER", "yf": "XAGUSD=X", "session": "24H", "badge": "🥈 XAG", "map_key": "globe", "decimals": 3},
    {"id": "mkt-oil", "title": "Crude Oil (WTI)", "symbol": "USOIL", "tv": "TVC:USOIL", "yf": "CL=F", "session": "24H", "badge": "🛢️ WTI", "map_key": "globe", "decimals": 2},
    {"id": "mkt-usdbdt", "title": "USD / BDT", "symbol": "USDBDT", "tv": "FX_IDC:USDBDT", "yf": "USDBDT=X", "session": "24H", "badge": "$ / ৳", "map_key": "bd", "decimals": 2},
]

NORTH_AMERICA_CARDS = [
    {"id": "idx-nasdaq", "title": "NASDAQ Composite", "symbol": "IXIC", "tv": "NASDAQ:IXIC", "yf": "^IXIC", "session": "US", "flag": "🇺🇸", "map_key": "us", "decimals": 2},
    {"id": "idx-spx", "title": "S&P 500", "symbol": "SPX", "tv": "SP:SPX", "yf": "^GSPC", "session": "US", "flag": "🇺🇸", "map_key": "us", "decimals": 2},
    {"id": "idx-dow", "title": "Dow Jones (DJIA)", "symbol": "DJI", "tv": "DJ:DJI", "yf": "^DJI", "session": "US", "flag": "🇺🇸", "map_key": "us", "decimals": 2},
    {"id": "idx-tsx", "title": "S&P/TSX Composite", "symbol": "TSX", "tv": "TSX:TSX", "yf": "^GSPTSE", "session": "CA", "flag": "🇨🇦", "map_key": "ca", "decimals": 2},
]

ASIA_CARDS = [
    {"id": "idx-kospi", "title": "KOSPI (South Korea)", "symbol": "KOSPI", "tv": "KRX:KOSPI", "yf": "^KS11", "session": "KR", "flag": "🇰🇷", "map_key": "kr", "decimals": 2},
    {"id": "idx-taiex", "title": "TAIEX (Taiwan)", "symbol": "TAIEX", "tv": "TWSE:TAIEX", "yf": "^TWII", "session": "TW", "flag": "🇹🇼", "map_key": "tw", "decimals": 2},
    {"id": "idx-hsi", "title": "Hang Seng (Hong Kong)", "symbol": "HSI", "tv": "HSI:HSI", "yf": "^HSI", "session": "HK", "flag": "🇭🇰", "map_key": "hk", "decimals": 2},
    {"id": "idx-shcomp", "title": "Shanghai Comp (China)", "symbol": "000001", "tv": "SSE:000001", "yf": "000001.SS", "session": "CN", "flag": "🇨🇳", "map_key": "cn", "decimals": 2},
]

EUROPE_CARDS = [
    {"id": "idx-ftse", "title": "FTSE 100 (UK)", "symbol": "UKX", "tv": "TVC:UKX", "yf": "^FTSE", "session": "UK", "flag": "🇬🇧", "map_key": "uk", "decimals": 2},
    {"id": "idx-dax", "title": "DAX (Germany)", "symbol": "DAX", "tv": "XETR:DAX", "yf": "^GDAXI", "session": "EU", "flag": "🇩🇪", "map_key": "eu", "decimals": 2},
    {"id": "idx-cac", "title": "CAC 40 (France)", "symbol": "PX1", "tv": "EURONEXT:PX1", "yf": "^FCHI", "session": "EU", "flag": "🇫🇷", "map_key": "eu", "decimals": 2},
    {"id": "idx-stoxx50", "title": "EURO STOXX 50", "symbol": "SX5E", "tv": "STOXX:SX5E", "yf": "^STOXX50E", "session": "EU", "flag": "🇪🇺", "map_key": "eu", "decimals": 2},
]

LATAM_CARDS = [
    {"id": "idx-bvsp", "title": "IBOVESPA (Brazil)", "symbol": "IBOV", "tv": "BMFBOVESPA:IBOV", "yf": "^BVSP", "session": "BR", "flag": "🇧🇷", "map_key": "br", "decimals": 2},
    {"id": "idx-mxx", "title": "S&P/BMV IPC (Mexico)", "symbol": "ME", "tv": "BMV:ME", "yf": "^MXX", "session": "MX", "flag": "🇲🇽", "map_key": "mx", "decimals": 2},
    {"id": "idx-ipsa", "title": "S&P IPSA (Chile)", "symbol": "IPSA", "tv": "BCS:IPSA", "yf": "^IPSA", "session": "CL", "flag": "🇨🇱", "map_key": "cl", "decimals": 2},
    {"id": "idx-merv", "title": "S&P MERVAL (Argentina)", "symbol": "IMV", "tv": "BCBA:IMV", "yf": "^MERV", "session": "AR", "flag": "🇦🇷", "map_key": "ar", "decimals": 2},
]

ALL_MARKET_CARDS = MACRO_CARDS + NORTH_AMERICA_CARDS + ASIA_CARDS + EUROPE_CARDS + LATAM_CARDS

SIDEBAR_CITIES = [
    {"key": "dhaka", "name": "Dhaka, BD", "flag": "🇧🇩", "tz": "Asia/Dhaka", "lat": 23.8103, "lon": 90.4125},
    {"key": "toronto", "name": "Toronto, CA", "flag": "🇨🇦", "tz": "America/Toronto", "lat": 43.6532, "lon": -79.3832},
    {"key": "auckland", "name": "Auckland, NZ", "flag": "🇳🇿", "tz": "Pacific/Auckland", "lat": -36.8485, "lon": 174.7633},
    {"key": "stockholm", "name": "Stockholm, SE", "flag": "🇸🇪", "tz": "Europe/Stockholm", "lat": 59.3293, "lon": 18.0686},
    {"key": "brisbane", "name": "Brisbane, AU", "flag": "🇦🇺", "tz": "Australia/Brisbane", "lat": -27.4698, "lon": 153.0251},
    {"key": "newyork", "name": "New York, US", "flag": "🇺🇸", "tz": "America/New_York", "lat": 40.7128, "lon": -74.0060},
    {"key": "california", "name": "California, US", "flag": "🇺🇸", "tz": "America/Los_Angeles", "lat": 34.0522, "lon": -118.2437},
    {"key": "florida", "name": "Florida, US", "flag": "🇺🇸", "tz": "America/New_York", "lat": 25.7617, "lon": -80.1918},
    {"key": "brussels", "name": "Brussels, BE", "flag": "🇧🇪", "tz": "Europe/Brussels", "lat": 50.8503, "lon": 4.3517},
]

COUNTRY_MAP_SVG = {
    "us": '<svg viewBox="0 0 64 42" class="region-map-svg" aria-label="US Map"><path d="M6 10h42l6 7-3 6 4 7-7 5-8-2-9 2-7-4-11 1-4-10z"/></svg>',
    "ca": '<svg viewBox="0 0 64 42" class="region-map-svg" aria-label="Canada Map"><path d="M10 14l11-6 14 2 16-3 6 7-5 9-9 5-8-3-10 4-11-5z"/></svg>',
    "bd": '<svg viewBox="0 0 64 42" class="region-map-svg" aria-label="Bangladesh Map"><path d="M24 7l9 4 5 8-3 10-7 6-6-4-3-11 2-10z"/></svg>',
    "kr": '<svg viewBox="0 0 64 42" class="region-map-svg" aria-label="South Korea Map"><path d="M26 8l10 5 3 11-5 10-8 2-4-9 2-11z"/></svg>',
    "tw": '<svg viewBox="0 0 64 42" class="region-map-svg" aria-label="Taiwan Map"><path d="M29 6l7 8-3 18-6 5-3-14z"/></svg>',
    "hk": '<svg viewBox="0 0 64 42" class="region-map-svg" aria-label="Hong Kong Map"><path d="M16 18l16-4 15 5-6 8-17 2-9-5z"/></svg>',
    "cn": '<svg viewBox="0 0 64 42" class="region-map-svg" aria-label="China Map"><path d="M10 14l15-6 18 4 12 7-6 11-12 6-14-2-10 3-7-10z"/></svg>',
    "uk": '<svg viewBox="0 0 64 42" class="region-map-svg" aria-label="UK Map"><path d="M25 6l7 4-2 9 8 5-4 10-11 2-5-8 3-11z"/></svg>',
    "eu": '<svg viewBox="0 0 64 42" class="region-map-svg" aria-label="Europe Map"><path d="M16 13l12-5 15 3 9 8-5 11-11 5-12-4-9 3-4-10z"/></svg>',
    "br": '<svg viewBox="0 0 64 42" class="region-map-svg" aria-label="Brazil Map"><path d="M18 7l15 2 14 9-5 12-12 7-9-5-6-12z"/></svg>',
    "mx": '<svg viewBox="0 0 64 42" class="region-map-svg" aria-label="Mexico Map"><path d="M10 11l19 4 17 9 6 7-8 4-15-6-14-9-8-8z"/></svg>',
    "cl": '<svg viewBox="0 0 64 42" class="region-map-svg" aria-label="Chile Map"><path d="M28 5l5 2-4 15 3 15-5 2-3-16z"/></svg>',
    "ar": '<svg viewBox="0 0 64 42" class="region-map-svg" aria-label="Argentina Map"><path d="M26 6l11 4-3 14-6 14-5-2 2-15-2-15z"/></svg>',
    "globe": '<svg viewBox="0 0 64 42" class="region-map-svg" aria-label="Global Market Map"><circle cx="32" cy="21" r="14" fill="none" stroke="currentColor" stroke-width="2"/><ellipse cx="32" cy="21" rx="7" ry="14" fill="none" stroke="currentColor" stroke-width="1.5"/><line x1="18" y1="21" x2="46" y2="21" stroke="currentColor" stroke-width="1.5"/></svg>',
}


def clean_html_text(txt):
    if not txt:
        return ""
    txt = re.sub(r"<[^>]+>", " ", txt)
    txt = re.sub(r"\s+", " ", txt).strip()
    return txt


def score_headline(title):
    padded = f" {title.lower()} "
    score = 0
    tag = "MARKET / INVEST"

    t1_hits = sum(1 for kw in TIER1_FED_RATES_INFLATION if kw in padded)
    t2_hits = sum(1 for kw in TIER2_GEOPOLITICS if kw in padded)
    t3_hits = sum(1 for kw in TIER3_MARKET_ASSETS if kw in padded)
    noise_hits = sum(1 for kw in NOISE_PENALTY_TERMS if kw in padded)

    score += t1_hits * 180
    score += t2_hits * 65
    score += t3_hits * 20
    score -= noise_hits * 50

    if t1_hits > 0:
        tag = "FED / RATES / CPI"
    elif t2_hits > 0:
        tag = "GEOPOLITICS"
    else:
        tag = "MARKET / INVEST"

    return score, tag, t1_hits


def fetch_rss_news_seed(max_items=24):
    candidates = []
    seen_titles = set()

    for src in NEWS_RSS_SOURCES:
        label = src["source"]
        url = src["url"]
        try:
            req = urllib.request.Request(
                url,
                headers={"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"},
            )
            with urllib.request.urlopen(req, timeout=6) as resp:
                xml_bytes = resp.read()
            root = ET.fromstring(xml_bytes)
            for elem in root.findall(".//item"):
                title = clean_html_text(elem.findtext("title") or "")
                link = (elem.findtext("link") or "").strip()
                pub_date = clean_html_text(elem.findtext("pubDate") or "")
                low = title.lower()
                if not title or low in seen_titles:
                    continue
                seen_titles.add(low)

                score, tag, t1_hits = score_headline(title)
                if score >= 50 or t1_hits > 0:
                    candidates.append({
                        "score": score,
                        "t1_hits": t1_hits,
                        "source": label,
                        "tag": tag,
                        "title": title,
                        "link": link,
                        "time": pub_date,
                    })
        except Exception:
            continue

    candidates.sort(key=lambda x: (x["score"], x["t1_hits"]), reverse=True)
    return candidates[:max_items]


def _post_tv_scan(endpoint_url, tv_tickers):
    out = {}
    if not tv_tickers:
        return out
    try:
        payload = json.dumps({
            "symbols": {"tickers": list(dict.fromkeys(tv_tickers)), "query": {"types": []}},
            "columns": ["close", "change", "change_abs", "prev_close_price"]
        }).encode("utf-8")
        req = urllib.request.Request(
            endpoint_url,
            data=payload,
            headers={
                "Content-Type": "application/json",
                "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
            },
        )
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="ignore"))
        for row in data.get("data") or []:
            sym = row.get("s")
            vals = row.get("d") or []
            if sym and len(vals) >= 1 and isinstance(vals[0], (int, float)) and vals[0] > 0:
                close_p = float(vals[0])
                chg_pct = float(vals[1]) if len(vals) >= 2 and isinstance(vals[1], (int, float)) else 0.0
                diff_abs = float(vals[2]) if len(vals) >= 3 and isinstance(vals[2], (int, float)) else (close_p * chg_pct / 100.0)
                prev_raw = vals[3] if len(vals) >= 4 and isinstance(vals[3], (int, float)) and vals[3] > 0 else None
                prev_c = float(prev_raw) if prev_raw else (close_p - diff_abs)
                out[sym] = {
                    "price": round(close_p, 4),
                    "prev_close": round(prev_c, 4) if prev_c > 0 else round(close_p, 4),
                    "diff": round(diff_abs, 4),
                    "pct": round(chg_pct, 2),
                    "source": "TV_SCAN",
                }
    except Exception:
        pass
    return out


def fetch_tradingview_scanner_quotes(tv_tickers):
    if not tv_tickers:
        return {}
    merged = {}
    for ep in (
        "https://scanner.tradingview.com/global/scan",
        "https://scanner.tradingview.com/america/scan",
        "https://scanner.tradingview.com/forex/scan",
        "https://scanner.tradingview.com/cfd/scan",
    ):
        missing = [t for t in tv_tickers if t not in merged]
        if not missing:
            break
        merged.update(_post_tv_scan(ep, missing))
    return merged


def _fetch_yahoo_v8_chart_quote(yf_symbol):
    try:
        encoded = urllib.parse.quote(yf_symbol)
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{encoded}?range=1d&interval=1m"
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"},
        )
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="ignore"))
        meta = ((((data or {}).get("chart") or {}).get("result") or [{}])[0] or {}).get("meta") or {}
        cur = meta.get("regularMarketPrice")
        prev = meta.get("previousClose") if meta.get("previousClose") is not None else meta.get("chartPreviousClose")
        if isinstance(cur, (int, float)) and cur > 0:
            cur_f = float(cur)
            prev_f = float(prev) if isinstance(prev, (int, float)) and prev > 0 else cur_f
            diff_f = cur_f - prev_f
            pct_f = (diff_f / prev_f) * 100.0 if prev_f > 0 else 0.0
            return {
                "price": round(cur_f, 4),
                "prev_close": round(prev_f, 4),
                "diff": round(diff_f, 4),
                "pct": round(pct_f, 2),
                "source": "YF_V8",
            }
    except Exception:
        pass
    return None


def fetch_yahoo_quotes_seed(yf_symbols):
    if not yf_symbols:
        return {}
    out = {}
    unique_syms = sorted(set(s for s in yf_symbols if s))
    try:
        joined = urllib.parse.quote(",".join(unique_syms))
        url = f"https://query1.finance.yahoo.com/v7/finance/quote?symbols={joined}"
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"},
        )
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="ignore"))
        rows = (((data or {}).get("quoteResponse") or {}).get("result")) or []
        for r in rows:
            sym = r.get("symbol")
            cur = r.get("regularMarketPrice")
            prev = r.get("regularMarketPreviousClose")
            chg_abs = r.get("regularMarketChange")
            chg_pct = r.get("regularMarketChangePercent")
            if sym and isinstance(cur, (int, float)) and cur > 0:
                cur_f = float(cur)
                prev_f = float(prev) if isinstance(prev, (int, float)) and prev > 0 else cur_f
                diff_f = float(chg_abs) if isinstance(chg_abs, (int, float)) else (cur_f - prev_f)
                pct_f = float(chg_pct) if isinstance(chg_pct, (int, float)) else ((diff_f / prev_f) * 100.0 if prev_f > 0 else 0.0)
                out[sym] = {
                    "price": round(cur_f, 4),
                    "prev_close": round(prev_f, 4),
                    "diff": round(diff_f, 4),
                    "pct": round(pct_f, 2),
                    "source": "YF_V7",
                }
    except Exception:
        pass

    for sym in unique_syms:
        if sym not in out:
            q8 = _fetch_yahoo_v8_chart_quote(sym)
            if q8:
                out[sym] = q8
    return out


def fetch_all_market_cards_seed():
    tv_map = fetch_tradingview_scanner_quotes([c["tv"] for c in ALL_MARKET_CARDS])
    yf_map = fetch_yahoo_quotes_seed([c["yf"] for c in ALL_MARKET_CARDS if c.get("yf")])
    out = {}
    now_str = datetime.now().strftime("%H:%M:%S")
    for cfg in ALL_MARKET_CARDS:
        tv_q = tv_map.get(cfg["tv"])
        yf_q = yf_map.get(cfg.get("yf"))
        chosen = (
            tv_q if (tv_q and abs(tv_q["pct"]) <= 35.0)
            else (yf_q if (yf_q and abs(yf_q["pct"]) <= 35.0) else None)
        )
        out[cfg["id"]] = {
            "id": cfg["id"],
            "title": cfg["title"],
            "symbol": cfg["symbol"],
            "tv": cfg["tv"],
            "yf": cfg.get("yf", ""),
            "session": cfg.get("session", "US"),
            "decimals": cfg.get("decimals", 2),
            "price": chosen["price"] if chosen else None,
            "prevPrice": chosen["prev_close"] if chosen else None,
            "diff": chosen["diff"] if chosen else None,
            "pct": chosen["pct"] if chosen else None,
            "source": chosen["source"] if chosen else "",
            "hasLiveQuote": bool(chosen),
            "updatedAt": now_str if chosen else "",
            "lastMoveDir": ""
        }
    return out


def fetch_macro_quotes_live():
    """Fetch fresh provider quotes for the four macro cards only."""
    configs = [
        c for c in MACRO_CARDS
        if c.get("id") in {"mkt-gold", "mkt-silver", "mkt-oil", "mkt-usdbdt"}
    ]
    tv_map = fetch_tradingview_scanner_quotes([c["tv"] for c in configs])
    yf_map = fetch_yahoo_quotes_seed([c["yf"] for c in configs if c.get("yf")])
    stamp = datetime.now().strftime("%I:%M:%S %p")
    result = {}

    for cfg in configs:
        tv_q = tv_map.get(cfg["tv"])
        yf_q = yf_map.get(cfg.get("yf"))
        chosen = (
            tv_q if tv_q and abs(tv_q.get("pct", 999)) <= 35
            else (yf_q if yf_q and abs(yf_q.get("pct", 999)) <= 35 else None)
        )
        result[cfg["id"]] = {
            "price": chosen["price"] if chosen else None,
            "prevPrice": chosen["prev_close"] if chosen else None,
            "diff": chosen["diff"] if chosen else None,
            "pct": chosen["pct"] if chosen else None,
            "source": chosen["source"] if chosen else "",
            "hasLiveQuote": bool(chosen),
            "updatedAt": stamp if chosen else "",
            "providerTimestamp": None,
            "freshnessStatus": "NOT_VERIFIED" if chosen else "UNAVAILABLE",
        }
    return result


class MacroDashboardHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=BASE_DIR, **kwargs)

    def do_GET(self):
        if self.path.split("?", 1)[0] == "/api/macro-quotes":
            try:
                payload = json.dumps(fetch_macro_quotes_live()).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Cache-Control", "no-store, no-cache, must-revalidate")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)
            except Exception as exc:
                payload = json.dumps({"error": str(exc)}).encode("utf-8")
                self.send_response(500)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)
            return
        super().do_GET()


def serve_dashboard_local():
    host, port = "127.0.0.1", 8769
    server = ThreadingHTTPServer((host, port), MacroDashboardHandler)
    url = f"http://{host}:{port}/dashboard.html"
    print(f"Dashboard server: {url}")
    print("Macro quote API: /api/macro-quotes")
    webbrowser.open(url)
    server.serve_forever()


def fetch_top30_us_seed():
    tv_map = fetch_tradingview_scanner_quotes([c["tv"] for c in TOP30_US_MEGA_CAP])
    yf_map = fetch_yahoo_quotes_seed([c["yf"] for c in TOP30_US_MEGA_CAP if c.get("yf")])
    results = []
    for item in TOP30_US_MEGA_CAP:
        tv_q = tv_map.get(item["tv"])
        yf_q = yf_map.get(item.get("yf"))
        chosen = (
            tv_q if (tv_q and abs(tv_q["pct"]) <= 35.0)
            else (yf_q if (yf_q and abs(yf_q["pct"]) <= 35.0) else None)
        )
        results.append({
            "symbol": item["symbol"],
            "tv": item["tv"],
            "yf": item.get("yf", item["symbol"]),
            "name": item["name"],
            "tier": item["tier"],
            "price": chosen["price"] if chosen else None,
            "prev_close": chosen["prev_close"] if chosen else None,
            "chg_pct": chosen["pct"] if chosen else 0.0,
        })
    return results


def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS snapshots (
        stmt_date TEXT PRIMARY KEY,
        file_name TEXT,
        total_cost REAL,
        market_value REAL,
        unrealized_gain REAL,
        net_deposit REAL,
        ledger_balance REAL,
        equity REAL,
        dividend_receivable REAL
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS holdings (
        stmt_date TEXT,
        category TEXT,
        instrument TEXT,
        grp TEXT,
        qty REAL,
        avg_cost REAL,
        total_cost REAL,
        mkt_rate REAL,
        mkt_value REAL,
        gain_loss REAL,
        gain_pct REAL,
        mkt_pct REAL,
        PRIMARY KEY (stmt_date, instrument)
    )""")
    conn.commit()
    return conn


def get_last_snapshot_date():
    if not os.path.exists(DB_PATH):
        return None
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT MAX(stmt_date) FROM snapshots")
    row = c.fetchone()
    conn.close()
    return row[0] if row and row[0] else None


def download_attachments():
    user = EMAIL_USER.strip()
    pwd = (EMAIL_APP_PASS or getpass.getpass(f"Enter Yahoo App Password for {user} (input hidden): ")).replace(" ", "").strip()

    last_iso = get_last_snapshot_date()
    if last_iso:
        try:
            start_dt = datetime.strptime(last_iso, "%Y-%m-%d") - timedelta(days=1)
            mode_label = f"latest snapshot ({last_iso} - 1 day)"
        except ValueError:
            start_dt = datetime.now() - timedelta(days=30 * MONTHS_BACK)
            mode_label = f"last {MONTHS_BACK} months"
    else:
        start_dt = datetime.now() - timedelta(days=30 * MONTHS_BACK)
        mode_label = f"last {MONTHS_BACK} months"

    since_date = start_dt.strftime("%d-%b-%Y")
    print(f"\n[1/3] Connecting to Yahoo Mail ({IMAP_HOST}) for {user} [{mode_label}: since {since_date}]...")

    context = ssl.create_default_context()
    mail = imaplib.IMAP4_SSL(IMAP_HOST, IMAP_PORT, ssl_context=context)
    mail.login(user, pwd)
    mail.select("INBOX", readonly=True)

    status, messages = mail.search(None, f'(FROM "{SENDER_FILTER}" SINCE "{since_date}")')
    msg_ids = messages[0].split() if status == "OK" and messages[0] else []
    print(f"Found {len(msg_ids)} email(s) since {since_date}. Scanning attachments...")

    downloaded = 0
    for num in msg_ids:
        _, msg_data = mail.fetch(num, "(RFC822)")
        msg = email.message_from_bytes(msg_data[0][1])
        for part in msg.walk():
            if part.get_content_maintype() == "multipart" or part.get("Content-Disposition") is None:
                continue
            filename = part.get_filename()
            if filename:
                decoded = decode_header(filename)[0]
                if isinstance(decoded[0], bytes):
                    filename = decoded[0].decode(decoded[1] or "utf-8", errors="ignore")
                if filename.lower().endswith(".pdf") and "portfolio" in filename.lower():
                    safe_name = re.sub(r"[^a-zA-Z0-9_.-]", "_", filename)
                    filepath = os.path.join(PDF_DIR, safe_name)
                    if not os.path.exists(filepath):
                        with open(filepath, "wb") as f:
                            f.write(part.get_payload(decode=True))
                        downloaded += 1
        del msg, msg_data
        gc.collect()

    mail.logout()
    print(f"Downloaded {downloaded} new PDF file(s).")


def clean_num(val):
    if not val:
        return 0.0
    val = str(val).replace(",", "").replace("(", "-").replace(")", "").strip()
    try:
        return float(val)
    except ValueError:
        return 0.0


def parse_pdf(filepath, conn):
    reader = PdfReader(filepath)
    full_text = "\n".join(page.extract_text() or "" for page in reader.pages)
    del reader
    gc.collect()

    iso_date = None
    date_match = re.search(r"Date\s*:?\s*(\d{1,2}[-/][A-Za-z0-9]{3,4}[-/]\d{4})", full_text, re.IGNORECASE)
    if date_match:
        raw = date_match.group(1).replace("/", "-")
        for fmt in ("%d-%b-%Y", "%d-%m-%Y", "%d-%B-%Y"):
            try:
                iso_date = datetime.strptime(raw, fmt).strftime("%Y-%m-%d")
                break
            except ValueError:
                pass

    if not iso_date:
        fn_match = re.search(r"(\d{1,2}-\d{1,2}-\d{4})", os.path.basename(filepath))
        if fn_match:
            try:
                iso_date = datetime.strptime(fn_match.group(1), "%d-%m-%Y").strftime("%Y-%m-%d")
            except ValueError:
                pass

    if not iso_date:
        return

    total_cost = 0.0
    mkt_val = 0.0
    unrealized = 0.0
    gt_m = re.search(r"([^\n]*Grand\s*Total[^\n]*)", full_text, re.IGNORECASE)
    if gt_m:
        nums = re.findall(r"-?[\d,]+\.\d{2}", gt_m.group(1))
        if len(nums) >= 3:
            total_cost, mkt_val, unrealized = clean_num(nums[0]), clean_num(nums[1]), clean_num(nums[2])
        elif len(nums) == 2:
            total_cost, mkt_val = clean_num(nums[0]), clean_num(nums[1])
            unrealized = mkt_val - total_cost

    def grab_metric(label_regex, default=0.0):
        m = re.search(r"([^\n]*" + label_regex + r"[^\n]*)", full_text, re.IGNORECASE)
        if not m:
            return default
        nums = re.findall(r"-?[\d,]+\.\d{2}", m.group(1))
        return clean_num(nums[-1]) if nums else default

    net_deposit = grab_metric(r"Net\s*Deposit", total_cost)
    ledger_bal = grab_metric(r"Ledger\s*Balance", 0.0)
    total_equity = grab_metric(r"Total\s*Equity", mkt_val)

    div_total = 0.0
    if "Cash Dividend Receivable" in full_text:
        div_sec = full_text.split("Cash Dividend Receivable", 1)[1]
        for m in re.finditer(r"\b([A-Z]{2,15})\b[^\n\d-]*(-?[\d,]+\.\d{2})", div_sec):
            if m.group(1) not in ("UCB", "STOCK", "BOID", "CDBL", "PAGE", "DATE"):
                div_total += clean_num(m.group(2))

    c = conn.cursor()
    c.execute(
        """INSERT OR REPLACE INTO snapshots VALUES (?,?,?,?,?,?,?,?,?)""",
        (iso_date, os.path.basename(filepath), total_cost, mkt_val,
         unrealized, net_deposit, ledger_bal, total_equity, div_total),
    )

    cat = "Non Marginable"
    row_re = re.compile(
        r"^\s*([A-Z0-9]{2,15})\s+"
        r"([\d,]+)\s+([\d,]+)\s+"
        r"([\d,.]+)\s+"
        r"([\d,.]+)([A-Z])\s+"
        r"([\d,.]+)\s+([\d,.]+)\s+"
        r"(-?[\d,.]+)\s+"
        r"\d+\s+"
        r"(-?[\d,.]+)\s+([\d,.]+)"
    )

    for line in full_text.splitlines():
        if "Marginable Instrument" in line and "Non" not in line:
            cat = "Marginable"
        elif "Non Marginable Instrument" in line:
            cat = "Non Marginable"

        m = row_re.match(line)
        if m:
            inst = m.group(1)
            if inst in ("SN", "TOTAL", "GRAND", "PAGE", "DATE"):
                continue
            qty = clean_num(m.group(2))
            avg_cost = clean_num(m.group(4))
            m_rate = clean_num(m.group(5))
            grp = m.group(6)
            t_cost = clean_num(m.group(7))
            m_val = clean_num(m.group(8))
            g_loss = clean_num(m.group(9))
            g_pct = clean_num(m.group(10))
            m_pct = clean_num(m.group(11))

            c.execute(
                """INSERT OR REPLACE INTO holdings VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
                (iso_date, cat, inst, grp, qty, avg_cost, t_cost, m_rate, m_val, g_loss, g_pct, m_pct),
            )

    conn.commit()


def process_all_pdfs(conn):
    print("\n[2/3] Parsing PDF statements (low-memory mode)...")
    files = sorted(f for f in os.listdir(PDF_DIR) if f.lower().endswith(".pdf"))
    for f in files:
        fp = os.path.join(PDF_DIR, f)
        parse_pdf(fp, conn)
        if DELETE_PDF_AFTER_PARSE:
            os.remove(fp)
    print(f"Processed {len(files)} PDF file(s) into SQLite.")


def uniform_market_card(card_cfg, element_id=None):
    cid = element_id or card_cfg["id"]
    title = card_cfg["title"]
    sym = card_cfg["symbol"]
    sess = card_cfg["session"]
    icon_chip = card_cfg.get("flag") or card_cfg.get("badge") or ""
    map_svg = COUNTRY_MAP_SVG.get(card_cfg.get("map_key", "globe"), COUNTRY_MAP_SVG["globe"])
    return f"""
    <div class="card tv-card idx-uniform-card" id="{cid}" data-session="{sess}">
      <div class="tv-mini-label">
        <span class="tv-title-group">
          <span class="region-chip">{icon_chip}</span>
          <span>{title}</span>
          <span class="tv-sym-tag">{sym}</span>
        </span>
        <span class="mkt-status-pill" data-session="{sess}">
          <span class="mkt-status-dot"></span>
          <span class="mkt-status-text">CHECKING</span>
        </span>
      </div>
      <div class="idx-body-split">
        <div class="idx-metrics-col">
          <div class="idx-primary-price" data-role="price">SYNCING...</div>
          <div class="idx-delta-row">
            <span class="idx-delta-val sync" data-role="delta">Awaiting feed</span>
            <span class="idx-meta-time" data-role="meta">{sess}</span>
          </div>
        </div>
        <div class="idx-map-slot" title="{title}">
          {map_svg}
        </div>
      </div>
    </div>
    """


def render_sidebar_city_cards():
    blocks = []
    for city in SIDEBAR_CITIES:
        ckey = city["key"]
        blocks.append(f"""
        <div class="env-card day-mode" id="{ckey}-card">
          <div class="env-head">
            <span id="{ckey}-label">{city["flag"]} ☀️ {city["name"]}</span>
            <span class="env-badge" id="{ckey}-phase">DAY</span>
          </div>
          <div class="env-time" id="{ckey}-time">--:--:--</div>
          <div class="env-weather" id="{ckey}-weather">Loading weather...</div>
        </div>
        """)
    return "\n".join(blocks)


def generate_dashboard(conn):
    print("\n[3/3] Generating dashboard with calibrated spot/index quotes & number-only green/red updates...")
    news_seed = fetch_rss_news_seed()
    top30_seed = fetch_top30_us_seed()
    market_seed = fetch_all_market_cards_seed()

    c = conn.cursor()
    c.execute("SELECT * FROM snapshots ORDER BY stmt_date ASC")
    snaps = [dict(zip([col[0] for col in c.description], row)) for row in c.fetchall()]

    if not snaps:
        print("No snapshot records found. Place at least one PDF in 'pdfs' folder.")
        return

    latest_date = snaps[-1]["stmt_date"]
    c.execute("SELECT * FROM holdings WHERE stmt_date = ? ORDER BY mkt_value DESC", (latest_date,))
    latest_holdings = [dict(zip([col[0] for col in c.description], row)) for row in c.fetchall()]

    c.execute("SELECT stmt_date, instrument, mkt_rate, gain_pct, mkt_value FROM holdings ORDER BY stmt_date ASC")
    hist_holdings = [dict(zip([col[0] for col in c.description], row)) for row in c.fetchall()]

    payload = json.dumps({
        "snapshots": snaps,
        "latest_holdings": latest_holdings,
        "history": hist_holdings,
        "news_seed": news_seed,
        "top30_seed": top30_seed,
        "market_seed": market_seed,
        "sidebar_cities": SIDEBAR_CITIES,
    })

    macro_tv_html = "".join([uniform_market_card(cfg) for cfg in MACRO_CARDS])
    macro_index_html = ""
    macro_commodity_html = "".join([uniform_market_card(cfg, "macro-" + cfg["id"]) for cfg in MACRO_CARDS if cfg["id"] in ("mkt-gold", "mkt-silver", "mkt-oil")])
    macro_fx_html = "".join([uniform_market_card(cfg, "macro-" + cfg["id"]) for cfg in MACRO_CARDS if cfg["id"] == "mkt-usdbdt"])
    index_tv_html = "".join([uniform_market_card(cfg) for cfg in NORTH_AMERICA_CARDS])
    asia_tv_html = "".join([uniform_market_card(cfg) for cfg in ASIA_CARDS])
    europe_tv_html = "".join([uniform_market_card(cfg) for cfg in EUROPE_CARDS])
    latam_tv_html = "".join([uniform_market_card(cfg) for cfg in LATAM_CARDS])
    sidebar_cities_html = render_sidebar_city_cards()

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>UCB Capital Market Command Center</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
<style>
  :root {{
    --bg: #0b1120;
    --sidebar: #0f172a;
    --card: #162033;
    --card-2: #1e293b;
    --border: #283548;
    --text: #f1f5f9;
    --muted: #94a3b8;
    --accent: #38bdf8;
    --accent-2: #818cf8;
    --pos: #22c55e;
    --neg: #ef4444;
    --warn: #f59e0b;
    --live-glow: #00ff9d;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    font-size: 15px;
    background: var(--bg);
    color: var(--text);
    display: flex;
    min-height: 100vh;
  }}
  .sidebar {{
    width: 295px;
    background: var(--sidebar);
    border-right: 1px solid var(--border);
    padding: 20px 16px;
    display: flex;
    flex-direction: column;
    gap: 14px;
    position: sticky;
    top: 0;
    height: 100vh;
    overflow-y: auto;
  }}
  .brand {{
    padding: 13px;
    background: linear-gradient(135deg, rgba(56,189,248,0.16), rgba(129,140,248,0.12));
    border: 1px solid rgba(56,189,248,0.3);
    border-radius: 12px;
  }}
  .brand-title {{ font-size: 17px; font-weight: 700; color: var(--accent); }}
  .brand-sub {{ font-size: 12px; color: var(--muted); margin-top: 3px; }}
  .nav-list {{ display: flex; flex-direction: column; gap: 7px; }}
  .nav-btn {{
    background: transparent;
    color: var(--muted);
    border: 1px solid transparent;
    padding: 11px 13px;
    border-radius: 10px;
    text-align: left;
    font-size: 14.5px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.15s ease;
  }}
  .nav-btn:hover {{ background: var(--card-2); color: var(--text); }}
  .nav-btn.active {{
    background: rgba(56,189,248,0.15);
    color: var(--accent);
    border-color: rgba(56,189,248,0.35);
  }}
  .sidebar-filter-box {{
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 12px;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }}
  .sidebar-filter-label {{
    font-size: 11.5px;
    font-weight: 800;
    color: var(--accent);
    letter-spacing: 0.4px;
    text-transform: uppercase;
  }}
  .sidebar-toggle-btn {{
    width: 100%;
    background: rgba(30, 41, 59, 0.95);
    color: #e0f2fe;
    border: 1px solid rgba(56, 189, 248, 0.45);
    border-radius: 9px;
    padding: 9px 11px;
    font-size: 12.5px;
    font-weight: 800;
    cursor: pointer;
    text-align: center;
    transition: all 0.15s ease;
  }}
  .sidebar-toggle-btn:hover {{
    background: rgba(56, 189, 248, 0.22);
    border-color: var(--accent);
  }}
  .sidebar-toggle-btn.mag7-active {{
    background: rgba(129, 140, 248, 0.28);
    color: #eef2ff;
    border-color: #a5b4fc;
  }}
  .env-card {{
    border-radius: 12px;
    padding: 12px 13px;
    transition: all 0.3s ease;
    border: 1px solid var(--border);
  }}
  .env-card.day-mode {{
    background: linear-gradient(135deg, #fef9c3, #bae6fd);
    color: #0f172a;
    border-color: #7dd3fc;
  }}
  .env-card.night-mode {{
    background: linear-gradient(135deg, #0f172a, #1e1b4b);
    color: #f8fafc;
    border-color: #3730a3;
  }}
  .env-head {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 13px;
    font-weight: 800;
    margin-bottom: 3px;
  }}
  .env-badge {{
    font-size: 10.5px;
    padding: 2px 8px;
    border-radius: 999px;
    font-weight: 700;
  }}
  .day-mode .env-badge {{ background: rgba(15,23,42,0.12); color: #0f172a; }}
  .night-mode .env-badge {{ background: rgba(129,140,248,0.22); color: #c7d2fe; }}
  .env-time {{ font-size: 16px; font-weight: 800; letter-spacing: 0.3px; }}
  .env-weather {{ font-size: 12px; margin-top: 3px; font-weight: 600; opacity: 0.95; line-height: 1.35; }}
  .main-wrap {{ flex: 1; display: flex; flex-direction: column; min-width: 0; }}
  .sticky-tickers-wrap {{
    position: sticky;
    top: 0;
    z-index: 500;
    background: #090e1a;
    border-bottom: 1px solid var(--border);
  }}
  .news-ticker-bar {{
    background: #090e1a;
    border-bottom: 1px solid rgba(148, 163, 184, 0.16);
    display: flex;
    align-items: center;
    height: 46px;
    overflow: hidden;
    padding-left: 8px;
    gap: 8px;
  }}
  .mega-ticker-bar {{
    background: #0d1526;
    display: flex;
    align-items: center;
    height: 44px;
    overflow: hidden;
    padding-left: 8px;
    padding-right: 10px;
    gap: 8px;
  }}
  .news-badge {{
    background: radial-gradient(circle at 25% 25%, rgba(255, 255, 255, 0.32), rgba(239, 68, 68, 0.72) 55%, rgba(153, 27, 27, 0.85));
    backdrop-filter: blur(8px);
    -webkit-backdrop-filter: blur(8px);
    color: #ffffff;
    font-size: 11.5px;
    font-weight: 800;
    letter-spacing: 0.5px;
    padding: 0 18px;
    height: 32px;
    border-radius: 999px;
    border: 1px solid rgba(255, 255, 255, 0.35);
    box-shadow: 0 0 16px rgba(248, 113, 113, 0.32), inset 0 1px 2px rgba(255, 255, 255, 0.45);
    display: flex;
    align-items: center;
    white-space: nowrap;
    flex-shrink: 0;
  }}
  .mega-badge {{
    background: radial-gradient(circle at 25% 25%, rgba(255, 255, 255, 0.3), rgba(56, 189, 248, 0.65) 55%, rgba(79, 70, 229, 0.85));
    backdrop-filter: blur(8px);
    -webkit-backdrop-filter: blur(8px);
    color: #ffffff;
    font-size: 11.5px;
    font-weight: 800;
    letter-spacing: 0.5px;
    padding: 0 18px;
    height: 30px;
    border-radius: 999px;
    border: 1px solid rgba(224, 242, 254, 0.4);
    box-shadow: 0 0 16px rgba(56, 189, 248, 0.32), inset 0 1px 2px rgba(255, 255, 255, 0.45);
    display: flex;
    align-items: center;
    white-space: nowrap;
    flex-shrink: 0;
  }}
  .mega-sync-meta {{
    font-size: 11px;
    font-weight: 700;
    color: var(--live-glow);
    white-space: nowrap;
    flex-shrink: 0;
  }}
  .news-marquee-viewport {{
    flex: 1;
    overflow: hidden;
    position: relative;
    height: 100%;
    display: flex;
    align-items: center;
  }}
  .news-marquee-track {{
    display: flex;
    align-items: center;
    gap: 28px;
    white-space: nowrap;
    padding-left: 16px;
    animation: scrollNews 180s linear infinite;
    will-change: transform;
  }}
  .mega-marquee-track {{
    display: flex;
    align-items: center;
    gap: 16px;
    white-space: nowrap;
    padding-left: 16px;
    animation: scrollNews 120s linear infinite;
    will-change: transform;
  }}
  .news-marquee-track.paused,
  .mega-marquee-track.paused {{
    animation-play-state: paused;
  }}
  @keyframes scrollNews {{
    0% {{ transform: translateX(0%); }}
    100% {{ transform: translateX(-50%); }}
  }}
  .news-item {{
    display: inline-flex;
    align-items: center;
    gap: 8px;
    font-size: 13.5px;
    color: var(--text);
    padding: 5px 11px;
    border-radius: 6px;
    background: rgba(30, 41, 59, 0.75);
    border: 1px solid rgba(148, 163, 184, 0.2);
    text-decoration: none;
    transition: background 0.15s ease, border-color 0.15s ease;
  }}
  .news-item:hover {{
    background: rgba(56, 189, 248, 0.16);
    border-color: rgba(56, 189, 248, 0.5);
  }}
  .mega-pill {{
    display: inline-flex;
    align-items: center;
    gap: 7px;
    font-size: 13px;
    font-weight: 700;
    color: var(--text);
    padding: 4px 10px;
    border-radius: 7px;
    background: rgba(30, 41, 59, 0.85);
    border: 1px solid rgba(148, 163, 184, 0.22);
  }}
  .mega-sym {{ color: var(--accent); font-weight: 800; }}
  .mega-name {{ color: var(--muted); font-size: 12px; }}
  .mega-dir.up {{ color: var(--pos); font-weight: 800; }}
  .mega-dir.down {{ color: var(--neg); font-weight: 800; }}
  .mega-dir.flat {{ color: var(--muted); font-weight: 700; }}
  .news-tag {{
    font-size: 11px;
    font-weight: 800;
    padding: 2px 7px;
    border-radius: 999px;
    background: rgba(56, 189, 248, 0.18);
    color: var(--accent);
  }}
  .news-tag.fed {{
    background: rgba(245, 158, 11, 0.26);
    color: #fbbf24;
  }}
  .news-tag.geo {{
    background: rgba(239, 68, 68, 0.24);
    color: #f87171;
  }}
  .news-src {{
    font-size: 12px;
    font-weight: 700;
    color: var(--muted);
  }}
  .main {{ flex: 1; padding: 20px 28px 28px; max-width: 1460px; margin: 0 auto; width: 100%; }}
  .topbar {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 17px 22px;
    margin-bottom: 20px;
  }}
  .topbar h1 {{ margin: 0; font-size: 22px; color: var(--text); }}
  .topbar p {{ margin: 5px 0 0; font-size: 13.5px; color: var(--muted); }}
  .section {{ display: none; }}
  .section.active {{ display: block; }}
  .grid-4 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 15px; margin-bottom: 16px; }}
  .grid-2 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(460px, 1fr)); gap: 16px; margin-bottom: 18px; }}
  .card {{
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 18px;
    margin-bottom: 16px;
  }}
  .card h3 {{ font-size: 14.5px; margin-top: 0; }}
  .tv-card {{
    padding: 13px 14px;
    margin-bottom: 0;
    min-height: 126px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}
  .idx-primary-price {{
    font-size: 20px;
    font-weight: 800;
    color: var(--text);
    letter-spacing: 0.2px;
    line-height: 1.2;
    margin-bottom: 6px;
    transition: color 0.15s ease;
  }}
  .idx-primary-price.move-up {{
    color: #4ade80;
  }}
  .idx-primary-price.move-down {{
    color: #f87171;
  }}
  .idx-uniform-card {{
    gap: 6px;
  }}
  .idx-body-split {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
  }}
  .idx-metrics-col {{
    flex: 1;
    min-width: 0;
  }}
  .idx-map-slot {{
    width: 58px;
    height: 40px;
    flex-shrink: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 8px;
    background: rgba(15, 23, 42, 0.65);
    border: 1px solid rgba(148, 163, 184, 0.18);
    padding: 3px;
  }}
  .region-map-svg {{
    width: 100%;
    height: 100%;
    fill: rgba(56, 189, 248, 0.34);
    stroke: rgba(125, 211, 252, 0.85);
    stroke-width: 1.4;
    color: rgba(125, 211, 252, 0.85);
  }}
  .idx-delta-row {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    font-size: 12.5px;
    font-weight: 700;
    padding-top: 6px;
    border-top: 1px solid rgba(148, 163, 184, 0.14);
  }}
  .idx-delta-val.up {{ color: var(--pos); }}
  .idx-delta-val.down {{ color: var(--neg); }}
  .idx-delta-val.sync {{ color: var(--muted); }}
  .idx-meta-time {{
    font-size: 10.5px;
    font-weight: 600;
    color: var(--muted);
  }}
  .tv-mini-label {{
    font-size: 11.5px;
    font-weight: 700;
    color: var(--accent);
    text-transform: uppercase;
    letter-spacing: 0.3px;
    margin-bottom: 4px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 6px;
  }}
  .tv-title-group {{
    display: inline-flex;
    align-items: center;
    gap: 5px;
    min-width: 0;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }}
  .region-chip {{
    font-size: 12px;
    font-weight: 800;
    color: #f8fafc;
    flex-shrink: 0;
  }}
  .tv-sym-tag {{
    font-size: 10.5px;
    color: var(--muted);
    font-weight: 600;
    flex-shrink: 0;
  }}
  .mkt-status-pill {{
    display: inline-flex;
    align-items: center;
    gap: 5px;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 0.5px;
    padding: 2px 7px;
    border-radius: 999px;
    flex-shrink: 0;
  }}
  .mkt-status-pill.is-live {{
    color: var(--live-glow);
    background: rgba(0, 255, 157, 0.12);
    border: 1px solid rgba(0, 255, 157, 0.45);
  }}
  .mkt-status-pill.is-live .mkt-status-dot {{
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: var(--live-glow);
    box-shadow: 0 0 8px var(--live-glow), 0 0 14px rgba(56, 189, 248, 0.75);
    animation: liveBlink 1.1s infinite ease-in-out;
  }}
  .mkt-status-pill.is-closed {{
    color: #ff5c77;
    background: rgba(239, 68, 68, 0.15);
    border: 1px solid rgba(239, 68, 68, 0.45);
  }}
  .mkt-status-pill.is-closed .mkt-status-dot {{
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: #ef4444;
    box-shadow: 0 0 6px rgba(239, 68, 68, 0.8);
  }}
  @keyframes liveBlink {{
    0%, 100% {{ opacity: 1; transform: scale(1); }}
    50% {{ opacity: 0.25; transform: scale(0.75); }}
  }}
  .card-header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px;
    margin-bottom: 12px;
  }}
  .viz-controls {{ display: inline-flex; flex-wrap: wrap; gap: 6px; align-items: center; }}
  .viz-controls .zoom-btn {{ padding: 5px 8px; font-size: 11.5px; }}
  .heatmap-viewport {{ overflow: auto; width: 100%; }}
  #heatmapMatrix {{ transform-origin: top left; }}
  .zoom-companion {{ max-height: 22vh; overflow: auto; margin-bottom: 12px; }}
  .zoom-canvas-wrap {{ flex: 1; position: relative; min-height: 0; overflow: auto; }}
  #zoomCanvas {{ transform-origin: top left; }}
  .card-header h3 {{ margin: 0; font-size: 14.5px; color: var(--muted); text-transform: uppercase; letter-spacing: 0.5px; }}
  .zoom-btn {{
    background: var(--card-2);
    color: var(--accent);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 6px 11px;
    font-size: 12.5px;
    font-weight: 700;
    cursor: pointer;
  }}
  .zoom-btn:hover {{ background: rgba(56,189,248,0.18); }}
  .kpi-val {{ font-size: 24px; font-weight: 700; }}
  .kpi-sub {{ font-size: 13px; color: var(--muted); margin-top: 6px; }}
  .pos {{ color: var(--pos); }}
  .neg {{ color: var(--neg); }}
  .heatmap-matrix {{
    display: grid;
    grid-template-columns: repeat(12, 1fr);
    gap: 7px;
  }}
  .hm-cell {{
    border-radius: 8px;
    padding: 11px;
    border: 1px solid rgba(255,255,255,0.1);
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    min-height: 92px;
    transition: transform 0.12s ease;
  }}
  .hm-cell:hover {{ transform: scale(1.015); }}
  .hm-top {{ display: flex; justify-content: space-between; align-items: center; font-size: 14px; font-weight: 700; }}
  .hm-val {{ font-size: 16.5px; font-weight: 800; margin: 4px 0; }}
  .hm-sub {{ font-size: 12px; opacity: 0.94; }}
  .bar-row {{ display: flex; align-items: center; gap: 10px; margin-bottom: 9px; font-size: 13.5px; }}
  .bar-label {{ width: 115px; font-weight: 600; }}
  .bar-track {{ flex: 1; height: 11px; background: var(--card-2); border-radius: 999px; overflow: hidden; }}
  .bar-fill {{ height: 100%; border-radius: 999px; }}
  .controls {{ display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 14px; }}
  .macro-filter-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 12px; align-items: end; }}
  .macro-filter-field {{ display: flex; flex-direction: column; gap: 6px; color: var(--muted); font-size: 12px; font-weight: 700; }}
  .macro-filter-field select {{ width: 100%; min-height: 38px; }}
  .macro-filter-actions {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }}
  .macro-filter-status {{ margin: 12px 0 0; color: var(--muted); font-size: 12.5px; line-height: 1.5; }}
  .macro-section-toggle {{ margin-left: auto; flex-shrink: 0; }}
  #tab-macro [data-macro-section] {{ transform-origin: top left; }}
  input, select {{
    background: var(--card-2);
    color: var(--text);
    border: 1px solid var(--border);
    padding: 8px 13px;
    border-radius: 8px;
    font-size: 14px;
  }}
  table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
  th, td {{ padding: 11px; border-bottom: 1px solid var(--border); text-align: right; }}
  th:first-child, td:first-child, th:nth-child(2), td:nth-child(2) {{ text-align: left; }}
  th {{ background: var(--card-2); color: var(--muted); font-size: 13px; }}
  .zoom-modal {{
    display: none;
    position: fixed;
    inset: 0;
    background: rgba(2, 6, 23, 0.88);
    z-index: 9999;
    padding: 24px;
    align-items: center;
    justify-content: center;
  }}
  .zoom-modal.open {{ display: flex; }}
  .zoom-box {{
    width: 92vw;
    max-width: 1320px;
    height: 82vh;
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 20px;
    display: flex;
    flex-direction: column;
  }}
  .zoom-bar {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 12px;
  }}
  .zoom-bar h2 {{ margin: 0; font-size: 18px; color: var(--accent); }}
  .zoom-actions {{ display: flex; gap: 8px; }}
  .zoom-canvas-wrap {{ flex: 1; position: relative; min-height: 0; }}
  @media (max-width: 900px) {{
    body {{ flex-direction: column; }}
    .sidebar {{ width: 100%; height: auto; position: relative; }}
    .heatmap-matrix {{ grid-template-columns: repeat(2, 1fr); }}
  }}
</style>
</head>
<body>

<aside class="sidebar">
  <div class="brand">
    <div class="brand-title">Capital Market BD</div>
    <div class="brand-sub">UCB Portfolio Intelligence (v5.19 Spot & Index Sync)</div>
  </div>

  <div class="nav-list">
    <button class="nav-btn active" onclick="showTab('overview', this)">Overview & Trends</button>
    <button class="nav-btn" onclick="showTab('macro', this)">Macro & Global Indices</button>
    <button class="nav-btn" onclick="showTab('heatmap', this)">Heatmap & Risk</button>
    <button class="nav-btn" onclick="showTab('holdings', this)">Holdings & Price Gap</button>
    <button class="nav-btn" onclick="showTab('capital', this)">Capital & Dividend</button>
  </div>

  <div class="sidebar-filter-box">
    <div class="sidebar-filter-label">US Equity Ticker Filter</div>
    <button class="sidebar-toggle-btn" id="mag7ToggleBtn" onclick="toggleMag7Mode()">MAG-7 ONLY / TOP 30</button>
  </div>

{sidebar_cities_html}
</aside>

<div class="main-wrap">
  <div class="sticky-tickers-wrap">
    <div class="news-ticker-bar" id="newsTickerBar">
      <div class="news-badge" id="newsBadge">FED & RATES FIRST • GEO</div>
      <div class="news-marquee-viewport">
        <div class="news-marquee-track" id="newsTrack"></div>
      </div>
    </div>
    <div class="mega-ticker-bar" id="megaTickerBar">
      <div class="mega-badge" id="megaBadge">MAG-7 / TOP 30</div>
      <span class="mega-sync-meta" id="megaSyncMeta">LIVE FEED • AUTO 2S</span>
      <div class="news-marquee-viewport">
        <div class="mega-marquee-track" id="megaTrack"></div>
      </div>
    </div>
  </div>

  <main class="main">
    <header class="topbar">
      <div>
        <h1 id="main-title">Capital Market & Portfolio Command Center</h1>
        <p id="main-sub">Loading portfolio snapshots...</p>
      </div>
    </header>

    <section id="tab-overview" class="section active">
      <div class="grid-4" id="macro-row">{macro_tv_html}</div>
      <div class="grid-4" id="index-row">{index_tv_html}</div>
      <div class="grid-4" id="asia-row">{asia_tv_html}</div>
      <div class="grid-4" id="europe-row">{europe_tv_html}</div>
      <div class="grid-4" id="latam-row">{latam_tv_html}</div>
      <div class="grid-4" id="kpi-row"></div>
      <div class="grid-2">
        <div class="card">
          <div class="card-header">
            <h3>Portfolio Market Value vs Total Cost Trend</h3>
            <button class="zoom-btn" onclick="openZoom('trendChart', 'Portfolio Market Value vs Total Cost Trend')">Zoom Out / Expand</button>
          </div>
          <canvas id="trendChart" height="145"></canvas>
        </div>
        <div class="card">
          <div class="card-header">
            <h3>Unrealized Gain / Loss Trajectory (BDT)</h3>
            <button class="zoom-btn" onclick="openZoom('gainChart', 'Unrealized Gain / Loss Trajectory (BDT)')">Zoom Out / Expand</button>
          </div>
          <canvas id="gainChart" height="145"></canvas>
        </div>
      </div>
      <div class="grid-2">
        <div class="card">
          <div class="card-header">
            <h3>Allocation by Instrument (Market Value)</h3>
            <button class="zoom-btn" onclick="openZoom('allocChart', 'Allocation by Instrument (Market Value)')">Zoom Out / Expand</button>
          </div>
          <canvas id="allocChart" height="155"></canvas>
        </div>
        <div class="card">
          <div class="card-header">
            <h3>Instrument Price History: <select id="stockSelect"></select></h3>
            <button class="zoom-btn" onclick="openZoom('stockChart', 'Instrument Price History')">Zoom Out / Expand</button>
          </div>
          <canvas id="stockChart" height="155"></canvas>
        </div>
      </div>
    </section>

    <section id="tab-macro" class="section">

      <div class="card">
        <div class="card-header"><h2>Macro &amp; Global Markets Intelligence</h2></div>
        <p>Global Indices &bull; Commodities &bull; FX &bull; Economic Indicators &bull; Market Trends</p>
        <p>Coverage is being built in stages. Values are shown only when a source and its data can be verified.</p>
      </div>

      <div class="card" id="macro-filter-panel">
        <div class="card-header"><h3>Macro Intelligence Filters</h3></div>
        <div class="macro-filter-grid">
          <label class="macro-filter-field" for="macroRegionFilter">Region
            <select id="macroRegionFilter">
              <option value="ALL">All Regions</option>
              <option value="South Asia">South Asia</option>
              <option value="North America">North America</option>
              <option value="Europe">Europe</option>
              <option value="Latin America">Latin America</option>
              <option value="East Asia">East Asia</option>
              <option value="Middle East &amp; Africa">Middle East &amp; Africa</option>
            </select>
          </label>
          <label class="macro-filter-field" for="macroCountryFilter">Country
            <select id="macroCountryFilter"><option value="ALL">All Countries</option></select>
          </label>
          <label class="macro-filter-field" for="macroSectionFilter">Macro Section
            <select id="macroSectionFilter">
              <option value="ALL">All 12 Sections</option>
              <option value="1">1. Global Economic Overview</option>
              <option value="2">2. Commodity Intelligence</option>
              <option value="3">3. Futures &amp; Forecast Center</option>
              <option value="4">4. USD &amp; Currency Intelligence</option>
              <option value="5">5. Central Bank &amp; Fed Decisions</option>
              <option value="6">6. Global Bond &amp; Debt Intelligence</option>
              <option value="7">7. Country &amp; Regional Economic Intelligence</option>
              <option value="8">8. Bangladesh Economic Intelligence</option>
              <option value="9">9. Portfolio Intelligence &amp; Investment Impact</option>
              <option value="10">10. Global Risk &amp; Market Sentiment</option>
              <option value="11">11. Historical Data &amp; Forecast Engine</option>
              <option value="12">12. Data Sources &amp; Freshness Monitor</option>
            </select>
          </label>
          <div class="macro-filter-actions">
            <button class="zoom-btn" type="button" onclick="applyMacroFilters()">Apply Filters</button>
            <button class="zoom-btn" type="button" onclick="resetMacroFilters()">Reset Filters</button>
            <button class="zoom-btn" type="button" onclick="setMacroSectionsExpanded(true)">Expand All</button>
            <button class="zoom-btn" type="button" onclick="setMacroSectionsExpanded(false)">Collapse All</button>
          </div>
        </div>
        <p class="macro-filter-status" id="macroFilterStatus" role="status" aria-live="polite">Coverage selection only. Verified country-level economic series are not connected.</p>
      </div>

      <div class="card" data-macro-section="1">
        <div class="card-header"><h3>1. Global Economic Overview</h3></div>
        <p>UNAVAILABLE ? Verified global macroeconomic series are not yet connected.</p>
        <p>Planned coverage: GDP, inflation, employment, policy rates and economic growth.</p>
      </div>

      <div class="card" data-macro-section="2">
        <div class="card-header"><h3>2. Commodity Intelligence</h3></div>
        <p>Existing configured commodity cards are retained. Provider observation timestamps are not independently verified.</p>
        <div class="grid-4">
          {macro_commodity_html}
          <div class="card"><h3>Brent Crude Oil</h3><h2>UNAVAILABLE</h2><p>Verified provider feed not connected</p></div>
        </div>
      </div>

      <div class="card" data-macro-section="3">
        <div class="card-header"><h3>3. Futures &amp; Forecast Center</h3></div>
        <p>NOT CONNECTED ? Verified exchange-listed futures contracts and forecast sources have not yet been integrated.</p>
        <p>Futures, published forecasts, internal models and scenarios will be kept separate.</p>
      </div>

      <div class="card" data-macro-section="4">
        <div class="card-header"><h3>4. USD &amp; Currency Intelligence</h3></div>
        <p>Existing USD/BDT card is retained. Other currency pairs remain unavailable until verified feeds are connected.</p>
        <div class="grid-4">
          {macro_fx_html}
          <div class="card"><h3>USD/CAD</h3><h2>UNAVAILABLE</h2><p>Verified provider feed not connected</p></div>
          <div class="card"><h3>EUR/USD</h3><h2>UNAVAILABLE</h2><p>Verified provider feed not connected</p></div>
          <div class="card"><h3>GBP/USD</h3><h2>UNAVAILABLE</h2><p>Verified provider feed not connected</p></div>
          <div class="card"><h3>USD/JPY</h3><h2>UNAVAILABLE</h2><p>Verified provider feed not connected</p></div>
          <div class="card"><h3>US Dollar Index (DXY)</h3><h2>UNAVAILABLE</h2><p>Verified provider feed not connected</p></div>
        </div>
      </div>

      <div class="card" data-macro-section="5">
        <div class="card-header"><h3>5. Central Bank &amp; Fed Decision Intelligence</h3></div>
        <p>NOT CONNECTED ? Official central-bank decisions, policy statements and rate history are not yet integrated.</p>
      </div>

      <div class="card" data-macro-section="6">
        <div class="card-header"><h3>6. Global Bond &amp; Debt Intelligence</h3></div>
        <p>NOT CONNECTED ? Verified government bond yields, yield curves and debt series are not yet integrated.</p>
      </div>

      <div class="card" data-macro-section="7">
        <div class="card-header"><h3>7. Country &amp; Regional Economic Intelligence</h3></div>
        <p>NOT CONNECTED ? Country-level comparisons require verified official data and confirmed series coverage.</p>
        <p>The planned country list represents target coverage, not confirmed data availability.</p>
      </div>

      <div class="card" data-macro-section="8">
        <div class="card-header"><h3>8. Bangladesh Economic Intelligence</h3></div>
        <p>NOT CONNECTED ? Verified Bangladesh macroeconomic indicators and official source series are not yet integrated.</p>
      </div>

      <div class="card" data-macro-section="9">
        <div class="card-header"><h3>9. Portfolio Intelligence &amp; Investment Impact</h3></div>
        <p>NOT CONNECTED ? Portfolio exposure analysis is pending actual database schema inspection and verified instrument mapping.</p>
        <p>No company sector, country exposure or portfolio impact has been assumed.</p>
      </div>

      <div class="card" data-macro-section="10">
        <div class="card-header"><h3>10. Global Risk &amp; Market Sentiment</h3></div>
        <p>NOT CONNECTED ? Verified global risk indicators and sourced market sentiment data are not yet integrated.</p>
      </div>

      <div class="card" data-macro-section="11">
        <div class="card-header"><h3>11. Historical Data &amp; Forecast Engine</h3></div>
        <p>NOT CONNECTED ? Verified historical series are required before charts, comparisons or forecast calculations can be presented.</p>
        <p>Actual observations, forecasts and scenarios will remain clearly distinguished.</p>
      </div>

      <div class="card" data-macro-section="12">
        <div class="card-header"><h3>12. Data Sources &amp; Freshness Monitor</h3></div>
        <div class="grid-4">
          <div class="card"><h3>Configured Quote Endpoint</h3><h2>EXISTS</h2><p>/api/macro-quotes</p></div>
          <div class="card"><h3>Provider Observation Time</h3><h2>UNVERIFIED</h2><p>Not independently confirmed</p></div>
          <div class="card"><h3>Historical / Official Sources</h3><h2>NOT CONNECTED</h2><p>Integration pending</p></div>
          <div class="card"><h3>Data Quality</h3><h2>NOT VERIFIED</h2><p>Source-level validation pending</p></div>
        </div>
        <p>Local fetch time is not treated as provider observation time. A configured endpoint does not by itself prove a verified live feed.</p>
      </div>

    </section>

    <section id="tab-heatmap" class="section">
      <div class="card">
        <div class="card-header">
          <h3>Portfolio Return & Weight Heatmap (Size = Weight %, Color = % Return)</h3>
          <div class="viz-controls" id="heatmapZoomControls">
            <button class="zoom-btn" type="button" onclick="changeHeatmapZoom(0.1)">Zoom +</button>
            <button class="zoom-btn" type="button" onclick="changeHeatmapZoom(-0.1)">Zoom −</button>
            <button class="zoom-btn" type="button" onclick="resetHeatmapZoom()">Reset</button>
          </div>
        </div>
        <div class="heatmap-viewport"><div class="heatmap-matrix" id="heatmapMatrix"></div></div>
      </div>
      <div class="grid-2">
        <div class="card">
          <div class="card-header">
            <h3>Top Gainers vs Top Losers (% Return)</h3>
            <button class="zoom-btn" onclick="openZoom('moversChart', 'Top Gainers vs Top Losers (% Return)')">Zoom Out / Expand</button>
          </div>
          <div id="moversList"></div>
          <canvas id="moversChart" height="110" style="margin-top:12px;"></canvas>
        </div>
        <div class="card">
          <div class="card-header">
            <h3>Segment Exposure (Marginable vs Non-Marginable)</h3>
            <button class="zoom-btn" onclick="openZoom('segmentChart', 'Segment Exposure (Marginable vs Non-Marginable)')">Zoom Out / Expand</button>
          </div>
          <div id="segmentSummary"></div>
          <canvas id="segmentChart" height="140"></canvas>
        </div>
      </div>
    </section>

    <section id="tab-holdings" class="section">
      <div class="card">
        <div class="card-header">
          <h3>Dynamic Holdings & Cost-vs-Market Gap Analysis</h3>
        </div>
        <div class="controls">
          <input type="text" id="searchInput" placeholder="Search ticker (e.g. BRACBANK, ICB)...">
          <select id="catFilter">
            <option value="ALL">All Categories</option>
            <option value="Marginable">Marginable</option>
            <option value="Non Marginable">Non Marginable</option>
          </select>
        </div>
        <div style="overflow-x:auto;">
          <table id="holdingsTable">
            <thead>
              <tr>
                <th>Instrument</th><th>Category</th><th>Qty</th><th>Avg Cost</th>
                <th>Mkt Rate</th><th>Change vs Previous Statement %</th><th>Price Gap %</th><th>Total Cost</th>
                <th>Mkt Value</th><th>Gain / Loss</th><th>Return %</th><th>Weight %</th>
              </tr>
            </thead>
            <tbody></tbody>
          </table>
        </div>
      </div>
    </section>

    <section id="tab-capital" class="section">
      <div class="grid-4" id="cap-kpi-row"></div>
      <div class="card">
        <div class="card-header">
          <h3>Net Deposit & Total Equity Over Statements</h3>
          <button class="zoom-btn" onclick="openZoom('capitalChart', 'Net Deposit & Total Equity Over Statements')">Zoom Out / Expand</button>
        </div>
        <canvas id="capitalChart" height="130"></canvas>
      </div>
    </section>
  </main>
</div>

<div class="zoom-modal" id="zoomModal">
  <div class="zoom-box">
    <div class="zoom-bar">
      <h2 id="zoomTitle">Expanded Chart</h2>
      <div class="zoom-actions">
        <button class="zoom-btn" type="button" onclick="changeModalZoom(0.1)">Zoom +</button>
        <button class="zoom-btn" type="button" onclick="changeModalZoom(-0.1)">Zoom −</button>
        <button class="zoom-btn" type="button" onclick="resetZoomScale()">Reset</button>
        <button class="zoom-btn" onclick="closeZoom()">Close (X)</button>
      </div>
    </div>
    <div class="zoom-companion" id="zoomCompanion"></div>
    <div class="zoom-canvas-wrap">
      <canvas id="zoomCanvas"></canvas>
    </div>
  </div>
</div>

<script>
const DATA = {payload};
const snaps = DATA.snapshots;
const latest = snaps[snaps.length - 1];
const holdings = DATA.latest_holdings;
const sidebarCities = DATA.sidebar_cities || [];
let marketQuoteState = JSON.parse(JSON.stringify(DATA.market_seed || {{}}));
const chartsMap = {{}};
let zoomChartInstance = null;
let isSyncingMarketCards = false;

const fmt = n => "BDT " + Number(n || 0).toLocaleString("en-US", {{minimumFractionDigits: 2, maximumFractionDigits: 2}});
const retPct = latest.total_cost ? ((latest.unrealized_gain / latest.total_cost) * 100).toFixed(2) : "0.00";

document.getElementById("main-sub").innerText =
  `Investor: SAIFUL QUADIR (21129) | Latest Statement: ${{latest.stmt_date}} | Snapshots Tracked: ${{snaps.length}} | Holdings: ${{holdings.length}}`;

function isMarketOpenNow(sessionType) {{
  if (sessionType === "24H") return true;
  const now = new Date();
  const getParts = (tz) => {{
    const p = new Intl.DateTimeFormat("en-US", {{
      timeZone: tz, weekday: "short", hour: "2-digit", minute: "2-digit", hour12: false
    }}).formatToParts(now);
    const wd = p.find(x => x.type === "weekday")?.value || "Mon";
    const h = Number(p.find(x => x.type === "hour")?.value || 0);
    const m = Number(p.find(x => x.type === "minute")?.value || 0);
    return {{ wd, mins: h * 60 + m }};
  }};
  const isWeekend = (wd) => wd === "Sat" || wd === "Sun";

  if (sessionType === "US" || sessionType === "CA") {{
    const {{ wd, mins }} = getParts("America/New_York");
    return !isWeekend(wd) && mins >= 570 && mins <= 960;
  }}
  if (sessionType === "KR") {{
    const {{ wd, mins }} = getParts("Asia/Seoul");
    return !isWeekend(wd) && mins >= 540 && mins <= 930;
  }}
  if (sessionType === "TW") {{
    const {{ wd, mins }} = getParts("Asia/Taipei");
    return !isWeekend(wd) && mins >= 540 && mins <= 810;
  }}
  if (sessionType === "HK") {{
    const {{ wd, mins }} = getParts("Asia/Hong_Kong");
    return !isWeekend(wd) && mins >= 570 && mins <= 960;
  }}
  if (sessionType === "CN") {{
    const {{ wd, mins }} = getParts("Asia/Shanghai");
    return !isWeekend(wd) && ((mins >= 570 && mins <= 690) || (mins >= 780 && mins <= 900));
  }}
  if (sessionType === "UK") {{
    const {{ wd, mins }} = getParts("Europe/London");
    return !isWeekend(wd) && mins >= 480 && mins <= 990;
  }}
  if (sessionType === "EU") {{
    const {{ wd, mins }} = getParts("Europe/Berlin");
    return !isWeekend(wd) && mins >= 540 && mins <= 1050;
  }}
  if (sessionType === "BR") {{
    const {{ wd, mins }} = getParts("America/Sao_Paulo");
    return !isWeekend(wd) && mins >= 600 && mins <= 1050;
  }}
  if (sessionType === "MX") {{
    const {{ wd, mins }} = getParts("America/Mexico_City");
    return !isWeekend(wd) && mins >= 510 && mins <= 900;
  }}
  if (sessionType === "CL") {{
    const {{ wd, mins }} = getParts("America/Santiago");
    return !isWeekend(wd) && mins >= 570 && mins <= 960;
  }}
  if (sessionType === "AR") {{
    const {{ wd, mins }} = getParts("America/Argentina/Buenos_Aires");
    return !isWeekend(wd) && mins >= 660 && mins <= 1020;
  }}
  return false;
}}

function updateMarketStatusBadges() {{
  document.querySelectorAll(".mkt-status-pill").forEach(pill => {{
    const sType = pill.getAttribute("data-session") || "24H";
    const open = isMarketOpenNow(sType);
    const txtEl = pill.querySelector(".mkt-status-text");
    pill.classList.toggle("is-live", open);
    pill.classList.toggle("is-closed", !open);
    if (txtEl) txtEl.innerText = open ? "LIVE" : "CLOSED";
  }});
}}
updateMarketStatusBadges();
setInterval(updateMarketStatusBadges, 2000);

async function postTvScanEndpoint(endpointUrl, tvTickers) {{
  if (!Array.isArray(tvTickers) || !tvTickers.length) return {{}};
  try {{
    const res = await fetch(endpointUrl, {{
      method: "POST",
      headers: {{ "Content-Type": "application/json" }},
      body: JSON.stringify({{
        symbols: {{ tickers: [...new Set(tvTickers)], query: {{ types: [] }} }},
        columns: ["close", "change", "change_abs", "prev_close_price"]
      }}),
      cache: "no-store"
    }});
    if (!res.ok) return {{}};
    const j = await res.json();
    const map = {{}};
    (j?.data || []).forEach(row => {{
      const s = row?.s;
      const d = row?.d || [];
      if (s && typeof d[0] === "number" && d[0] > 0) {{
        const closeP = Number(d[0]);
        const pct = typeof d[1] === "number" ? Number(d[1].toFixed(2)) : 0;
        const diff = typeof d[2] === "number" ? Number(d[2].toFixed(4)) : Number(((closeP * pct) / 100).toFixed(4));
        const prevC = typeof d[3] === "number" && d[3] > 0 ? Number(d[3]) : Number((closeP - diff).toFixed(4));
        map[s] = {{ price: closeP, prev_close: prevC, diff, pct, source: "TV_SCAN" }};
      }}
    }});
    return map;
  }} catch (_) {{
    return {{}};
  }}
}}

async function fetchTvScannerBatch(tvTickers) {{
  if (!Array.isArray(tvTickers) || !tvTickers.length) return {{}};
  const merged = {{}};
  const endpoints = [
    "https://scanner.tradingview.com/global/scan",
    "https://scanner.tradingview.com/america/scan",
    "https://scanner.tradingview.com/forex/scan",
    "https://scanner.tradingview.com/cfd/scan"
  ];
  for (const ep of endpoints) {{
    const missing = tvTickers.filter(t => !merged[t]);
    if (!missing.length) break;
    const part = await postTvScanEndpoint(ep, missing);
    Object.assign(merged, part);
  }}
  return merged;
}}

async function fetchYahooV8ChartSingle(yfSymbol) {{
  if (!yfSymbol) return null;
  try {{
    const url = `https://query1.finance.yahoo.com/v8/finance/chart/${{encodeURIComponent(yfSymbol)}}?range=1d&interval=1m&_t=${{Date.now()}}`;
    const res = await fetch(url, {{ cache: "no-store" }});
    if (!res.ok) return null;
    const j = await res.json();
    const meta = j?.chart?.result?.[0]?.meta;
    const cur = Number(meta?.regularMarketPrice);
    const prevRaw = meta?.previousClose ?? meta?.chartPreviousClose;
    const prev = Number(prevRaw);
    if (Number.isFinite(cur) && cur > 0) {{
      const prevValid = Number.isFinite(prev) && prev > 0 ? prev : cur;
      const diff = Number((cur - prevValid).toFixed(4));
      const pct = prevValid > 0 ? Number(((diff / prevValid) * 100).toFixed(2)) : 0;
      return {{ price: cur, prev_close: prevValid, diff, pct, source: "YF_V8" }};
    }}
    return null;
  }} catch (_) {{
    return null;
  }}
}}

async function fetchYahooQuoteBatch(yfSymbols) {{
  const clean = [...new Set((yfSymbols || []).filter(Boolean))];
  if (!clean.length) return {{}};
  const map = {{}};
  try {{
    const url = `https://query1.finance.yahoo.com/v7/finance/quote?symbols=${{encodeURIComponent(clean.join(","))}}&_t=${{Date.now()}}`;
    const res = await fetch(url, {{ cache: "no-store" }});
    if (res.ok) {{
      const j = await res.json();
      (j?.quoteResponse?.result || []).forEach(r => {{
        const sym = r?.symbol;
        const cur = Number(r?.regularMarketPrice);
        const prev = Number(r?.regularMarketPreviousClose);
        const chgAbs = Number(r?.regularMarketChange);
        const chgPct = Number(r?.regularMarketChangePercent);
        if (sym && Number.isFinite(cur) && cur > 0) {{
          const prevValid = Number.isFinite(prev) && prev > 0 ? prev : cur;
          const diff = Number.isFinite(chgAbs) ? Number(chgAbs.toFixed(4)) : Number((cur - prevValid).toFixed(4));
          const pct = Number.isFinite(chgPct) ? Number(chgPct.toFixed(2)) : (prevValid > 0 ? Number(((diff / prevValid) * 100).toFixed(2)) : 0);
          map[sym] = {{ price: cur, prev_close: prevValid, diff, pct, source: "YF_V7" }};
        }}
      }});
    }}
  }} catch (_) {{}}

  const missing = clean.filter(s => !map[s]);
  if (missing.length) {{
    const v8Pairs = await Promise.all(
      missing.map(async sym => [sym, await fetchYahooV8ChartSingle(sym)])
    );
    v8Pairs.forEach(([sym, q]) => {{
      if (q) map[sym] = q;
    }});
  }}
  return map;
}}

function applyNumberColorOnly(priceEl, isOpen, moveDir) {{
  if (!priceEl) return;
  priceEl.classList.remove("move-up", "move-down");
  if (!isOpen || !moveDir) return;
  priceEl.classList.add(moveDir === "up" ? "move-up" : "move-down");
}}

async function syncMacroCards() {{
  const ids = ["mkt-gold", "mkt-silver", "mkt-oil", "mkt-usdbdt"];
  try {{
    const response = await fetch("/api/macro-quotes?_t=" + Date.now(), {{ cache: "no-store" }});
    if (!response.ok) throw new Error("Macro API unavailable");
    const quotes = await response.json();

    ids.forEach(id => {{
      const old = marketQuoteState[id] || {{ id }};
      const q = quotes[id] || {{}};
      marketQuoteState[id] = {{
        ...old,
        ...q,
        id,
        hasLiveQuote: q.hasLiveQuote === true && Number(q.price) > 0,
        price: q.hasLiveQuote === true ? q.price : null
      }};
    }});
  }} catch (_) {{
    ids.forEach(id => {{
      const old = marketQuoteState[id] || {{ id }};
      marketQuoteState[id] = {{ ...old, price: null, hasLiveQuote: false, updatedAt: "", providerTimestamp: null, freshnessStatus: "UNAVAILABLE" }};
    }});
  }}
  paintAllMarketCards();
}}

function paintAllMarketCards() {{
  Object.values(marketQuoteState).forEach(st => {{
    const cardEls = [document.getElementById(st.id), document.getElementById("macro-" + st.id)].filter(Boolean);
    if (!cardEls.length) return;
    cardEls.forEach(cardEl => {{
    const priceEl = cardEl.querySelector('[data-role="price"]');
    const deltaEl = cardEl.querySelector('[data-role="delta"]');
    const metaEl = cardEl.querySelector('[data-role="meta"]');
    const isOpen = isMarketOpenNow(st.session || "US");
    const dec = Number(st.decimals || 2);

    const cur = Number(st.price);
    if (!st.hasLiveQuote || !Number.isFinite(cur) || cur <= 0) {{
      const isMacro = ["mkt-gold", "mkt-silver", "mkt-oil", "mkt-usdbdt"].includes(st.id);
      priceEl.innerText = isMacro ? "UNAVAILABLE" : "SYNCING...";
      deltaEl.innerText = isMacro ? "No verified provider quote" : (isOpen ? "Awaiting live tick" : "Awaiting last close");
      deltaEl.className = "idx-delta-val sync";
      metaEl.innerText = isMacro ? "NO LIVE FEED" : (isOpen ? "OPEN - NO VERIFIED QUOTE" : "CLOSED - NO VERIFIED LAST CLOSE");
      applyNumberColorOnly(priceEl, false, "");
      return;
    }}

    const diffVal = Number(st.diff || 0);
    const pctVal = Number(st.pct || 0);
    const isUp = diffVal >= 0;
    const activeDir = st.lastMoveDir || (isUp ? "up" : "down");

    priceEl.innerText = cur.toLocaleString("en-US", {{ minimumFractionDigits: dec, maximumFractionDigits: dec }});
    deltaEl.innerText = `${{isUp ? "+" : ""}}${{diffVal.toFixed(dec)}} (${{isUp ? "+" : ""}}${{pctVal.toFixed(2)}}%)`;
    deltaEl.className = `idx-delta-val ${{isUp ? "up" : "down"}}`;
    metaEl.innerText = st.hasLiveQuote ? `SOURCE: ${{st.source || "UNKNOWN"}} | FETCHED: ${{st.updatedAt || "TIME UNAVAILABLE"}} | PROVIDER TIME: NOT VERIFIED` : "UNAVAILABLE | NO VERIFIED PROVIDER QUOTE";

    applyNumberColorOnly(priceEl, isOpen, isOpen ? activeDir : "");
    }});
  }});
}}

async function syncAllMarketCards() {{
  if (isSyncingMarketCards) return;
  isSyncingMarketCards = true;
  try {{
    const liveEntries = Object.entries(marketQuoteState).filter(([, st]) => !["mkt-gold", "mkt-silver", "mkt-oil", "mkt-usdbdt"].includes(st.id) && isMarketOpenNow(st.session || "US"));
    if (!liveEntries.length) {{
      paintAllMarketCards();
      return;
    }}

    const tvList = liveEntries.map(([, x]) => x.tv).filter(Boolean);
    const yfList = liveEntries.map(([, x]) => x.yf).filter(Boolean);
    const [tvMap, yfMap] = await Promise.all([
      fetchTvScannerBatch(tvList),
      fetchYahooQuoteBatch(yfList)
    ]);

    const nowStamp = new Date().toLocaleTimeString("en-US", {{ timeZone: "America/New_York", hour12: true }});

    liveEntries.forEach(([id, st]) => {{
      const tvQ = tvMap[st.tv];
      const yfQ = yfMap[st.yf];
      const q = (tvQ && Math.abs(tvQ.pct) <= 35)
        ? tvQ
        : ((yfQ && Math.abs(yfQ.pct) <= 35) ? yfQ : null);

      if (q) {{
        const oldPrice = Number(st.price);
        const newPrice = Number(q.price);
        let moveDir = st.lastMoveDir || "";
        if (Number.isFinite(oldPrice) && oldPrice > 0 && Number.isFinite(newPrice) && newPrice > 0) {{
          if (newPrice > oldPrice) moveDir = "up";
          else if (newPrice < oldPrice) moveDir = "down";
          else if (Number(q.diff) > Number(st.diff || 0)) moveDir = "up";
          else if (Number(q.diff) < Number(st.diff || 0)) moveDir = "down";
          else if (!moveDir) moveDir = Number(q.diff) >= 0 ? "up" : "down";
        }} else {{
          moveDir = Number(q.diff) >= 0 ? "up" : "down";
        }}

        marketQuoteState[id] = {{
          ...st,
          price: newPrice,
          prevPrice: q.prev_close > 0 ? q.prev_close : st.prevPrice,
          diff: q.diff,
          pct: q.pct,
          source: q.source || st.source || "",
          hasLiveQuote: true,
          updatedAt: nowStamp,
          lastMoveDir: moveDir
        }};
      }}
    }});
    paintAllMarketCards();
  }} finally {{
    isSyncingMarketCards = false;
  }}
}}

paintAllMarketCards();
syncAllMarketCards();
setInterval(syncAllMarketCards, 2000);
syncMacroCards();
setInterval(syncMacroCards, 15000);

const newsTrack = document.getElementById("newsTrack");
const newsBadge = document.getElementById("newsBadge");

function setNewsPaused(paused) {{
  newsTrack.classList.toggle("paused", paused);
  newsBadge.innerText = paused ? "PAUSED • HOVERING NEWS" : "FED & RATES FIRST • GEO";
}}

newsTrack.addEventListener("mouseenter", () => setNewsPaused(true));
newsTrack.addEventListener("mouseleave", () => setNewsPaused(false));

function renderNewsItems(items) {{
  if (!items || !items.length) {{
    newsTrack.innerHTML = `<span class="news-item"><span class="news-tag fed">FED / RATES / CPI</span> No matching headlines returned in current feed</span>`;
    return;
  }}
  const sorted = [...items].sort((a, b) => ((b.score || 0) - (a.score || 0)) || ((b.t1_hits || 0) - (a.t1_hits || 0)));
  const buildCard = (n) => {{
    const isFed = String(n.tag || "").includes("FED");
    const isGeo = String(n.tag || "").includes("GEO");
    const tClass = isFed ? "fed" : (isGeo ? "geo" : "");
    const safeTitle = String(n.title || "").replace(/</g, "&lt;").replace(/>/g, "&gt;");
    const safeSrc = String(n.source || "Market").replace(/</g, "&lt;").replace(/>/g, "&gt;");
    const safeTag = String(n.tag || "MARKET").replace(/</g, "&lt;").replace(/>/g, "&gt;");
    const hrefAttr = n.link ? `href="${{n.link}}" target="_blank" rel="noopener noreferrer"` : `href="javascript:void(0)"`;
    return `<a class="news-item" ${{hrefAttr}} onmouseenter="setNewsPaused(true)" onmouseleave="setNewsPaused(false)">
      <span class="news-tag ${{tClass}}">${{safeTag}}</span>
      <span class="news-src">[${{safeSrc}}]</span>
      <span>${{safeTitle}}</span>
    </a>`;
  }};
  const htmlBlock = sorted.map(buildCard).join("") + sorted.map(buildCard).join("");
  newsTrack.innerHTML = htmlBlock;
}}

renderNewsItems(DATA.news_seed || []);

const megaTrack = document.getElementById("megaTrack");
const megaBadge = document.getElementById("megaBadge");
const mag7ToggleBtn = document.getElementById("mag7ToggleBtn");
const megaSyncMeta = document.getElementById("megaSyncMeta");
let top30State = Array.isArray(DATA.top30_seed) ? [...DATA.top30_seed] : [];
let mag7OnlyMode = false;
let megaHovered = false;
let isRefreshingTop30 = false;

function syncMegaBadgeAndBtn() {{
  if (megaHovered) {{
    megaBadge.innerText = mag7OnlyMode ? "PAUSED • MAG-7 ONLY" : "PAUSED • TOP 30";
  }} else {{
    megaBadge.innerText = mag7OnlyMode ? "MAG-7 ONLY" : "TOP 30";
  }}
  mag7ToggleBtn.classList.toggle("mag7-active", mag7OnlyMode);
  mag7ToggleBtn.innerText = mag7OnlyMode
    ? "Mode: MAG-7 ONLY (Click for TOP 30)"
    : "Mode: TOP 30 (Click for MAG-7 ONLY)";
}}

function toggleMag7Mode() {{
  mag7OnlyMode = !mag7OnlyMode;
  syncMegaBadgeAndBtn();
  renderTop30Ticker(top30State);
}}

function setMegaPaused(paused) {{
  megaHovered = paused;
  megaTrack.classList.toggle("paused", paused);
  syncMegaBadgeAndBtn();
}}

megaTrack.addEventListener("mouseenter", () => setMegaPaused(true));
megaTrack.addEventListener("mouseleave", () => setMegaPaused(false));

function renderTop30Ticker(rows) {{
  const sourceRows = Array.isArray(rows) ? rows : [];
  const activeRows = mag7OnlyMode
    ? sourceRows.filter(r => String(r.tier || "").toUpperCase().includes("MAG7"))
    : sourceRows;

  if (!activeRows.length) {{
    megaTrack.innerHTML = `<span class="mega-pill"><span class="mega-sym">MAG-7 / TOP 30</span> Syncing US mega-cap status...</span>`;
    return;
  }}
  const renderOne = (item) => {{
    let pct = Number(item.chg_pct);
    if (!Number.isFinite(pct)) pct = 0;

    let dirText = "• FLAT 0.00%";
    let dirCls = "flat";
    if (pct > 0.005) {{
      dirText = `▲ UP +${{pct.toFixed(2)}}%`;
      dirCls = "up";
    }} else if (pct < -0.005) {{
      dirText = `▼ DOWN ${{pct.toFixed(2)}}%`;
      dirCls = "down";
    }}
    const px = Number(item.price);
    const pxText = Number.isFinite(px) && px > 0 ? ` $${{px.toFixed(2)}}` : "";
    return `<span class="mega-pill" onmouseenter="setMegaPaused(true)" onmouseleave="setMegaPaused(false)">
      <span class="mega-sym">${{item.symbol}}</span>
      <span class="mega-name">${{item.name}}</span>
      <span>${{pxText}}</span>
      <span class="mega-dir ${{dirCls}}">${{dirText}}</span>
    </span>`;
  }};
  const block = activeRows.map(renderOne).join("") + activeRows.map(renderOne).join("");
  megaTrack.innerHTML = block;
}}

syncMegaBadgeAndBtn();
renderTop30Ticker(top30State);

async function refreshTop30Live() {{
  if (!top30State.length || isRefreshingTop30) return;
  isRefreshingTop30 = true;
  try {{
    const tvList = top30State.map(item => item.tv).filter(Boolean);
    const yfList = top30State.map(item => item.yf).filter(Boolean);
    const [tvMap, yfMap] = await Promise.all([
      fetchTvScannerBatch(tvList),
      fetchYahooQuoteBatch(yfList)
    ]);
    top30State = top30State.map(item => {{
      const tvQ = tvMap[item.tv];
      const yfQ = yfMap[item.yf];
      const q = (tvQ && Math.abs(tvQ.pct) <= 35) ? tvQ : ((yfQ && Math.abs(yfQ.pct) <= 35) ? yfQ : null);
      if (q && Number.isFinite(q.price) && q.price > 0) {{
        return {{
          ...item,
          price: q.price,
          prev_close: q.prev_close > 0 ? q.prev_close : item.prev_close,
          chg_pct: q.pct
        }};
      }}
      return item;
    }});
    renderTop30Ticker(top30State);
    const stamp = new Date().toLocaleTimeString("en-US", {{ timeZone: "America/New_York", hour12: true }});
    if (megaSyncMeta) {{
      megaSyncMeta.innerText = `LIVE FEED • ${{stamp}}`;
    }}
  }} finally {{
    isRefreshingTop30 = false;
  }}
}}

refreshTop30Live();
setInterval(refreshTop30Live, 2000);

function showTab(tabId, btn) {{
  document.querySelectorAll(".section").forEach(s => s.classList.remove("active"));
  document.querySelectorAll(".nav-btn").forEach(b => b.classList.remove("active"));
  document.getElementById("tab-" + tabId).classList.add("active");
  if (btn) btn.classList.add("active");
}}

const MACRO_COUNTRIES_BY_REGION = {{
  "South Asia": ["Bangladesh", "India", "Pakistan", "Sri Lanka", "Nepal"],
  "North America": ["United States", "Canada", "Mexico"],
  "Europe": ["United Kingdom", "Germany", "France"],
  "Latin America": ["Brazil"],
  "East Asia": ["Japan", "Hong Kong", "China"],
  "Middle East & Africa": ["Saudi Arabia", "United Arab Emirates", "South Africa", "Egypt"]
}};

function updateMacroCountryOptions() {{
  const regionSelect = document.getElementById("macroRegionFilter");
  const countrySelect = document.getElementById("macroCountryFilter");
  if (!regionSelect || !countrySelect) return;
  const region = regionSelect.value;
  const countries = region === "ALL"
    ? Object.values(MACRO_COUNTRIES_BY_REGION).flat()
    : (MACRO_COUNTRIES_BY_REGION[region] || []);
  countrySelect.replaceChildren(new Option("All Countries", "ALL"));
  countries.forEach(country => countrySelect.add(new Option(country, country)));
}}

function applyMacroFilters() {{
  const region = document.getElementById("macroRegionFilter").value;
  const country = document.getElementById("macroCountryFilter").value;
  const section = document.getElementById("macroSectionFilter").value;
  const cards = document.querySelectorAll('#tab-macro [data-macro-section]');
  let visible = 0;
  cards.forEach(card => {{
    const show = section === "ALL" || card.dataset.macroSection === section;
    card.hidden = !show;
    if (show) visible += 1;
  }});
  const regionLabel = region === "ALL" ? "All Regions" : region;
  const countryLabel = country === "ALL" ? "All Countries" : country;
  const coverageNote = (region === "ALL" && country === "ALL")
    ? "No geographic target selected."
    : `Coverage target: ${{regionLabel}} / ${{countryLabel}}. This does not filter economic data because verified country-level series are not connected.`;
  const sectionNote = section === "ALL" ? "All 12 Macro sections shown." : `Section ${{section}} shown.`;
  document.getElementById("macroFilterStatus").textContent = `${{coverageNote}} ${{sectionNote}} Visible sections: ${{visible}}/12.`;
}}

function resetMacroFilters() {{
  document.getElementById("macroRegionFilter").value = "ALL";
  updateMacroCountryOptions();
  document.getElementById("macroCountryFilter").value = "ALL";
  document.getElementById("macroSectionFilter").value = "ALL";
  applyMacroFilters();
}}

document.getElementById("macroRegionFilter").addEventListener("change", () => {{
  updateMacroCountryOptions();
  document.getElementById("macroFilterStatus").textContent = "Country list updated for the selected region. Apply Filters to confirm the selection. Country-level data is not connected.";
}});
updateMacroCountryOptions();
applyMacroFilters();
function setMacroSectionExpanded(card, expanded) {{
  const body = card.querySelector(":scope > .macro-section-body");
  const button = card.querySelector(":scope > .card-header .macro-section-toggle");
  if (!body || !button) return;

  body.hidden = !expanded;
  button.textContent = expanded ? "Collapse" : "Expand";
  button.setAttribute("aria-expanded", String(expanded));
}}

function setMacroSectionsExpanded(expanded) {{
  document.querySelectorAll('#tab-macro [data-macro-section]').forEach(card => {{
    setMacroSectionExpanded(card, expanded);
  }});
}}

function initializeMacroSectionControls() {{
  const cards = document.querySelectorAll('#tab-macro [data-macro-section]');

  cards.forEach(card => {{
    const header = card.querySelector(":scope > .card-header");
    if (!header || card.querySelector(":scope > .macro-section-body")) return;

    const body = document.createElement("div");
    body.className = "macro-section-body";
    body.id = "macro-section-body-" + card.dataset.macroSection;

    Array.from(card.childNodes).forEach(node => {{
      if (node !== header) body.appendChild(node);
    }});

    const button = document.createElement("button");
    button.type = "button";
    button.className = "zoom-btn macro-section-toggle";
    button.textContent = "Collapse";
    button.setAttribute("aria-controls", body.id);
    button.setAttribute("aria-expanded", "true");

    button.addEventListener("click", () => {{
      setMacroSectionExpanded(card, body.hidden);
    }});

    header.appendChild(button);
    card.appendChild(body);
  }});

  setMacroSectionsExpanded(true);
}}

initializeMacroSectionControls();

function getCityHour(timeZone) {{
  const parts = new Intl.DateTimeFormat("en-US", {{ timeZone, hour: "numeric", hour12: false }}).formatToParts(new Date());
  const h = Number(parts.find(p => p.type === "hour")?.value || 12);
  return h % 24;
}}

function applyDayNight(cityCfg) {{
  const hour = getCityHour(cityCfg.tz);
  const isDay = hour >= 6 && hour < 18;
  const card = document.getElementById(`${{cityCfg.key}}-card`);
  const label = document.getElementById(`${{cityCfg.key}}-label`);
  const phase = document.getElementById(`${{cityCfg.key}}-phase`);
  if (!card || !label || !phase) return;

  card.classList.toggle("day-mode", isDay);
  card.classList.toggle("night-mode", !isDay);
  label.innerText = `${{cityCfg.flag}} ${{isDay ? "☀️" : "🌙"}} ${{cityCfg.name}}`;
  phase.innerText = isDay ? "DAY" : "NIGHT";
}}

function updateClocks() {{
  const now = new Date();
  sidebarCities.forEach(cityCfg => {{
    const timeEl = document.getElementById(`${{cityCfg.key}}-time`);
    if (timeEl) {{
      timeEl.innerText = now.toLocaleTimeString("en-GB", {{ timeZone: cityCfg.tz, hour12: true }});
    }}
    applyDayNight(cityCfg);
  }});
}}
updateClocks();
setInterval(updateClocks, 1000);

async function loadWeatherForCity(cityCfg) {{
  const el = document.getElementById(`${{cityCfg.key}}-weather`);
  if (!el) return;
  try {{
    const res = await fetch(`https://api.open-meteo.com/v1/forecast?latitude=${{cityCfg.lat}}&longitude=${{cityCfg.lon}}&current=temperature_2m,apparent_temperature,wind_speed_10m`);
    if (!res.ok) throw new Error("Weather unavailable");
    const j = await res.json();
    const cw = j.current || {{}};
    const temp = cw.temperature_2m;
    const feels = cw.apparent_temperature;
    const wind = cw.wind_speed_10m;
    el.innerText = `${{temp}}°C (Feels like ${{feels}}°C) | Wind ${{wind}} km/h`;
  }} catch (e) {{
    el.innerText = "Live Weather Sync";
  }}
}}

sidebarCities.forEach(cityCfg => loadWeatherForCity(cityCfg));

document.getElementById("kpi-row").innerHTML = [
  {{ t: "Market Value", v: fmt(latest.market_value), s: `Latest (${{latest.stmt_date}})`, c: "" }},
  {{ t: "Total Investment Cost", v: fmt(latest.total_cost), s: "Cost Basis", c: "" }},
  {{ t: "Unrealized Gain / Loss", v: fmt(latest.unrealized_gain), s: `${{retPct}}% Return`, c: latest.unrealized_gain >= 0 ? "pos" : "neg" }},
  {{ t: "Dividend Receivable", v: fmt(latest.dividend_receivable), s: "Declared Cash Div.", c: "pos" }}
].map(k => `<div class="card"><h3>${{k.t}}</h3><div class="kpi-val ${{k.c}}">${{k.v}}</div><div class="kpi-sub">${{k.s}}</div></div>`).join("");

function registerChart(id, cfg) {{
  const ctx = document.getElementById(id).getContext("2d");
  if (chartsMap[id]) chartsMap[id].destroy();
  chartsMap[id] = new Chart(ctx, cfg);
  return chartsMap[id];
}}

registerChart("trendChart", {{
  type: "line",
  data: {{
    labels: snaps.map(s => s.stmt_date),
    datasets: [
      {{ label: "Market Value", data: snaps.map(s => s.market_value), borderColor: "#38bdf8", tension: 0.25 }},
      {{ label: "Total Cost", data: snaps.map(s => s.total_cost), borderColor: "#94a3b8", borderDash: [5,5], tension: 0.25 }}
    ]
  }},
  options: {{ responsive: true, maintainAspectRatio: true, plugins: {{ legend: {{ labels: {{ color: "#e2e8f0", font: {{ size: 13 }} }} }} }}, scales: {{ x: {{ ticks: {{ color: "#94a3b8", font: {{ size: 12.5 }} }} }}, y: {{ ticks: {{ color: "#94a3b8", font: {{ size: 12.5 }} }} }} }} }}
}});

registerChart("gainChart", {{
  type: "bar",
  data: {{
    labels: snaps.map(s => s.stmt_date),
    datasets: [{{
      label: "Unrealized Gain/Loss",
      data: snaps.map(s => s.unrealized_gain),
      backgroundColor: snaps.map(s => s.unrealized_gain >= 0 ? "#22c55e" : "#ef4444")
    }}]
  }},
  options: {{ responsive: true, maintainAspectRatio: true, plugins: {{ legend: {{ labels: {{ color: "#e2e8f0", font: {{ size: 13 }} }} }} }}, scales: {{ x: {{ ticks: {{ color: "#94a3b8", font: {{ size: 12.5 }} }} }}, y: {{ ticks: {{ color: "#94a3b8", font: {{ size: 12.5 }} }} }} }} }}
}});

registerChart("allocChart", {{
  type: "doughnut",
  data: {{
    labels: holdings.map(h => h.instrument),
    datasets: [{{
      data: holdings.map(h => h.mkt_value),
      backgroundColor: ["#38bdf8","#818cf8","#22c55e","#f59e0b","#ef4444","#a78bfa","#fb923c","#2dd4bf","#f472b6","#60a5fa","#a3e635","#e879f9","#94a3b8","#facc15"]
    }}]
  }},
  options: {{ responsive: true, maintainAspectRatio: true, plugins: {{ legend: {{ position: "right", labels: {{ color: "#e2e8f0", boxWidth: 13, font: {{ size: 12.5 }} }} }} }} }}
}});

const instruments = [...new Set(DATA.history.map(h => h.instrument))];
const sel = document.getElementById("stockSelect");
instruments.forEach(inst => {{
  const opt = document.createElement("option");
  opt.value = inst; opt.innerText = inst;
  sel.appendChild(opt);
}});

function renderStock(inst) {{
  const rows = DATA.history.filter(h => h.instrument === inst);
  registerChart("stockChart", {{
    type: "line",
    data: {{
      labels: rows.map(r => r.stmt_date),
      datasets: [{{ label: `${{inst}} Market Rate`, data: rows.map(r => r.mkt_rate), borderColor: "#f59e0b", tension: 0.2 }}]
    }},
    options: {{ responsive: true, maintainAspectRatio: true, plugins: {{ legend: {{ labels: {{ color: "#e2e8f0", font: {{ size: 13 }} }} }} }}, scales: {{ x: {{ ticks: {{ color: "#94a3b8", font: {{ size: 12.5 }} }} }}, y: {{ ticks: {{ color: "#94a3b8", font: {{ size: 12.5 }} }} }} }} }}
  }});
}}
sel.addEventListener("change", e => renderStock(e.target.value));
if (instruments.length) renderStock(instruments[0]);

document.getElementById("heatmapMatrix").innerHTML = holdings.map(h => {{
  const pct = Number(h.gain_pct || 0);
  const wt = Number(h.mkt_pct || 0);
  const span = wt >= 20 ? 4 : (wt >= 8 ? 3 : 2);
  const intensity = Math.min(0.88, Math.max(0.22, Math.abs(pct) / 22));
  const bg = pct > 0.01 ? `rgba(22, 163, 74, ${{intensity}})` : (pct < -0.01 ? `rgba(220, 38, 38, ${{intensity}})` : `rgba(71, 85, 105, 0.45)`);
  return `<div class="hm-cell" style="grid-column: span ${{span}}; background: ${{bg}};">
    <div class="hm-top"><span>${{h.instrument}}</span><span>${{wt.toFixed(1)}}%</span></div>
    <div class="hm-val">${{pct >= 0 ? "+" : ""}}${{pct.toFixed(2)}}%</div>
    <div class="hm-sub">${{fmt(h.mkt_value)}}</div>
  </div>`;
}}).join("");

const sortedByRet = [...holdings].sort((a, b) => b.gain_pct - a.gain_pct);
const maxAbs = Math.max(1, ...sortedByRet.map(x => Math.abs(x.gain_pct)));
document.getElementById("moversList").innerHTML = sortedByRet.map(h => {{
  const w = (Math.abs(h.gain_pct) / maxAbs) * 100;
  const col = h.gain_pct >= 0 ? "#22c55e" : "#ef4444";
  return `<div class="bar-row">
    <div class="bar-label">${{h.instrument}}</div>
    <div class="bar-track"><div class="bar-fill" style="width:${{w}}%;background:${{col}};"></div></div>
    <div class="${{h.gain_pct >= 0 ? 'pos' : 'neg'}}" style="width:75px;text-align:right;font-weight:700;">${{h.gain_pct.toFixed(2)}}%</div>
  </div>`;
}}).join("");

registerChart("moversChart", {{
  type: "bar",
  data: {{
    labels: sortedByRet.map(h => h.instrument),
    datasets: [{{
      label: "Return %",
      data: sortedByRet.map(h => h.gain_pct),
      backgroundColor: sortedByRet.map(h => h.gain_pct >= 0 ? "#22c55e" : "#ef4444")
    }}]
  }},
  options: {{ responsive: true, maintainAspectRatio: true, plugins: {{ legend: {{ labels: {{ color: "#e2e8f0", font: {{ size: 13 }} }} }} }}, scales: {{ x: {{ ticks: {{ color: "#94a3b8", font: {{ size: 12.5 }} }} }}, y: {{ ticks: {{ color: "#94a3b8", font: {{ size: 12.5 }} }} }} }} }}
}});

const segs = ["Non Marginable", "Marginable"].map(cat => {{
  const rows = holdings.filter(h => h.category === cat);
  return {{
    cat,
    cost: rows.reduce((s, r) => s + r.total_cost, 0),
    val: rows.reduce((s, r) => s + r.mkt_value, 0)
  }};
}});
document.getElementById("segmentSummary").innerHTML = segs.map(s =>
  `<div style="margin-bottom:8px;font-size:14px;"><strong>${{s.cat}}:</strong> Cost ${{fmt(s.cost)}} → Market ${{fmt(s.val)}}</div>`
).join("");

registerChart("segmentChart", {{
  type: "bar",
  data: {{
    labels: segs.map(s => s.cat),
    datasets: [
      {{ label: "Cost", data: segs.map(s => s.cost), backgroundColor: "#64748b" }},
      {{ label: "Market Value", data: segs.map(s => s.val), backgroundColor: "#38bdf8" }}
    ]
  }},
  options: {{ responsive: true, maintainAspectRatio: true, plugins: {{ legend: {{ labels: {{ color: "#e2e8f0", font: {{ size: 13 }} }} }} }}, scales: {{ x: {{ ticks: {{ color: "#94a3b8", font: {{ size: 12.5 }} }} }}, y: {{ ticks: {{ color: "#94a3b8", font: {{ size: 12.5 }} }} }} }} }}
}});

function getPrevStatementRate(instrument, currentDate) {{
  const rows = (DATA.history || [])
    .filter(r => r.instrument === instrument && r.stmt_date < currentDate)
    .sort((a, b) => String(b.stmt_date).localeCompare(String(a.stmt_date)));
  return rows.length ? Number(rows[0].mkt_rate) : null;
}}

function renderTable() {{
  const q = document.getElementById("searchInput").value.trim().toUpperCase();
  const cat = document.getElementById("catFilter").value;
  const filtered = holdings.filter(h =>
    (!q || h.instrument.toUpperCase().includes(q)) &&
    (cat === "ALL" || h.category === cat)
  );
  document.querySelector("#holdingsTable tbody").innerHTML = filtered.map(h => {{
    const gapPct = h.avg_cost ? (((h.mkt_rate - h.avg_cost) / h.avg_cost) * 100) : 0;
    const prevRate = getPrevStatementRate(h.instrument, h.stmt_date || latest.stmt_date);
    const hasDaily = typeof prevRate === "number" && Number.isFinite(prevRate) && prevRate > 0;
    const dailyPct = hasDaily ? (((h.mkt_rate - prevRate) / prevRate) * 100) : null;
    const dailyCell = dailyPct === null
      ? `<td style="color:var(--muted);">—</td>`
      : `<td class="${{dailyPct >= 0 ? 'pos' : 'neg'}}">${{dailyPct >= 0 ? "+" : ""}}${{dailyPct.toFixed(2)}}%</td>`;

    return `<tr>
      <td><strong>${{h.instrument}}</strong></td>
      <td>${{h.category}}</td>
      <td>${{h.qty}}</td>
      <td>${{h.avg_cost.toFixed(2)}}</td>
      <td>${{h.mkt_rate.toFixed(2)}}</td>
      ${{dailyCell}}
      <td class="${{gapPct >= 0 ? 'pos' : 'neg'}}">${{gapPct >= 0 ? "+" : ""}}${{gapPct.toFixed(2)}}%</td>
      <td>${{fmt(h.total_cost)}}</td>
      <td>${{fmt(h.mkt_value)}}</td>
      <td class="${{h.gain_loss >= 0 ? 'pos' : 'neg'}}">${{fmt(h.gain_loss)}}</td>
      <td class="${{h.gain_pct >= 0 ? 'pos' : 'neg'}}">${{h.gain_pct.toFixed(2)}}%</td>
      <td>${{h.mkt_pct.toFixed(2)}}%</td>
    </tr>`;
  }}).join("");
}}
document.getElementById("searchInput").addEventListener("input", renderTable);
document.getElementById("catFilter").addEventListener("change", renderTable);
renderTable();

document.getElementById("cap-kpi-row").innerHTML = [
  {{ t: "Net Deposit", v: fmt(latest.net_deposit), s: "Cumulative", c: "" }},
  {{ t: "Ledger Balance", v: fmt(latest.ledger_balance), s: "Cash / Ledger", c: latest.ledger_balance >= 0 ? "pos" : "neg" }},
  {{ t: "Total Equity", v: fmt(latest.equity), s: "Account Equity", c: "" }},
  {{ t: "Dividend Receivable", v: fmt(latest.dividend_receivable), s: "Declared Cash Div.", c: "pos" }}
].map(k => `<div class="card"><h3>${{k.t}}</h3><div class="kpi-val ${{k.c}}">${{k.v}}</div><div class="kpi-sub">${{k.s}}</div></div>`).join("");

registerChart("capitalChart", {{
  type: "line",
  data: {{
    labels: snaps.map(s => s.stmt_date),
    datasets: [
      {{ label: "Net Deposit", data: snaps.map(s => s.net_deposit), borderColor: "#818cf8", tension: 0.25 }},
      {{ label: "Total Equity", data: snaps.map(s => s.equity), borderColor: "#22c55e", tension: 0.25 }}
    ]
  }},
  options: {{ responsive: true, maintainAspectRatio: true, plugins: {{ legend: {{ labels: {{ color: "#e2e8f0", font: {{ size: 13 }} }} }} }}, scales: {{ x: {{ ticks: {{ color: "#94a3b8", font: {{ size: 12.5 }} }} }}, y: {{ ticks: {{ color: "#94a3b8", font: {{ size: 12.5 }} }} }} }} }}
}});

const chartZoomLevels = {{}};
let heatmapZoomLevel = 1;
let modalZoomLevel = 1;
let activeZoomChartId = null;

function setVisualZoom(element, level) {{
  if (!element) return;
  element.style.zoom = String(level);
}}

function changeChartZoom(chartId, delta) {{
  const canvas = document.getElementById(chartId);
  if (!canvas) return;
  const next = Math.max(0.6, Math.min(2.0, Math.round(((chartZoomLevels[chartId] || 1) + delta) * 10) / 10));
  chartZoomLevels[chartId] = next;
  setVisualZoom(canvas, next);
}}

function resetChartZoom(chartId) {{
  chartZoomLevels[chartId] = 1;
  setVisualZoom(document.getElementById(chartId), 1);
}}

function changeHeatmapZoom(delta) {{
  heatmapZoomLevel = Math.max(0.6, Math.min(2.0, Math.round((heatmapZoomLevel + delta) * 10) / 10));
  setVisualZoom(document.getElementById("heatmapMatrix"), heatmapZoomLevel);
}}

function resetHeatmapZoom() {{
  heatmapZoomLevel = 1;
  setVisualZoom(document.getElementById("heatmapMatrix"), 1);
}}

function installVisualizationControls() {{
  const chartIds = ["trendChart", "gainChart", "allocChart", "stockChart", "moversChart", "segmentChart", "capitalChart"];
  chartIds.forEach(chartId => {{
    const canvas = document.getElementById(chartId);
    const card = canvas?.closest(".card");
    const header = card?.querySelector(":scope > .card-header");
    if (!canvas || !header || header.querySelector(`[data-chart-controls="${{chartId}}"]`)) return;
    const group = document.createElement("div");
    group.className = "viz-controls";
    group.dataset.chartControls = chartId;
    group.innerHTML = `<button class="zoom-btn" type="button" onclick="changeChartZoom('${{chartId}}',0.1)">Zoom +</button><button class="zoom-btn" type="button" onclick="changeChartZoom('${{chartId}}',-0.1)">Zoom −</button><button class="zoom-btn" type="button" onclick="resetChartZoom('${{chartId}}')">Reset</button>`;
    header.insertBefore(group, header.querySelector(".zoom-btn"));
  }});
}}

function changeModalZoom(delta) {{
  if (!zoomChartInstance) return;
  modalZoomLevel = Math.max(0.6, Math.min(2.0, Math.round((modalZoomLevel + delta) * 10) / 10));
  setVisualZoom(document.getElementById("zoomCanvas"), modalZoomLevel);
}}

installVisualizationControls();

function openZoom(chartId, title) {{
  const src = chartsMap[chartId];
  if (!src) return;
  document.getElementById("zoomTitle").innerText = title;
  document.getElementById("zoomModal").classList.add("open");
  activeZoomChartId = chartId;
  modalZoomLevel = 1;
  setVisualZoom(document.getElementById("zoomCanvas"), 1);
  const companion = document.getElementById("zoomCompanion");
  companion.innerHTML = chartId === "moversChart" ? document.getElementById("moversList").innerHTML : (chartId === "segmentChart" ? document.getElementById("segmentSummary").innerHTML : "");

  const zCtx = document.getElementById("zoomCanvas").getContext("2d");
  if (zoomChartInstance) zoomChartInstance.destroy();
  zoomChartInstance = new Chart(zCtx, {{
    type: src.config.type,
    data: JSON.parse(JSON.stringify(src.config.data)),
    options: {{
      responsive: true,
      maintainAspectRatio: false,
      plugins: {{ legend: {{ labels: {{ color: "#f1f5f9", font: {{ size: 14 }} }} }} }},
      scales: src.config.options?.scales ? {{
        x: {{ ticks: {{ color: "#cbd5e1", font: {{ size: 13 }} }} }},
        y: {{ ticks: {{ color: "#cbd5e1", font: {{ size: 13 }} }} }}
      }} : undefined
    }}
  }});
}}

function resetZoomScale() {{
  modalZoomLevel = 1;
  setVisualZoom(document.getElementById("zoomCanvas"), 1);
  if (zoomChartInstance) zoomChartInstance.update();
}}

function closeZoom() {{
  document.getElementById("zoomModal").classList.remove("open");
  document.getElementById("zoomCompanion").innerHTML = "";
  activeZoomChartId = null;
  if (zoomChartInstance) {{
    zoomChartInstance.destroy();
    zoomChartInstance = null;
  }}
}}
</script>
</body>
</html>"""

    with open(HTML_PATH, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Dashboard generated: {HTML_PATH}")
    print("Dashboard HTML ready for local server.")


if __name__ == "__main__":
    conn = init_db()
    choice = input("Download new PDFs from Yahoo Mail? (y/n): ").strip().lower()
    if choice == "y":
        download_attachments()
    process_all_pdfs(conn)
    generate_dashboard(conn)
    conn.close()
    serve_dashboard_local()
