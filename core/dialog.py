import platform
import subprocess

def pick_folder():
    """智能跨平台调用系统原生文件夹选择框"""
    system = platform.system().lower()
    release = platform.release().lower()

    try:
        # 1. 纯 Windows 环境
        if system == 'windows':
            import tkinter as tk
            from tkinter import filedialog
            root = tk.Tk()
            root.withdraw()
            root.attributes('-topmost', True) # 强制置顶
            return filedialog.askdirectory()
            
        # 2. WSL 环境 (调用 Windows 弹窗并强制置顶)
        elif 'microsoft' in release or 'wsl' in release:
            # 🚀 终极黑魔法：创建一个不可见的置顶父窗口，防止选择框被其他软件遮挡！
            ps_script = """
            Add-Type -AssemblyName System.Windows.Forms
            $f = New-Object System.Windows.Forms.FolderBrowserDialog
            $f.Description = 'Succuba 工作台 - 请选择目录'
            $form = New-Object System.Windows.Forms.Form
            $form.TopMost = $true
            $form.ShowInTaskbar = $false
            $form.WindowState = 'Minimized'
            $form.Show()
            $form.Activate()
            if ($f.ShowDialog($form) -eq 'OK') { Write-Output $f.SelectedPath }
            $form.Close()
            """
            cmd = ['powershell.exe', '-Sta', '-NoProfile', '-Command', ps_script]
            res = subprocess.run(cmd, capture_output=True)
            
            # 使用 gbk 解码兼容中文 Windows
            win_path = res.stdout.decode('gbk', errors='ignore').strip()
            
            if win_path:
                wsl_res = subprocess.run(['wslpath', '-u', win_path], capture_output=True, text=True)
                return wsl_res.stdout.strip()
                
        # 3. 纯 Mac 环境
        elif system == 'darwin':
            cmd = 'osascript -e "POSIX path of (choose folder)"'
            res = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            return res.stdout.strip()
            
        # 4. 纯 Linux 环境 (带图形界面的 Ubuntu/Debian 等)
        else:
            import tkinter as tk
            from tkinter import filedialog
            root = tk.Tk()
            root.withdraw()
            root.attributes('-topmost', True)
            return filedialog.askdirectory()
            
    except Exception as e:
        print(f"原生弹窗调用失败: {e}")
        
    return ""