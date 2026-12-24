import streamlit as st
import pandas as pd
import requests
from datetime import datetime, timedelta

st.set_page_config(page_title="Upstox Opening Range Movers (30m / 45m / 1hr)", layout="wide")

st.title("Upstox Top 10 Gainers & Losers — Fixed Opening Snapshot")
st.write(
    "Locks the **Top 10 Gainers** and **Top 10 Losers** based on the exact price at the end of the "
    "selected opening window (**30 min = 9:45 AM**, **45 min = 10:00 AM**, **1 hr = 10:15 AM** IST). "
    "Even if you run this later in the day, the list **stays the same for the rest of the day**."
)

# Stock Universes (NSE sheets + All F&O)
UNIVERSES = {
    "Nifty 50": [
        "ADANIENT", "ADANIPORTS", "APOLLOHOSP", "ASIANPAINT", "AXISBANK",
        "BAJAJ-AUTO", "BAJAJFINSV", "BAJFINANCE", "BEL", "BHARTIARTL",
        "CIPLA", "COALINDIA", "DRREDDY", "EICHERMOT", "ETERNAL",
        "GRASIM", "HCLTECH", "HDFCBANK", "HDFCLIFE", "HEROMOTOCO",
        "HINDALCO", "HINDUNILVR", "ICICIBANK", "INDUSINDBK", "INFY",
        "ITC", "JIOFIN", "JSWSTEEL", "KOTAKBANK", "LT",
        "M&M", "MARUTI", "NESTLEIND", "NTPC", "ONGC",
        "POWERGRID", "RELIANCE", "SBILIFE", "SBIN", "SHRIRAMFIN",
        "SUNPHARMA", "TATACONSUM", "TATASTEEL", "TCS", "TECHM",
        "TITAN", "TMPV", "TRENT", "ULTRACEMCO", "WIPRO",
    ],
    "Nifty Next 50": [
        "ABB", "ADANIENSOL", "ADANIGREEN", "ADANIPOWER", "AMBUJACEM",
        "BAJAJHFL", "BAJAJHLDNG", "BANKBARODA", "BOSCHLTD", "BPCL",
        "BRITANNIA", "CANBK", "CGPOWER", "CHOLAFIN", "DABUR",
        "DIVISLAB", "DMART", "GAIL", "GODREJCP", "HAL",
        "HAVELLS", "HYUNDAI", "ICICIGI", "ICICIPRULI", "INDHOTEL",
        "INDIGO", "IOC", "IRFC", "JSWENERGY", "LICI",
        "LODHA", "LTIM", "MOTHERSON", "NAUKRI", "PFC",
        "PIDILITIND", "PNB", "RECLTD", "SHREECEM", "SIEMENS",
        "SWIGGY", "TATAPOWER", "TORNTPHARM", "TVSMOTOR", "UNITDSPR",
        "VBL", "VEDL", "ZYDUSLIFE",
    ],
    "Nifty 100 (50 + Next 50)": [
        "ABB", "ADANIENSOL", "ADANIENT", "ADANIGREEN", "ADANIPORTS",
        "ADANIPOWER", "AMBUJACEM", "APOLLOHOSP", "ASIANPAINT", "AXISBANK",
        "BAJAJ-AUTO", "BAJAJFINSV", "BAJAJHFL", "BAJAJHLDNG", "BAJFINANCE",
        "BANKBARODA", "BEL", "BHARTIARTL", "BOSCHLTD", "BPCL",
        "BRITANNIA", "CANBK", "CGPOWER", "CHOLAFIN", "CIPLA",
        "COALINDIA", "DABUR", "DIVISLAB", "DMART", "DRREDDY",
        "EICHERMOT", "ETERNAL", "GAIL", "GODREJCP", "GRASIM",
        "HAL", "HAVELLS", "HCLTECH", "HDFCBANK", "HDFCLIFE",
        "HEROMOTOCO", "HINDALCO", "HINDUNILVR", "HYUNDAI", "ICICIBANK",
        "ICICIGI", "ICICIPRULI", "INDHOTEL", "INDIGO", "INDUSINDBK",
        "INFY", "IOC", "IRFC", "ITC", "JIOFIN",
        "JSWENERGY", "JSWSTEEL", "KOTAKBANK", "LICI", "LODHA",
        "LT", "LTIM", "M&M", "MARUTI", "MOTHERSON",
        "NAUKRI", "NESTLEIND", "NTPC", "ONGC", "PFC",
        "PIDILITIND", "PNB", "POWERGRID", "RECLTD", "RELIANCE",
        "SBILIFE", "SBIN", "SHREECEM", "SHRIRAMFIN", "SIEMENS",
        "SUNPHARMA", "SWIGGY", "TATACONSUM", "TATAPOWER", "TATASTEEL",
        "TCS", "TECHM", "TITAN", "TMPV", "TORNTPHARM",
        "TRENT", "TVSMOTOR", "ULTRACEMCO", "UNITDSPR", "VBL",
        "VEDL", "WIPRO", "ZYDUSLIFE",
    ],
    "Nifty bank": [
        "AUBANK", "AXISBANK", "BANKBARODA", "CANBK", "FEDERALBNK",
        "HDFCBANK", "ICICIBANK", "IDFCFIRSTB", "INDUSINDBK", "KOTAKBANK",
        "PNB", "SBIN",
    ],
    "Nifty Fin serve": [
        "AXISBANK", "BAJAJFINSV", "BAJFINANCE", "CHOLAFIN", "HDFCAMC",
        "HDFCBANK", "HDFCLIFE", "ICICIBANK", "ICICIGI", "ICICIPRULI",
        "JIOFIN", "KOTAKBANK", "LICHSGFIN", "MUTHOOTFIN", "PFC",
        "RECLTD", "SBICARD", "SBILIFE", "SBIN", "SHRIRAMFIN",
    ],
    "Nifty IT": [
        "COFORGE", "HCLTECH", "INFY", "LTIM", "MPHASIS",
        "OFSS", "PERSISTENT", "TCS", "TECHM", "WIPRO",
    ],
    "Nifty Auto": [
        "ASHOKLEY", "BAJAJ-AUTO", "BALKRISIND", "BHARATFORG", "BOSCHLTD",
        "EICHERMOT", "EXIDEIND", "HEROMOTOCO", "M&M", "MARUTI",
        "MOTHERSON", "MRF", "TIINDIA", "TMPV", "TVSMOTOR",
    ],
    "Nifty FMCG": [
        "BRITANNIA", "COLPAL", "DABUR", "EMAMILTD", "GODREJCP",
        "HINDUNILVR", "ITC", "MARICO", "NESTLEIND", "PATANJALI",
        "RADICO", "TATACONSUM", "UBL", "UNITDSPR", "VBL",
    ],
    "NIFTY Metal": [
        "ADANIENT", "APLAPOLLO", "HINDALCO", "HINDCOPPER", "HINDZINC",
        "JINDALSTEL", "JSL", "JSWSTEEL", "LLOYDSME", "NATIONALUM",
        "NMDC", "SAIL", "TATASTEEL", "VEDL", "WELCORP",
    ],
    "NIFTY PHARMA": [
        "ABBOTINDIA", "AJANTPHARM", "ALKEM", "AUROPHARMA", "BIOCON",
        "CIPLA", "DIVISLAB", "DRREDDY", "GLAND", "GLENMARK",
        "GRANULES", "IPCALAB", "JBCHEPHARM", "LAURUSLABS", "LUPIN",
        "MANKIND", "NATCOPHARM", "SUNPHARMA", "TORNTPHARM", "ZYDUSLIFE",
    ],
    "NIFTY Reality": [
        "ANANTRAJ", "BRIGADE", "DLF", "GODREJPROP", "LODHA",
        "OBEROIRLTY", "PHOENIXLTD", "PRESTIGE", "RAYMOND", "SOBHA",
    ],
    "All F&O": [
        "360ONE", "ABB", "ABCAPITAL", "ACUTAAS", "ADANIENSOL",
        "ADANIENT", "ADANIGREEN", "ADANIPORTS", "ADANIPOWER", "ALKEM",
        "AMBER", "AMBUJACEM", "ANANDRATHI", "ANGELONE", "APARINDS",
        "APLAPOLLO", "APOLLOHOSP", "ASHOKLEY", "ASIANPAINT", "ASTRAL",
        "ATHERENERG", "AUBANK", "AUROPHARMA", "AXISBANK", "BAJAJ-AUTO",
        "BAJAJFINSV", "BAJFINANCE", "BANDHANBNK", "BANKBARODA", "BANKINDIA",
        "BDL", "BEL", "BHARATFORG", "BHARTIARTL", "BHEL",
        "BIOCON", "BLUESTARCO", "BOSCHLTD", "BPCL", "BRITANNIA",
        "BSE", "CAMS", "CANBK", "CDSL", "CGPOWER",
        "CHOLAFIN", "CIPLA", "COALINDIA", "COCHINSHIP", "COFORGE",
        "COLPAL", "CONCOR", "COROMANDEL", "CROMPTON", "CUB",
        "CUMMINSIND", "DABUR", "DATAPATTNS", "DELHIVERY", "DIVISLAB",
        "DIXON", "DLF", "DMART", "DRREDDY", "EICHERMOT",
        "ENRIN", "ETERNAL", "FEDERALBNK", "FORCEMOT", "FORTIS",
        "GAIL", "GLENMARK", "GMRAIRPORT", "GODFRYPHLP", "GODREJCP",
        "GODREJPROP", "GRASIM", "GVT&D", "HAL", "HAVELLS",
        "HCLTECH", "HDFCAMC", "HDFCBANK", "HDFCLIFE", "HEROMOTOCO",
        "HINDALCO", "HINDPETRO", "HINDUNILVR", "HINDZINC", "HYUNDAI",
        "ICICIBANK", "ICICIGI", "ICICILIFE", "IDEA", "IDFCFIRSTB",
        "INDHOTEL", "INDIANB", "INDIGO", "INDUSINDBK", "INDUSTOWER",
        "INFY", "INOXWIND", "IOC", "IRFC", "ITC",
        "JINDALSTEL", "JIOFIN", "JSWENERGY", "JSWSTEEL", "JUBLFOOD",
        "KALYANKJIL", "KARURVYSYA", "KAYNES", "KEI", "KFINTECH",
        "KOTAKBANK", "KPITTECH", "LAURUSLABS", "LICHSGFIN", "LICI",
        "LODHA", "LT", "LTF", "LTM", "LUPIN",
        "M&M", "MAHABANK", "MANAPPURAM", "MANKIND", "MARICO",
        "MARUTI", "MAXHEALTH", "MAZDOCK", "MCX", "MFSL",
        "MOTHERSON", "MOTILALOFS", "MPHASIS", "MUTHOOTFIN", "NAM-INDIA",
        "NATIONALUM", "NAUKRI", "NAVINFLUOR", "NBCC", "NESTLEIND",
        "NHPC", "NMDC", "NTPC", "NYKAA", "OBEROIRLTY",
        "OFSS", "OIL", "ONGC", "PAGEIND", "PATANJALI",
        "PAYTM", "PERSISTENT", "PETRONET", "PFC", "PGEL",
        "PHOENIXLTD", "PIDILITIND", "PIIND", "PNB", "PNBHOUSING",
        "POLICYBZR", "POLYCAB", "POWERGRID", "POWERINDIA", "PREMIERENE",
        "PRESTIGE", "RADICO", "RBLBANK", "RECLTD", "RELIANCE",
        "RVNL", "SAGILITY", "SAIL", "SBICARD", "SBILIFE",
        "SBIN", "SHREECEM", "SHRIRAMFIN", "SIEMENS", "SOLARINDS",
        "SONACOMS", "SRF", "SUNPHARMA", "SUPREMEIND", "SUZLON",
        "SWIGGY", "SYRMA", "TATACONSUM", "TATAELXSI", "TATAPOWER",
        "TATASTEEL", "TCS", "TECHM", "TIINDIA", "TITAN",
        "TMPV", "TORNTPHARM", "TRENT", "TVSMOTOR", "UJJIVANSFB",
        "ULTRACEMCO", "UNIONBANK", "UNITDSPR", "UNOMINDA", "UPL",
        "VBL", "VEDL", "VMM", "VOLTAS", "WAAREEENER",
        "WIPRO", "YESBANK", "ZYDUSLIFE",
    ],
}

