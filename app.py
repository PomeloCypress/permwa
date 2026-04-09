import os
import threading
import webbrowser
from flask import Flask, render_template
from routes.api import api_bp

app = Flask(__name__)

# 🚀 彻底禁用 Flask 模板缓存，确保手动刷新(F5)绝对生效
app.config['TEMPLATES_AUTO_RELOAD'] = True
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0
app.jinja_env.auto_reload = True

# 注册 API 路由
app.register_blueprint(api_bp, url_prefix='/api')

@app.route('/')
def index():
    return render_template('index.html')

@app.after_request
def add_header(r):
    """强制浏览器不缓存任何请求，配合 F5 秒级热更"""
    r.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    r.headers["Pragma"] = "no-cache"
    r.headers["Expires"] = "0"
    return r

def open_browser():
    webbrowser.open_new("http://127.0.0.1:5000")

if __name__ == '__main__':
    print("==================================================")
    print("🚀 Permwa 核心引擎已启动 (v5.0 稳定刷新版)")
    print("🌐 控制台地址: http://127.0.0.1:5000")
    print("==================================================")
    
    # 保证只在主进程打开一次浏览器
    if os.environ.get('WERKZEUG_RUN_MAIN') != 'true':
        threading.Timer(1.0, open_browser).start()
        
    # 放弃水土不服的 livereload，回归 Flask 官方最稳定的 Debug 模式
    app.run(host='127.0.0.1', port=5000, debug=True)