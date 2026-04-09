import os
import sys
import platform
import urllib.request
import zipfile
import shutil

# 🚀 使用官方稳定提供 .zip 格式且包含 NVENC (显卡加速) 的编译版
FFMPEG_URL = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"
ZIP_NAME = "ffmpeg_temp.zip"
TARGET_EXE = "ffmpeg.exe"

def reporthook(block_num, block_size, total_size):
    """在终端渲染一个漂亮的下载进度条"""
    downloaded = block_num * block_size
    if total_size > 0:
        percent = min(100, downloaded * 100 / total_size)
        mb_downloaded = downloaded / (1024 * 1024)
        mb_total = total_size / (1024 * 1024)
        
        bar_length = 30
        filled_length = int(bar_length * percent // 100)
        bar = '█' * filled_length + '-' * (bar_length - filled_length)
        
        sys.stdout.write(f"\r🚀 下载进度: |{bar}| {percent:.1f}% ({mb_downloaded:.1f}MB / {mb_total:.1f}MB)")
        sys.stdout.flush()

def download_and_extract_ffmpeg():
    print("==================================================")
    print(" 🎬 Permwa 环境初始化: 检测到缺少完整版 FFmpeg引擎")
    print("==================================================")
    print("⚡ 正在为您自动获取带 NVENC (显卡加速) 的完整引擎，请稍候...")
    
    try:
        # 1. 下载 Zip 文件
        urllib.request.urlretrieve(FFMPEG_URL, ZIP_NAME, reporthook)
        print("\n\n📦 下载完成！正在进行『隔空取物』提取核心引擎...")

        # 2. 遍历 Zip 内部，只提取 bin/ffmpeg.exe
        extracted = False
        with zipfile.ZipFile(ZIP_NAME, 'r') as z:
            for file_info in z.infolist():
                # 无视顶层文件夹叫什么，只要是以 bin/ffmpeg.exe 结尾的就提取
                if file_info.filename.endswith('bin/ffmpeg.exe'):
                    # 提取到根目录
                    with z.open(file_info) as source, open(TARGET_EXE, 'wb') as target:
                        shutil.copyfileobj(source, target)
                    extracted = True
                    break

        if extracted:
            print(f"✅ 成功提取 {TARGET_EXE} 到项目根目录！")
        else:
            print("❌ 提取失败：在压缩包中未找到 ffmpeg.exe")

    except Exception as e:
        print(f"\n❌ 下载或解压过程中发生错误: {e}")
        print(f"👉 请手动访问 {FFMPEG_URL} 下载。解压后将 bin/ffmpeg.exe 放到本目录下。")
        
    finally:
        # 3. 销毁庞大的临时压缩包
        if os.path.exists(ZIP_NAME):
            os.remove(ZIP_NAME)
            print("🧹 临时压缩包已清理。")

def main():
    system = platform.system().lower()
    release = platform.release().lower()
    is_wsl = 'microsoft' in release or 'wsl' in release
    
    if os.path.exists(TARGET_EXE):
        print(f"✨ [环境自检] 已发现本地高配版引擎 {TARGET_EXE}，跳过下载。")
        return

    if system == 'windows' or is_wsl:
        download_and_extract_ffmpeg()
    else:
        print("✨ [环境自检] 当前为纯 Linux/Mac 系统，请确保已安装 ffmpeg。")
        print("👉 Mac: brew install ffmpeg | Ubuntu: sudo apt install ffmpeg")

if __name__ == "__main__":
    main()