import streamlit as st
import requests
from google import genai

st.set_page_config(page_title="Urban Air Quality Assistant", page_icon="🌿", layout="centered")

# Custom Google Fonts & Modern UI Styling
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@400;600;700&family=Plus+Jakarta+Sans:wght@400;500;600&display=swap');

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }
    h1, h2, h3 {
        font-family: 'Outfit', sans-serif !important;
        letter-spacing: -0.5px;
    }
    .stButton > button {
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        color: white;
        font-family: 'Outfit', sans-serif;
        font-weight: 600;
        border: none;
        border-radius: 10px;
        padding: 0.6rem 1.5rem;
        transition: transform 0.15s ease;
    }
    .stButton > button:hover {
        transform: translateY(-2px);
        color: white;
    }
    div[data-testid="stMetric"] {
        background-color: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.12);
        padding: 14px;
        border-radius: 12px;
    }
    </style>
""", unsafe_allow_html=True)

# Header Banner Image (Clean Green Cityscape)
st.image(
    "https://images.unsplash.com/photo-1449824913935-59a10b8d2000?auto=format&fit=crop&w=1200&q=80",
    use_container_width=True
)

st.title("AEROPULSE")
st.title("🌿 Urban Air Quality Assistant 🌿")
st.write("Check real-time air quality for any city and get instant AI-powered health & safety advice.")

api_key = st.secrets.get("GEMINI_API_KEY")

city = st.text_input("Enter a city name (e.g., Mumbai, Delhi, London, Tokyo):", "Mumbai")

def get_air_quality(city_name):
    geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={city_name}&count=1"
    geo_res = requests.get(geo_url).json()
    if "results" not in geo_res:
        return None
    
    lat = geo_res["results"][0]["latitude"]
    lon = geo_res["results"][0]["longitude"]
    resolved_name = f"{geo_res['results'][0]['name']}, {geo_res['results'][0].get('country', '')}"

    aq_url = f"https://air-quality-api.open-meteo.com/v1/air-quality?latitude={lat}&longitude={lon}&current=us_aqi,pm10,pm2_5,carbon_monoxide,nitrogen_dioxide,ozone"
    aq_res = requests.get(aq_url).json()
    return resolved_name, aq_res.get("current", {})

if st.button("Analyze Air Quality"):
    if not api_key:
        st.error("API Key missing! Add GEMINI_API_KEY in Streamlit Secrets.")
    else:
        with st.spinner("Fetching live sensor data & generating insights..."):
            data = get_air_quality(city)
            if not data:
                st.warning("City not found. Please check the spelling and try again.")
            else:
                location_name, metrics = data
                aqi = metrics.get("us_aqi", 0)
                pm25 = metrics.get("pm2_5", "N/A")
                pm10 = metrics.get("pm10", "N/A")
                no2 = metrics.get("nitrogen_dioxide", "N/A")

                st.subheader(f"📍 Live Air Quality in {location_name}")
                col1, col2, col3, col4 = st.columns(4)
                col1.metric("US AQI", aqi)
                col2.metric("PM2.5 (µg/m³)", pm25)
                col3.metric("PM10 (µg/m³)", pm10)
                col4.metric("NO₂ (µg/m³)", no2)

                # Dynamic Visual Indicator based on live AQI
                if isinstance(aqi, (int, float)) and aqi <= 100:
                    st.image(
                        "https://images.unsplash.com/photo-1518531933037-91b2f5f229cc?auto=format&fit=crop&w=1000&q=80",
                        caption="Clean to Moderate Air Quality — Safe for outdoor activities",
                        use_container_width=True
                    )
                else:
                    st.image(
                        "https://images.unsplash.com/photo-1532601224476-15c79f2f7a51?auto=format&fit=crop&w=1000&q=80",
                        caption="Elevated Air Pollution — Take respiratory precautions outdoors",
                        use_container_width=True
                    )

                client = genai.Client(api_key=api_key)
                prompt = f"""
                You are an expert Urban Air Quality Assistant. 
                Analyze this live air quality data for {location_name}:
                - US AQI: {aqi}
                - PM2.5: {pm25} µg/m³
                - PM10: {pm10} µg/m³
                - NO2: {no2} µg/m³

                Provide a concise, well-structured response covering:
                1. **Air Quality Status** (Good, Moderate, Unhealthy, etc.)
                2. **Health & Outdoor Activity Advice** (for general public & sensitive groups)
                3. **Actionable Tips** (masks, air purifiers, commuting tips)
                """

                response = None
                for model_name in ["gemini-3.5-flash-lite", "gemini-3.6-flash", "gemini-3.8-flash"]:
                    try:
                        response = client.models.generate_content(
                            model=model_name,
                            contents=prompt,
                        )
                        break
                    except Exception:
                        continue

                if response:
                    st.markdown("---")
                    st.markdown(response.text)
                else:
                    st.error("All AI models are temporarily busy. Please try again in a few seconds.")