# Fixed Opening Window Options (using 15-minute candles from 09:15 IST)
# 30 min = first 2 x 15m candles (09:15-09:30, 09:30-09:45) -> Snapshot at 9:45 AM
# 45 min = first 3 x 15m candles (09:15-10:00) -> Snapshot at 10:00 AM
# 1 hr   = first 4 x 15m candles (09:15-10:15) -> Snapshot at 10:15 AM
WINDOW_OPTIONS = {
    "30 min (Snapshot at 9:45 AM)": 2,
    "45 min (Snapshot at 10:00 AM)": 3,
    "1 hr (Snapshot at 10:15 AM)": 4,
}

# Automatically load & cache Upstox NSE Equity instrument keys once per day (JSON master)
@st.cache_data(ttl=86400)
def load_nse_instrument_map():
    url = "https://assets.upstox.com/market-quote/instruments/exchange/NSE.json.gz"
    df = pd.read_json(url)
    eq_df = df[(df["segment"] == "NSE_EQ") & (df["instrument_type"] == "EQ")]
    return dict(zip(eq_df["trading_symbol"].str.upper().str.strip(), eq_df["instrument_key"]))

# Sidebar Controls
st.sidebar.header("Scanner Settings")
access_token = st.sidebar.text_input(
    "Upstox Access Token",
    type="password",
    help="Paste your daily Upstox API Access Token here."
)
selected_universe = st.sidebar.selectbox("Select Stock Universe", list(UNIVERSES.keys()))
selected_window = st.sidebar.selectbox("Select Opening Window", list(WINDOW_OPTIONS.keys()))
top_n = st.sidebar.number_input("Top N Gainers / Losers", min_value=1, max_value=50, value=10, step=1)

