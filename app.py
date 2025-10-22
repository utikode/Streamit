import os
import subprocess
import gradio as gr
from pyngrok import ngrok
from dotenv import load_dotenv

# Muat variabel lingkungan (opsional)
load_dotenv()

# === KONFIGURASI KEAMANAN ===
# Ganti ini dengan password-mu sendiri, atau gunakan .env
USERNAME = os.getenv("GRADIO_USERNAME", "admin")
PASSWORD = os.getenv("GRADIO_PASSWORD", "stream123")  # ⚠️ Ganti!

NGROK_TOKEN = os.getenv("NGROK_TOKEN")  # Opsional: untuk custom subdomain & stabilitas

def stream_video(video_path, stream_key, aspect_ratio, music_path=None):
    if not video_path or not stream_key:
        return "Error: Video atau Stream Key tidak diberikan."

    # Resolusi berdasarkan rasio
    if aspect_ratio == "9:16 (Vertical)":
        width, height = 1080, 1920
    else:
        width, height = 1920, 1080

    pad_filter = f"scale={width}:{height}:force_original_aspect_ratio=decrease,pad={width}:{height}:(ow-iw)/2:(oh-ih)/2"
    rtmp_url = f"rtmp://a.rtmp.youtube.com/live2/{stream_key}"

    cmd = ["ffmpeg", "-stream_loop", "-1", "-re", "-i", video_path]
    map_args = ["-map", "0:v"]
    disable_video_audio = []

    if music_path:
        cmd.extend(["-stream_loop", "-1", "-i", music_path])
        map_args.extend(["-map", "1:a"])
        disable_video_audio = ["-an"]
    else:
        map_args.extend(["-map", "0:a"])

    cmd.extend([
        "-vf", pad_filter,
        *disable_video_audio,
        *map_args,
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-b:v", "4500k",
        "-maxrate", "4500k",
        "-bufsize", "9000k",
        "-pix_fmt", "yuv420p",
        "-g", "60",
        "-c:a", "aac",
        "-b:a", "128k",
        "-f", "flv",
        rtmp_url
    ])

    try:
        subprocess.run(cmd, check=True)
        return "Streaming selesai."
    except subprocess.CalledProcessError as e:
        return f"Error saat streaming:\n{e.stderr}"
    except KeyboardInterrupt:
        return "Streaming dihentikan."

def on_submit(video, stream_key, aspect_ratio, music=None):
    if not video or not stream_key.strip():
        return "Harap unggah video dan masukkan Stream Key YouTube Anda."
    return stream_video(video, stream_key.strip(), aspect_ratio, music)

# === BUILD GRADIO UI ===
with gr.Blocks(title="YouTube Live Streamer (Ngrok)") as demo:
    gr.Markdown("# 🌐 YouTube Live Streamer via Ngrok")
    gr.Markdown("""
    Aplikasi ini di-expose ke internet via **ngrok**.  
    - Video & musik akan **loop otomatis**  
    - Jika upload musik → audio video **dimute**  
    - Hanya kamu yang tahu link ini → **jangan bagikan!**
    """)

    with gr.Row():
        video_input = gr.Video(label="Upload Video (Wajib)")
        music_input = gr.Audio(label="Upload Musik (Opsional)", type="filepath")

    stream_key = gr.Textbox(label="YouTube Stream Key", type="password")
    aspect_ratio = gr.Radio(
        choices=["16:9 (Horizontal)", "9:16 (Vertical)"],
        value="16:9 (Horizontal)",
        label="Pilih Aspek Rasio"
    )

    output = gr.Textbox(label="Status", interactive=False)
    submit_btn = gr.Button("Mulai Streaming")
    submit_btn.click(
        fn=on_submit,
        inputs=[video_input, stream_key, aspect_ratio, music_input],
        outputs=output
    )

# === JALANKAN APLIKASI + NGROK ===
if __name__ == "__main__":
    port = 7860

    # Set authtoken ngrok jika tersedia
    if NGROK_TOKEN:
        ngrok.set_auth_token(NGROK_TOKEN)

    # Jalankan Gradio dengan autentikasi
    print(f"🔐 Login required: username='{USERNAME}', password='{PASSWORD}'")
    demo.launch(
        server_name="127.0.0.1",
        server_port=port,
        auth=(USERNAME, PASSWORD),
        prevent_thread_lock=True  # Biar ngrok bisa jalan setelahnya
    )

    # Buka tunnel ngrok
    public_url = ngrok.connect(port)
    print(f"🌍 Aplikasi online di: {public_url}")
    print("⚠️  JANGAN BAGIKAN LINK INI KE SIAPA PUN!")
    print("Tekan Ctrl+C untuk berhenti.")

    try:
        # Tahan program tetap hidup
        gr.close_all()
        input("Tekan Enter untuk keluar...\n")
    except KeyboardInterrupt:
        pass
    finally:
        ngrok.kill()
