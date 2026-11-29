# urban-air-quality-assistant

# Urban Air Quality Assistant 🌿

An AI-powered assistant that fetches real-time urban air quality metrics (US AQI, PM2.5, PM10, NO₂) for any city worldwide and generates actionable health and lifestyle recommendations using **Google Gemini**.

## How It Works
1. **Geocoding & Live Data:** Uses the Open-Meteo Geocoding and Air Quality APIs to retrieve live pollutant concentrations without latency.
2. **AI Analysis:** Feeds the real-time environmental metrics into `gemini-2.5-flash` to assess health risks and suggest practical precautions.
3. **Interactive UI:** Built with Streamlit for instant, accessible city-by-city checks.
