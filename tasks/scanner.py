import os

def scan_videos(dir_path):
    if not os.path.exists(dir_path):
        raise FileNotFoundError(f"找不到目录：{dir_path}")
    
    try:
        all_items = os.listdir(dir_path)
    except Exception as e:
        raise RuntimeError(f"读取权限拒绝: {e}")
        
    valid_exts = ('.mp4', '.mov', '.mkv', '.avi', '.ts', '.wmv')
    files = []
    
    for f in all_items:
        full_path = os.path.join(dir_path, f)
        if os.path.isfile(full_path):
            f_lower = f.lower()
            # 过滤规则：支持常规视频，且排除已被压制的 _silent 和 .webp 文件
            if f_lower.endswith(valid_exts) and not f_lower.endswith('_silent.mp4') and not f_lower.endswith('.webp'):
                files.append(f)
                
    return sorted(files)