def fetch_15m_and_daily(instrument_key, token):
    encoded_key = instrument_key.replace("|", "%7C")
    headers = {
        "Accept": "application/json",
        "Authorization": f"Bearer {token}"
    }

    # 1. Today's 15-minute intraday candles (Upstox V3)
    intra_url = f"https://api.upstox.com/v3/historical-candle/intraday/{encoded_key}/minutes/15"
    r_intra = requests.get(intra_url, headers=headers)

    # 2. Previous day's daily close
    to_date = datetime.now().strftime("%Y-%m-%d")
    from_date = (datetime.now() - timedelta(days=10)).strftime("%Y-%m-%d")
    daily_url = f"https://api.upstox.com/v3/historical-candle/{encoded_key}/days/1/{to_date}/{from_date}"
    r_daily = requests.get(daily_url, headers=headers)

    intra_data = r_intra.json().get("data", {}).get("candles", []) if r_intra.status_code == 200 else []
    daily_data = r_daily.json().get("data", {}).get("candles", []) if r_daily.status_code == 200 else []

    return intra_data, daily_data

if st.button("Run Fixed Snapshot Scanner"):
    if not access_token:
        st.error("Please enter your Upstox Access Token in the left sidebar.")
    else:
        with st.spinner("Loading Upstox NSE instrument mapping..."):
            inst_map = load_nse_instrument_map()

        symbols = UNIVERSES[selected_universe]
        candles_needed = WINDOW_OPTIONS[selected_window]

        rows = []
        skipped = []
        not_ready = []
        progress_bar = st.progress(0)
        status_text = st.empty()

        for idx, symbol in enumerate(symbols):
            status_text.text(f"Scanning {symbol} ({idx + 1}/{len(symbols)})...")
            key = inst_map.get(symbol.upper())

            if not key:
                skipped.append(symbol)
                progress_bar.progress((idx + 1) / len(symbols))
                continue

            intra_candles, daily_candles = fetch_15m_and_daily(key, access_token)

            if intra_candles and daily_candles:
                # Upstox returns newest candle first -> reverse to chronological order
                intra_candles.reverse()

                if len(intra_candles) >= candles_needed:
                    today_str = intra_candles[0][0][:10]

                    prev_close = None
                    for dc in daily_candles:
                        if dc[0][:10] < today_str:
                            prev_close = dc[4]
                            break

                    if prev_close:
                        # ALWAYS use the exact closing price of the selected window's last candle
                        # (index 1 = 9:45 AM, index 2 = 10:00 AM, index 3 = 10:15 AM)
                        # Because this candle is fixed once closed, the list never changes for the rest of the day.
                        snapshot_candle = intra_candles[candles_needed - 1]
                        snapshot_price = snapshot_candle[4]
                        latest_price = intra_candles[-1][4]
                        open_price = intra_candles[0][1]

                        change_pct = ((snapshot_price - prev_close) / prev_close) * 100
                        current_change_pct = ((latest_price - prev_close) / prev_close) * 100

                        rows.append({
                            "Symbol": symbol,
                            "Snapshot % Change": round(change_pct, 2),
                            "Snapshot Price": snapshot_price,
                            "Prev Close": prev_close,
                            "Day Open": open_price,
                            "Current LTP": latest_price,
                            "Current % Change": round(current_change_pct, 2),
                        })
                else:
                    not_ready.append(symbol)

            progress_bar.progress((idx + 1) / len(symbols))

        status_text.text("Scan Complete!")

        if skipped:
            st.caption(f"Symbols not found in Upstox EQ master: {', '.join(skipped)}")

        if rows:
            df = pd.DataFrame(rows)
            gainers = df.sort_values("Snapshot % Change", ascending=False).head(int(top_n)).reset_index(drop=True)
            losers = df.sort_values("Snapshot % Change", ascending=True).head(int(top_n)).reset_index(drop=True)

            col1, col2 = st.columns(2)
            with col1:
                st.subheader(f"Top {int(top_n)} Gainers ({selected_window})")
                st.dataframe(gainers, use_container_width=True)
            with col2:
                st.subheader(f"Top {int(top_n)} Losers ({selected_window})")
                st.dataframe(losers, use_container_width=True)
        elif not_ready:
            st.warning(
                f"Not enough 15-min candles have formed yet for **{selected_window}** "
                f"(needs at least {candles_needed} candles from 9:15 AM IST). Please try again after the window closes."
            )
        else:
            st.info("No data returned. Check your Upstox Access Token and try again during/after market hours.")
