"""What Should I Wear Today?
Pick a city and the hours you'll be outside. The app reads the Open-Meteo
forecast (Open API, no key needed) and suggests an outfit, plus an umbrella,
wind and sun check.
Arts and Advanced Big Data | Open API Web Service
"""
import time

import pandas as pd
import requests
import streamlit as st

FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

CITIES = {
    "Seoul": (37.5665, 126.9780),
    "Suwon": (37.2636, 127.0286),
    "Incheon": (37.4563, 126.7052),
    "Busan": (35.1796, 129.0756),
    "Daegu": (35.8714, 128.6014),
    "Daejeon": (36.3504, 127.3845),
    "Gwangju": (35.1595, 126.8526),
    "Jeju": (33.4996, 126.5312),
    "Tokyo": (35.6762, 139.6503),
    "Osaka": (34.6937, 135.5023),
}

# Outfit guide by "feels like" temperature (°C): (lowest temp, emoji, title, items)
OUTFITS = [
    (28, "🩳", "Hot day", "Sleeveless top or T-shirt, shorts, linen, sandals"),
    (23, "👕", "Warm", "Short sleeves, thin shirt, cotton pants or shorts"),
    (20, "👔", "Mild", "Thin long sleeves, shirt, cotton pants, slacks"),
    (17, "🧶", "Cool", "Light knit, hoodie, cardigan, jeans"),
    (12, "🧥", "Chilly", "Light jacket, denim jacket, cardigan, jeans"),
    (9,  "🧥", "Cold", "Trench coat or field jacket, knit, layered tops"),
    (5,  "🧣", "Very cold", "Wool coat, thick knit, heat-tech inner layer"),
    (-99, "🥶", "Freezing", "Padded jacket, scarf, gloves, warm hat, thermal inner layer"),
]

st.set_page_config(page_title="What Should I Wear Today?", page_icon="👕", layout="centered")
st.markdown(
    """
    <style>
    .card { background: #F4F1FA; border-radius: 16px; padding: 18px 22px; margin: 6px 0 14px; }
    .card h2 { margin: 0 0 4px; font-size: 1.6rem; }
    .card p { margin: 0; font-size: 1.05rem; }
    .tip { border-left: 4px solid #9C8BD3; background: #FAFAF7; padding: 8px 14px;
           border-radius: 6px; margin-bottom: 8px; }
    </style>
    """,
    unsafe_allow_html=True,
)
st.title("👕 What Should I Wear Today?")
st.caption("Arts and Advanced Big Data · Open API Web Service · Open-Meteo Forecast API")


# ---------------- Open API call ----------------
@st.cache_data(ttl=1800, show_spinner=False)
def get_forecast(lat: float, lon: float) -> pd.DataFrame:
    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": "temperature_2m,apparent_temperature,precipitation_probability,"
                  "wind_speed_10m,uv_index",
        "forecast_days": 2,
        "timezone": "Asia/Seoul" if lon > 120 else "auto",
    }
    last_error = None
    for _ in range(3):                                # retry a couple of times
        try:
            response = requests.get(FORECAST_URL, params=params, timeout=20)
            if response.status_code != 200:
                reason = response.json().get("reason", "") if response.headers.get(
                    "content-type", "").startswith("application/json") else ""
                raise RuntimeError(f"HTTP {response.status_code} {reason}".strip())
            h = response.json()["hourly"]
            break
        except Exception as error:                    # network problem, bad reply, etc.
            last_error = error
            time.sleep(1.5)
    else:
        raise RuntimeError(str(last_error))
    df = pd.DataFrame({
        "Temperature (°C)": h["temperature_2m"],
        "Feels like (°C)": h["apparent_temperature"],
        "Rain chance (%)": h.get("precipitation_probability") or [0] * len(h["time"]),
        "Wind (km/h)": h["wind_speed_10m"],
        "UV index": h.get("uv_index") or [0] * len(h["time"]),
    }, index=pd.to_datetime(h["time"]))
    df.index.name = "Time"
    return df


def pick_outfit(feels_like: float):
    for low, emoji, title, items in OUTFITS:
        if feels_like >= low:
            return emoji, title, items
    return OUTFITS[-1][1:]


