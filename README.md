# 🎥 YouTube Live Streamer (FFmpeg)

Aplikasi web sederhana untuk **streaming langsung ke YouTube Live** dengan fitur:

- 🔁 **Loop otomatis** video (dan musik)
- 🎵 **Upload musik opsional** → jika diisi, audio video dimatikan dan diganti musik
- 📱 Pilih rasio: **16:9** (landscape) atau **9:16** (portrait)
- 🔑 Input **Stream Key YouTube**

> ⚠️ **Peringatan Keamanan**:  
> Jangan deploy ke lingkungan publik tanpa autentikasi — **Stream Key bersifat rahasia!**

---

## 🛠️ Persyaratan

- Python 3.8+
- `ffmpeg` (bukan hanya `ffmpeg-python`)
- Stream Key dari [YouTube Studio > Live](https://studio.youtube.com)

---

## 📦 Instalasi

```bash
# Clone repo
git clone https://github.com/username/youtube-live-streamer.git
cd youtube-live-streamer

# Instal dependensi
pip install -r requirements.txt

# Linux
sudo apt install ffmpeg

# macOS

## .> Running

```bash
python app.py
brew install ffmpeg
