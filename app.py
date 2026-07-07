import streamlit as st
import google.generativeai as genai
import requests
import json
import os
import time
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")

AVAILABLE_MODELS = {
    "gemini-2.5-flash-lite": "Gemini 2.5 Flash Lite (Newest - Low Usage)",
    "gemini-2.0-flash-lite": "Gemini 2.0 Flash Lite (Recommended - Low Usage)",
    "gemini-2.0-flash": "Gemini 2.0 Flash",
    "gemini-1.5-flash": "Gemini 1.5 Flash",
    "gemini-1.5-pro": "Gemini 1.5 Pro"
}

def get_api_keys():
    gemini_key = os.getenv("GEMINI_API_KEY") or st.session_state.get("gemini_key_input")
    weather_key = os.getenv("WEATHER_API_KEY") or st.session_state.get("weather_key_input")
    return gemini_key, weather_key

@st.cache_data
def load_destinations():
    with open("data/destinations.json", "r") as f:
        return json.load(f)

def get_weather(city):
    if not WEATHER_API_KEY:
        return None
    try:
        url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={WEATHER_API_KEY}&units=metric&lang=id"
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            data = response.json()
            return {
                "temp": data["main"]["temp"],
                "feels_like": data["main"]["feels_like"],
                "description": data["weather"][0]["description"],
                "humidity": data["main"]["humidity"],
                "wind": data["wind"]["speed"]
            }
    except:
        pass
    return None

def create_travel_chatbot(user_input, chat_history, destinations, gemini_key, selected_model="gemini-2.0-flash-lite"):
    if not gemini_key:
        return "⚠️ API Key Gemini belum diisi! Silakan masukkan API key di sidebar."
    
    dest_list = "\n".join([f"- {d['name']} ({d['location']}): {d['description']}" for d in destinations])

    weather_info = ""
    for d in destinations:
        if d["name"].lower() in user_input.lower():
            weather = get_weather(d["location"].split(",")[0])
            if weather:
                weather_info = f"\n\nCuaca saat ini di {d['name']}: Suhu {weather['temp']}°C (terasa {weather['feels_like']}°C), {weather['description']}, Kelembaban {weather['humidity']}%, Angin {weather['wind']} m/s"
            break

    system_prompt = f"""Kamu adalah Travel Assistant AI yang ramah dan membantu. Tugasmu adalah:
1. Membantu user merencanakan perjalanan wisata
2. Memberikan rekomendasi destinasi berdasarkan preferensi
3. Memberikan tips perjalanan yang praktis
4. Menjawab pertanyaan seputar traveling di Indonesia

Data destinasi wisata Indonesia:
{dest_list}
{weather_info}

Gaya bahasa: Santai, ramah, dan informatif. Gunakan emoji yang sesuai.
Selalu berikan rekomendasi yang praktis dan bisa diterapkan."""

    genai.configure(api_key=gemini_key)
    
    models_to_try = [selected_model, "gemini-2.5-flash-lite", "gemini-2.0-flash-lite", "gemini-2.0-flash", "gemini-1.5-flash"]
    models_to_try = list(dict.fromkeys(models_to_try))
    
    full_history = [{"role": "user", "parts": [system_prompt]}]
    for msg in chat_history[-5:]:
        role = "user" if msg["role"] == "user" else "model"
        full_history.append({"role": role, "parts": [msg["content"]]})
    full_history.append({"role": "user", "parts": [user_input]})

    for model_name in models_to_try:
        try:
            model = genai.GenerativeModel(model_name)
            response = model.generate_content(full_history)
            return response.text
        except Exception as e:
            error_msg = str(e)
            if "API_KEY_INVALID" in error_msg:
                return "❌ API Key tidak valid! Silakan periksa API key Anda di Google AI Studio (https://aistudio.google.com/apikey)"
            if "429" in error_msg or "quota" in error_msg.lower():
                time.sleep(3)
                continue
            if model_name == models_to_try[-1]:
                return "⚠️ Semua model sedang sibuk. Coba lagi dalam 1-2 menit."
            continue
    
    return "⚠️ Kuota API habis. Silakan tunggu sebentar (~1 menit) lalu coba lagi."

