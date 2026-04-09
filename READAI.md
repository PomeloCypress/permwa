# Permwa (Local Video Tools) - AI 维护与架构指北

> **致未来的 AI 助手 / 开发者：**
> 当你读取到这份文档时，请将其作为当前项目的核心上下文。这是一个主打“全本地化运行、极速打包、极速执行”的 **Local Web App** 架构。项目通过 Web 提供现代化的 UI 控制，底层由 Python 拥有宿主机的最高文件系统与硬件调用权限。

## 1. 核心技术栈 (Tech Stack)

- **底层运行环境**: Python 3.10+ (完全本地运行，不依赖云端 API)。
- **包管理器**: `uv` (Astral 团队出品的 Rust 级极速包管理器，替代 pip/poetry)。
- **Web 框架**: Flask (纯后端的 API 路由与 Jinja2 模板渲染)。
- **前端架构**:
  - HTML5 + TailwindCSS (CDN) + Lucide Icons / FontAwesome。
  - **原生组件化**: 抛弃复杂的前端构建流 (Webpack/Vite)，利用 Flask 的 `{% include %}` 实现 HTML 的碎片化组装。
  - **全局状态总线**: 采用纯原生 JavaScript 构建 `window.AppStore`，实现跨组件的无感通信与数据隔离。
- **媒体处理引擎**: FFmpeg (本地独立二进制 `ffmpeg.exe`)。**注意：为支持 RTX 5090 等硬件加速，已弃用 `imageio-ffmpeg`，改为启动前脚本自动下载完整编译版。**

## 2. 核心架构与目录解析 (Directory Structure)

    📁 permwa/
     ├── 📄 app.py                  # Flask 核心启动文件 (配置了无缓存与 Debug 热更)
     ├── 📄 install.py              # 环境自检与全自动下载 FFmpeg 完整版 (带进度条)
     ├── 📁 core/                   # 核心黑魔法模块
     │    ├── 📄 dialog.py          # 跨系统原生文件夹选择弹窗穿透
     │    └── 📄 ffmpeg_locator.py  # FFmpeg 引擎智能路径雷达
     ├── 📁 tasks/                  # 具体的媒体处理业务层 (解耦)
     │    ├── 📄 scanner.py         # 视频后缀过滤与扫描器
     │    ├── 📄 convert_silent_video.py # 转无声视频 (内含 NVENC 极限调优参数)
     │    └── 📄 convert_webp.py    # 提取 WebP 高清动图
     ├── 📁 routes/
     │    └── 📄 api.py             # 统一的 API 接口分发中枢
     ├── 📁 scripts/                # 开发者工具链
     │    ├── 📄 dev.sh             # 开发者极速启动脚本 (先跑 install 再跑 app)
     │    └── 📄 build_dist.sh      # uv 极速导出 requirements.txt 工具
     └── 📁 templates/              # 视图层
          ├── 📄 index.html         # 主框架基座 (仅做组件引入)
          └── 📁 components/        # 切碎的积木组件 (header, config, task, queue, js)

## 3. 关键黑魔法与踩坑记录 (Gotchas & Workarounds)

在未来新增代码或修改逻辑时，**请务必注意以下历史天坑**：

### 3.1 WSL2 与 Windows 的跨次元路径调用 (极其重要)

- **问题**: 前端在 WSL 选取的路径为 `/mnt/d/Videos`，但在 WSL 内部唤起 Windows 原生的 `ffmpeg.exe` 时，exe 无法识别 Linux 挂载路径。
- **解决方案**: 在所有调用 `subprocess` 唤醒 exe 之前，必须使用 `wslpath -w` 将其动态翻译为 `D:\Videos` 格式！(代码详见 `tasks/` 下的各个业务模块)。

### 3.2 PowerShell 弹窗无响应挂起 (STA 线程坑)

- **问题**: 从 WSL2 调用 Windows 弹窗 `FolderBrowserDialog` 时，终端直接卡死无响应。
- **解决方案**: `core/dialog.py` 中的 `powershell.exe` 调用必须显式增加 `-Sta` 参数，且需创建一个隐藏的 TopMost 父窗口挂载它，防止弹窗被编辑器或其他窗口遮挡导致死锁。

### 3.3 RTX 5090 NVENC 硬件加速与兜底策略

- **问题**: 默认的 FFmpeg 不支持硬件编码。
- **解决方案**: 系统会在启动时 (`install.py`) 下载带有 NVENC 的独立版。代码中采用 **“优先 5090 极限参数 (HEVC_NVENC + B帧控制 + 空间自适应) 狂飙，若失败/不支持则自动降级 (Fallback) 到 CPU libx265 软解”** 的双轨策略，保证在任何机器上都不会崩溃。

### 3.4 纯原生 JavaScript 组件化状态管理

为了在避免引入 React/Vue 的前提下实现松耦合，我们使用了 `window.AppStore`。

- 新增组件时，尽量不要在组件内部声明局部全局变量。
- 把需要共享的数据统一定义在 `AppStore` 中，通过调用全局暴露的更新函数 (如 `updateMasterButton()`) 触发其他组件重新渲染 UI。

### 3.5 WSL2 中 inotify 监听失效 (热更新)

- **问题**: WSL2 与宿主机的时钟/文件系统同步误差，会导致 `livereload` 等热更新中间件陷入无限死循环刷新。
- **解决方案**: 放弃花哨的前端热更新，回归 Flask 原生的 `app.run(debug=True)`，配合向 HTTP Header 注入强制禁用缓存 (`Cache-Control: no-cache`)。修改代码后，终端自动重启后端，浏览器**手动按 F5** 即可无缝查看最新变更。

## 4. 扩展新功能指南 (How to Add Features)

如果未来需要新增诸如 **"视频自动打码"** 或 **"提取音频"** 功能，遵循以下标准流程：

1. **后端业务**: 在 `tasks/` 目录下新建一个 `extract_audio.py` 文件，实现基于 FFmpeg 的核心处理函数。
2. **后端路由**: 在 `routes/api.py` 中，将其导入，并在 `/api/process` 的 `if/else` 分支中为其分配一个 `task_type` 标识 (如 `extract_audio`)。
3. **前端 UI**:
   - 打开 `templates/components/task_selector.html`。
   - 复制一个现成的 `<label>` 元素，将其 `value` 改为 `extract_audio`。
   - 刷新网页，新功能即刻生效。整个系统的状态调度、排队、报错、UI 刷新已全部由底层架构自动接管！
