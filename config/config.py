import os
import sys


def resource_path(relative_path):
    """ 获取打包后的资源绝对路径 """
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


class Config:
    # 基础配置
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key'
    
    # 文件上传配置
    UPLOAD_FOLDER = resource_path('uploads')
    MAX_CONTENT_LENGTH = 100 * 1024 * 1024  # 100MB
    
    # 对话历史配置
    HISTORY_FOLDER = 'conversation_history'
    
    # 允许的文件扩展名
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif','pdf','doc','docx','ppt','pptx','xls','xlsx','txt'}
    
    # 模型配置
    MODEL_CONFIGS = {
        "mimo-v2-flash": {
            "base_url": "https://api.xiaomimimo.com/v1",
            "api_key": "",
            "supports_images": False,
            "display_name": "Mimo",
            "api_model_name": "mimo-v2-flash"  # API调用时使用的实际模型名称
        },
        "deepseek-chat": {
            "base_url": "https://api.deepseek.com/v1",
            "api_key": "",
            "supports_images": False,
            "display_name": "DeepSeek",
            "api_model_name": "deepseek-chat"  # API调用时使用的实际模型名称
        }
    }