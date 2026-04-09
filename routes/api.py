import os
from flask import Blueprint, request, jsonify

from core.dialog import pick_folder
from tasks.scanner import scan_videos
from tasks.convert_silent_video import convert_to_silent
from tasks.convert_webp import convert_to_webp # 引入新模块

api_bp = Blueprint('api', __name__)

@api_bp.route('/pick_folder', methods=['POST'])
def api_pick_folder():
    return jsonify({"success": True, "path": pick_folder()})

@api_bp.route('/scan', methods=['POST'])
def api_scan():
    try:
        files = scan_videos(request.json.get('path', ''))
        return jsonify({"success": True, "files": files})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@api_bp.route('/process', methods=['POST'])
def api_process():
    data = request.json
    task_type = data.get('task_type')
    input_dir = data.get('input_dir')
    output_dir = data.get('output_dir')
    filename = data.get('filename')
    
    if not all([task_type, input_dir, output_dir, filename]):
        return jsonify({"success": False, "error": "参数不完整！"})
        
    input_path = os.path.join(input_dir, filename)
    name, _ = os.path.splitext(filename)
    
    try:
        if task_type == 'silent_video':
            output_path = os.path.join(output_dir, f"{name}_silent.mp4")
            convert_to_silent(input_path, output_path)
            return jsonify({"success": True, "output": output_path})
            
        elif task_type == 'make_webp':  # 🚀 新增业务分支！
            output_path = os.path.join(output_dir, f"{name}.webp")
            convert_to_webp(input_path, output_path)
            return jsonify({"success": True, "output": output_path})
            
        else:
            return jsonify({"success": False, "error": "无法识别的业务类型！"})
            
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})