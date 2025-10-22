import os
import subprocess
import gradio as gr

def stream_video(video_path, stream_key, aspect_ratio, music_path=None):
    if not video_path or not stream_key:
        return "Error: Video atau Stream Key tidak diberikan."

    # Tentukan resolusi berdasarkan rasio
    if aspect_ratio == "9:16 (Vertical)":
        width, height = 1080, 1920
    else:  # 16:9
        width, height = 1920, 1080

    pad_filter = f"scale={width}:{height}:force_original_aspect_ratio=decrease,pad={width}:{height}:(ow-iw)/2:(oh-ih)/2"
    rtmp_url = f"rtmp://a.rtmp.youtube.com/live2/{stream_key}"

    # Siapkan argumen FFmpeg
    cmd = ["ffmpeg", "-stream_loop", "-1", "-re", "-i", video_path]

    map_args = ["-map", "0:v"]  # Selalu ambil video dari input pertama
    disable_video_audio = []

    if music_path:
        # Gunakan musik eksternal → loop juga, dan ganti audio
        cmd.extend(["-stream_loop", "-1", "-i", music_path])
        map_args.extend(["-map", "1:a"])  # Ambil audio dari input kedua (musik)
        disable_video_audio = ["-an"]  # Nonaktifkan audio asli video
    else:
        # Gunakan audio asli dari video
        map_args.extend(["-map", "0:a"])

    # Gabungkan semua argumen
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
        return "Streaming dihentikan oleh pengguna."

def on_submit(video, stream_key, aspect_ratio, music=None):
    if not video or not stream_key.strip():
        return "Harap unggah video dan masukkan Stream Key YouTube Anda."
    return stream_video(video, stream_key.strip(), aspect_ratio, music)

with gr.Blocks(title="YouTube Live Streamer") as demo:
    gr.Markdown("# 🎥🔄🎵 YouTube Live Streamer")
    gr.Markdown("""
    Aplikasi ini memungkinkan Anda streaming langsung ke YouTube dengan:
    - Video yang di-loop otomatis  
    - Musik opsional (jika diupload, audio video dimatikan)  
    - Pilihan rasio: **16:9** (landscape) atau **9:16** (portrait)  
    - Input Stream Key YouTube  
    """)

    with gr.Row():
        video_input = gr.Video(label="Upload Video (Wajib)")
        music_input = gr.Audio(label="Upload Musik (Opsional)", type="filepath")

    stream_key = gr.Textbox(label="YouTube Stream Key", type="password", placeholder="Contoh: abcd-efgh-ijkl-mnop")
    aspect_ratio = gr.Radio(
        choices=["16:9 (Horizontal)", "9:16 (Vertical)"],
        value="16:9 (Horizontal)",
        label="Pilih Aspek Rasio"
    )

    output = gr.Textbox(label="Status", interactive=False)
    submit_btn = gr.Button("Mulai Streaming (Loop Otomatis)")
    submit_btn.click(
        fn=on_submit,
        inputs=[video_input, stream_key, aspect_ratio, music_input],
        outputs=output
    )

if __name__ == "__main__":
    port = int(os.getenv("PORT", 7860))
    demo.launch(server_name="0.0.0.0", server_port=port)