def main():
    st.set_page_config(
        page_title="Travel Assistant AI",
        page_icon="✈️",
        layout="wide"
    )

    st.title("✈️ Travel Assistant AI")
    st.caption("Asisten perjalanan pintar untuk wisata Indonesia")

    gemini_key, weather_key = get_api_keys()
    destinations = load_destinations()

    with st.sidebar:
        st.header("🔑 API Keys")
        
        gemini_input = st.text_input(
            "Gemini API Key",
            value=gemini_key or "",
            type="password",
            help="Dari Google AI Studio: https://aistudio.google.com/apikey"
        )
        if gemini_input:
            st.session_state["gemini_key_input"] = gemini_input
            gemini_key = gemini_input
        
        weather_input = st.text_input(
            "OpenWeatherMap API Key (Opsional)",
            value=weather_key or "",
            type="password",
            help="Dari https://openweathermap.org/api"
        )
        if weather_input:
            st.session_state["weather_key_input"] = weather_input
            weather_key = weather_input
        
        if not gemini_key:
            st.warning("⚠️ Masukkan Gemini API Key untuk mengaktifkan chatbot")
            st.markdown("[Dapatkan API Key di sini](https://aistudio.google.com/apikey)")
        else:
            st.success("✅ API Key terisi")
        
        st.divider()
        
        st.header("🤖 Pilih Model")
        selected_model = st.selectbox(
            "Model Gemini",
            options=list(AVAILABLE_MODELS.keys()),
            format_func=lambda x: AVAILABLE_MODELS[x],
            index=0,
            help="Flash Lite menggunakan kuota lebih sedikit"
        )
        st.session_state["selected_model"] = selected_model
        
        st.divider()
        
        st.header("🗂️ Destinasi Populer")
        for dest in destinations[:8]:
            with st.expander(dest["name"]):
                st.write(f"📍 {dest['location']}")
                st.write(dest["description"])
                st.write(f"🗓️ Waktu terbaik: {dest['best_time']}")
                st.write(f"💰 Budget: {dest['budget']}")
                if dest.get("tips"):
                    st.write(f"💡 Tips: {dest['tips']}")

        st.divider()
        if st.button("🗑️ Hapus Riwayat"):
            st.session_state.messages = []
            st.rerun()

        st.divider()
        st.markdown("### ℹ️ Tentang")
        st.info("Travel Assistant AI membantu Anda merencanakan perjalanan wisata di Indonesia dengan rekomendasi destinasi, cuaca, dan tips perjalanan.")

    if "messages" not in st.session_state:
        st.session_state.messages = [
            {"role": "assistant", "content": "Halo! 👋 Saya Travel Assistant AI. Ada yang bisa saya bantu untuk merencanakan perjalanan Anda? Saya bisa membantu rekomendasi destinasi, cek cuaca, dan memberikan tips wisata!"}
        ]

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if user_input := st.chat_input("Ketik pesan Anda..."):
        with st.chat_message("user"):
            st.markdown(user_input)

        st.session_state.messages.append({"role": "user", "content": user_input})

        with st.chat_message("assistant"):
            with st.spinner("Memproses..."):
                response = create_travel_chatbot(
                    user_input,
                    st.session_state.messages,
                    destinations,
                    gemini_key,
                    st.session_state.get("selected_model", "gemini-2.0-flash-lite")
                )
                st.markdown(response)

        st.session_state.messages.append({"role": "assistant", "content": response})

    st.divider()
    st.caption("Powered by Gemini AI | Data cuaca dari OpenWeatherMap")

if __name__ == "__main__":
    main()
