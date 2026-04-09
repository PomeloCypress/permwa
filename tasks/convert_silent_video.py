import os
import subprocess
import platform
from core.ffmpeg_locator import get_ffmpeg_path

def convert_to_silent(input_path, output_path):
    FFMPEG_EXE = get_ffmpeg_path()
    if not FFMPEG_EXE:
        raise FileNotFoundError("未找到完整版 FFmpeg 引擎！请先运行 install.py 下载。")
    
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
            
    # 5090 极限硬件压缩方案
    nvenc_command = [
        FFMPEG_EXE, "-y", "-i", actual_input, "-an",
        "-c:v", "hevc_nvenc", "-preset", "p7", "-tune", "hq", 
        "-rc", "vbr", "-cq", "38", "-multipass", "2",
        "-spatial-aq", "1", "-temporal-aq", "1", "-bf", "4", "-b_ref_mode", "middle", "-rc-lookahead", "32",
        "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2", "-movflags", "faststart", actual_output
    ]
    
    # 12600KF CPU 兜底
    cpu_command = [
        FFMPEG_EXE, "-y", "-i", actual_input, "-an",
        "-c:v", "libx265", "-tag:v", "hvc1", "-crf", "30", "-preset", "slow",
        "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2", "-movflags", "faststart", actual_output
    ]
    
    try:
        res = subprocess.run(nvenc_command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if res.returncode != 0:
            err = res.stderr.decode('utf-8', errors='ignore')
            if "nvenc" in err.lower():
                res_cpu = subprocess.run(cpu_command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                if res_cpu.returncode != 0:
                    raise RuntimeError(f"CPU 兜底失败: {res_cpu.stderr.decode('utf-8', errors='ignore')[-200:]}")
            else:
                raise RuntimeError(err[-200:])
        return True
    except Exception as e:
        raise RuntimeError(str(e))