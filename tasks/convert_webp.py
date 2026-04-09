import os
import subprocess
import platform
from core.ffmpeg_locator import get_ffmpeg_path

def convert_to_webp(input_path, output_path):
    """将视频转换为体积极小的高清 WebP 动图"""
    FFMPEG_EXE = get_ffmpeg_path()
    if not FFMPEG_EXE:
        raise FileNotFoundError("未找到完整版 FFmpeg 引擎！")
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    release = platform.release().lower()
    is_wsl = 'microsoft' in release or 'wsl' in release
    
    actual_input = input_path
    actual_output = output_path
    
    if is_wsl and FFMPEG_EXE.endswith('.exe'):
        try:
            actual_input = subprocess.run(["wslpath", "-w", input_path], capture_output=True, text=True).stdout.strip()
            actual_output = subprocess.run(["wslpath", "-w", output_path], capture_output=True, text=True).stdout.strip()
        except Exception:
            pass
            
    # WebP 核心压缩参数 (针对社交媒体优化)
    command = [
        FFMPEG_EXE, "-y",
        "-i", actual_input,
        "-vcodec", "libwebp",      # 使用 WebP 编码器
        "-lossless", "0",          # 关闭无损 (启用有损高压缩)
        "-qscale", "70",           # 画质 0-100 (70 是画质与体积的完美平衡点)
        "-preset", "picture",      # 预设模式
        "-loop", "0",              # 0 表示无限循环播放
        "-an",                     # 动图不需要声音
        "-vf", "fps=15,scale=640:-1", # 降维打击：将帧率降为15，宽度缩至640像素，体积暴降！
        actual_output
    ]
    
    try:
        res = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if res.returncode != 0:
            raise RuntimeError(res.stderr.decode('utf-8', errors='ignore')[-200:])
        return True
    except Exception as e:
        raise RuntimeError(str(e))