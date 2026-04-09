import os
import shutil
import platform
import subprocess

def get_ffmpeg_path():
    """🚀 智能寻找完整的 FFmpeg 引擎 (跨平台 + WSL2 穿透架构)"""
    system = platform.system().lower()
    release = platform.release().lower()
    is_wsl = 'microsoft' in release or 'wsl' in release

    # 1. 优先找项目根目录下的自定义完整版 (Windows 或 WSL2 跨次元调用)
    if os.path.exists("./ffmpeg.exe"):
        return "./ffmpeg.exe"
    if os.path.exists("./ffmpeg"):
        return "./ffmpeg"

    # 2. WSL2 专属黑魔法：去 Windows 宿主机的全局环境里找
    if is_wsl:
        try:
            res = subprocess.run(["where.exe", "ffmpeg"], capture_output=True, text=True)
            if res.returncode == 0:
                win_path = res.stdout.splitlines()[0].strip() 
                wsl_res = subprocess.run(["wslpath", "-u", win_path], capture_output=True, text=True)
                return wsl_res.stdout.strip()
        except Exception:
            pass

    # 3. 兜底方案：寻找当前操作系统的全局环境变量
    global_ffmpeg = shutil.which("ffmpeg")
    if global_ffmpeg:
        return global_ffmpeg
        
    return None