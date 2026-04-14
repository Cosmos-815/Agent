import atexit
import os
import sys
from flask import Flask, send_from_directory
from flask_session import Session
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config.config import Config, resource_path
from config.db_config import init_db
from models.model_manager import ModelManager
from utils.upload_manager import UploadManager
from services.conversation_service import ConversationHistoryManager
app = Flask(__name__, 
            template_folder=resource_path('templates'),
            static_folder=resource_path('static'))
app.config.from_object(Config)

# 初始化数据库
init_db(app)

# 配置会话
app.config['SESSION_TYPE'] = 'filesystem'  # 使用文件系统存储会话
app.config['SESSION_PERMANENT'] = False
app.config['SESSION_USE_SIGNER'] = True
app.config['SESSION_KEY_PREFIX'] = 'assistant:'
Session(app)

upload_manager = UploadManager(app.config['UPLOAD_FOLDER'], app.config['ALLOWED_EXTENSIONS'])
model_manager = ModelManager(app.config['MODEL_CONFIGS'])
conversation_service = ConversationHistoryManager(app.config['HISTORY_FOLDER'], app)
image_filename_mapping = {}
conversations = {}
from routes.routes import create_routes
app.register_blueprint(create_routes(app, model_manager, upload_manager, conversation_service, image_filename_mapping))
@app.route('/frontend/<path:filename>')
def frontend_files(filename):
    return send_from_directory(resource_path('frontend'), filename)
def cleanup():
    """程序退出时清理临时映射"""
    global image_filename_mapping
    image_filename_mapping.clear()
atexit.register(cleanup)
if __name__ == '__main__':
    os.makedirs(resource_path('uploads'), exist_ok=True)
    os.makedirs(resource_path('conversation_history'), exist_ok=True)
    app.run(debug=False, port=5001, host='0.0.0.0')