# ---------------- Controls ----------------
c1, c2 = st.columns(2)
city = c1.selectbox("City", list(CITIES))
day = c2.radio("Day", ["Today", "Tomorrow"], horizontal=True)
start, end = st.slider("When will you be outside?", 0, 23, (9, 21), format="%d:00")

try:
    with st.spinner("Checking the forecast..."):
        forecast = get_forecast(*CITIES[city])
except Exception as error:
    st.error("The weather service is temporarily unavailable. Please refresh the page in a moment.")
    st.caption(f"Details: {error}")
    st.stop()

dates = sorted(set(forecast.index.date))
target = dates[0] if day == "Today" or len(dates) < 2 else dates[1]
day_df = forecast[forecast.index.date == target]
out = day_df[(day_df.index.hour >= start) & (day_df.index.hour <= end)].dropna()

if out.empty:
    st.warning("No forecast is available for those hours. Try a different time range.")
    st.stop()

# ---------------- Recommendation ----------------
feels_avg = out["Feels like (°C)"].mean()
feels_min, feels_max = out["Feels like (°C)"].min(), out["Feels like (°C)"].max()
rain_max = out["Rain chance (%)"].max()
wind_max = out["Wind (km/h)"].max()
uv_max = out["UV index"].max()
emoji, title, items = pick_outfit(feels_avg)

st.markdown(
    f"<div class='card'><h2>{emoji} {title}</h2>"
    f"<p>{items}</p></div>",
    unsafe_allow_html=True,
)

m1, m2, m3, m4 = st.columns(4)
m1.metric("Feels like", f"{feels_avg:.0f}°C", help="Average 'feels like' temperature while you're out")
m2.metric("Rain chance", f"{rain_max:.0f}%")
m3.metric("Wind", f"{wind_max:.0f} km/h")
m4.metric("UV index", f"{uv_max:.0f}")

st.caption(f"Feels like {feels_min:.0f}°C at the coldest and {feels_max:.0f}°C at the warmest while you're out.")

# Extra tips
tips = []
if rain_max >= 60:
    tips.append("☔ <b>Take an umbrella.</b> Rain is likely while you're out.")
elif rain_max >= 30:
    tips.append("🌂 <b>Pack a small umbrella</b> just in case.")
if feels_max - feels_min >= 7:
    coldest = out["Feels like (°C)"].idxmin().strftime("%H:%M")
    tips.append(f"🧥 <b>Dress in layers.</b> It changes by {feels_max - feels_min:.0f}° today "
                f"and feels coldest around {coldest}.")
if wind_max >= 25:
    tips.append("💨 <b>Windy.</b> A windproof outer layer will help, and skip the wide-brim hat.")
if uv_max >= 6:
    tips.append("🕶️ <b>Strong sun.</b> Wear sunscreen and sunglasses.")
if not tips:
    tips.append("✅ No umbrella or extra layers needed. Enjoy your day!")
for tip in tips:
    st.markdown(f"<div class='tip'>{tip}</div>", unsafe_allow_html=True)

# ---------------- Charts ----------------
st.subheader(f"{city} · {target.strftime('%b %d')} · {start}:00–{end}:00")
st.markdown("**Temperature vs. feels like (°C)**")
st.line_chart(out[["Temperature (°C)", "Feels like (°C)"]], height=260)
st.markdown("**Rain chance (%)**")
st.bar_chart(out[["Rain chance (%)"]], height=180)

with st.expander("See the hourly forecast"):
    table = out.copy()
    table.index = table.index.strftime("%H:%M")
    st.dataframe(table, width="stretch")

with st.expander("Outfit guide (feels-like temperature)"):
    st.table(pd.DataFrame(
        [(f"{low}°C +" if low > -99 else "below 5°C", f"{e} {t}", i) for low, e, t, i in OUTFITS],
        columns=["Feels like", "Type", "What to wear"],
    ))

st.caption("Data: Open-Meteo.com (free for non-commercial use). "
           "Suggestions are a simple guide; check the sky before you go!")Fix weather loadingFix weather loading