import os
import shutil
from urllib.parse import urlparse
import subprocess

def is_youtube(url: str) -> bool:
    parsed = urlparse(url)
    return "youtube.com" in parsed.netloc or "youtu.be" in parsed.netloc

def clean_folder(folder: str):
    if not os.path.exists(folder):
        return
    for f in os.listdir(folder):
        path = os.path.join(folder, f)
        if os.path.isfile(path) and not f.lower().endswith(".mp4"):
            try:
                os.remove(path)
            except Exception as e:
                print(f"Не вдалося видалити файл {path}: {e}")
        elif os.path.isdir(path):
            try:
                shutil.rmtree(path)
            except Exception as e:
                print(f"Не вдалося видалити папку {path}: {e}")



def download_video(url: str, quality: str, folder: str):
    output = f"{folder}/%(title)s.%(ext)s"

    if quality == "best":
        fmt = "best[ext=mp4]/best"
    elif quality == "720":
        fmt = "best[height<=720][ext=mp4]"
    elif quality == "480":
        fmt = "best[height<=480][ext=mp4]"
    else:
        fmt = "best"

    cmd = ["yt-dlp", "-f", fmt, "-o", output, url]
    subprocess.run(cmd, check=True)