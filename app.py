import streamlit as st
import requests
from google import genai

st.set_page_config(page_title="Urban Air Quality Assistant", page_icon="🌿")

st.title("🌿 Urban Air Quality Assistant 🌿")
st.write("Check real-time air quality for any city and get instant health & safety advice.")

# Get API Key from Streamlit Secrets
api_key = st.secrets.get("GEMINI_API_KEY")

city = st.text_input("Enter a city name (e.g., Mumbai, Delhi, London, Tokyo):", "Mumbai")

def get_air_quality(city_name):
    # 1. Geocode city to lat/lon using free Open-Meteo Geocoding API (No key needed!)
    geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={city_name}&count=1"
    geo_res = requests.get(geo_url).json()
    if "results" not in geo_res:
        return None
    
    lat = geo_res["results"][0]["latitude"]
    lon = geo_res["results"][0]["longitude"]
    resolved_name = f"{geo_res['results'][0]['name']}, {geo_res['results'][0].get('country', '')}"

    # 2. Fetch real-time Air Quality data (No key needed!)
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
                aqi = metrics.get("us_aqi", "N/A")
                pm25 = metrics.get("pm2_5", "N/A")
                pm10 = metrics.get("pm10", "N/A")
                no2 = metrics.get("nitrogen_dioxide", "N/A")

                st.subheader(f"📍 Live Air Quality in {location_name}")
                col1, col2, col3, col4 = st.columns(4)
                col1.metric("US AQI", aqi)
                col2.metric("PM2.5 (µg/m³)", pm25)
                col3.metric("PM10 (µg/m³)", pm10)
                col4.metric("NO₂ (µg/m³)", no2)

                # Ask Gemini for actionable advice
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
                    
                #response = client.models.generate_content(
                    #model="gemini-3.8-flash",
                    #contents=prompt,
                #)
                
                st.markdown("---")
                st.markdown(response.text)
