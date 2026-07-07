# Travel Assistant AI - Konfigurasi

## Cara Menjalankan

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Buat file `.env` dan isi dengan API keys:
```
GEMINI_API_KEY=your_gemini_api_key_here
WEATHER_API_KEY=your_openweathermap_api_key_here
```

3. Jalankan aplikasi:
```bash
streamlit run app.py
```

## API Keys

### Gemini API Key
1. Buka https://aistudio.google.com/
2. Login dengan Google account
3. Klik "Get API Key"
4. Copy API key

### OpenWeatherMap API Key
1. Buka https://openweathermap.org/api
2. Daftar akun gratis
3. Buka menu API keys
4. Copy API key

## Fitur

- ✅ Chat AI untuk rekomendasi destinasi
- ✅ Cek cuaca real-time lokasi wisata
- ✅ 12 destinasi wisata Indonesia
- ✅ Riwayat percakapan
- ✅ Tips perjalanan praktis

## Tech Stack

- Python 3.x
- Streamlit
- Google Gemini API
- OpenWeatherMap API
