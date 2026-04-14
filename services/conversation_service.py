import os
import json
import uuid
from datetime import datetime
from models.conversation_model import Conversation, ConversationFile
from config.db_config import db


class ConversationHistoryManager:
    def __init__(self, history_folder, app=None):
        self.history_folder = history_folder
        self.app = app  # 保存app实例引用
        # 确保历史记录目录存在
        if not os.path.exists(self.history_folder):
            os.makedirs(self.history_folder)

    def save_conversation(self, session_id, messages, image_filename_mapping, user_id=None, title=None, model_name="deepseek-chat"):
        """保存对话记录到文件"""
        if not messages:
            return

        # 如果没有提供标题，则自动生成
        if not title:
            title = self.generate_conversation_title(messages)

        file_path = os.path.join(self.history_folder, f"{session_id}.json")
        with open(file_path, 'w', encoding='utf-8') as f:
            data = {
                "session_id": session_id,
                "user_id": user_id,  # 添加用户ID
                "created_at": datetime.now().isoformat(),
                "messages": messages,
                "image_filename": image_filename_mapping.get(session_id) if image_filename_mapping else None,
                "title": title
            }
            json.dump(data, f, ensure_ascii=False)
        
        # 同时保存到数据库
        if user_id is not None:
            self._save_conversation_to_db(session_id, user_id, title, model_name, has_files=self._has_file_in_conversation(session_id))
            # 检查并保存文件记录到数据库
            self._save_file_records_to_db(session_id, user_id, messages)

    def _save_conversation_to_db(self, session_id, user_id, title, model_name, has_files=False):
        """将对话记录保存到数据库"""
        try:
            if self.app:
                with self.app.app_context():  # 使用保存的app实例
                    # 检查是否已存在该对话记录
                    existing_conversation = Conversation.query.filter_by(session_id=session_id).first()
                    
                    if existing_conversation:
                        # 验证用户权限 - 确保不能修改不属于自己的对话
                        if existing_conversation.user_id != user_id:
                            print(f"权限错误: 用户 {user_id} 试图修改不属于自己的对话 {session_id}")
                            return
                        # 更新现有记录
                        existing_conversation.title = title
                        existing_conversation.model_name = model_name
                        existing_conversation.has_files = has_files
                        existing_conversation.updated_at = datetime.utcnow()
                    else:
                        # 创建新记录
                        conversation = Conversation(
                            session_id=session_id,
                            user_id=user_id,
                            title=title,
                            model_name=model_name,
                            history_path=os.path.join(self.history_folder, f"{session_id}.json"),
                            has_files=has_files
                        )
                        db.session.add(conversation)
                    
                    db.session.commit()
            else:
                print("错误: app实例未设置，无法访问数据库")
        except Exception as e:
            print(f"保存对话到数据库失败: {str(e)}")
            try:
                db.session.rollback()
            except:
                pass

    def _save_file_records_to_db(self, session_id, user_id, messages):
        """将对话中的文件记录保存到数据库"""
        try:
            if self.app:
                with self.app.app_context():  # 使用保存的app实例
                    # 遍历消息，查找包含文件的信息
                    for msg in messages:
                        if msg['role'] == 'user':
                            for content in msg['content']:
                                if content['type'] == 'text' and ('\n文档内容:\n' in content['text'] or content['text'].startswith('文档内容:\n')):
                                    # 从文档内容中提取原始文件名
                                    original_name = self._extract_original_filename(content['text'])
                                    if original_name:
                                        # 查找实际存储的文件名
                                        stored_name = self._find_stored_filename(content['text'], original_name)
                                        if stored_name:
                                            # 检查是否已存在该文件记录（基于session_id和stored_name）
                                            existing_file = ConversationFile.query.filter_by(
                                                session_id=session_id,
                                                stored_name=stored_name
                                            ).first()
                                            
                                            # 如果不存在记录，检查是否已经有session_id为None的记录（上传时创建的）
                                            if not existing_file:
                                                existing_file_with_none_session = ConversationFile.query.filter_by(
                                                    session_id=None,
                                                    stored_name=stored_name,
                                                    user_id=user_id
                                                ).first()
                                                if existing_file_with_none_session:
                                                    # 如果存在session_id为None的记录，说明在上传时已创建，只需更新session_id
                                                    existing_file_with_none_session.session_id = session_id
                                                    print(f"更新已存在的文件记录的会话ID: {stored_name}")
                                                else:
                                                    # 只有在完全没有记录时才创建新记录
                                                    file_record = ConversationFile(
                                                        session_id=session_id,
                                                        user_id=user_id,
                                                        file_type='upload',
                                                        original_name=original_name,  # 原始文件名
                                                        stored_name=stored_name,  # 存储的文件名
                                                        file_path=os.path.join(self.app.config['UPLOAD_FOLDER'], stored_name),
                                                        mime_type=self._get_mime_type(stored_name),
                                                        file_size=self._get_file_size(os.path.join(self.app.config['UPLOAD_FOLDER'], stored_name))
                                                    )
                                                    db.session.add(file_record)
                                                    print(f"创建新的文件记录: {original_name} -> {stored_name}")
                    
                    db.session.commit()
            else:
                print("错误: app实例未设置，无法访问数据库")
        except Exception as e:
            print(f"保存文件记录到数据库失败: {str(e)}")
            try:
                db.session.rollback()
            except:
                pass

    def _extract_original_filename(self, text_content):
        """从文本内容中提取原始文件名"""
        import re
        # 检查是否包含文档名称信息
        name_match = re.search(r'文档名称: ([^\n]+)', text_content)
        if name_match:
            return name_match.group(1).strip()
        
        # 检查是否包含文档内容但没有明确文档名称的模式
        if '\n文档内容:\n' in text_content or text_content.startswith('文档内容:\n'):
            # 尝试从文本内容中提取可能的文件名
            # 这里可以添加更多模式来提取文件名
            pass

        return None

    def _find_stored_filename(self, text_content, original_name):
        """根据原始文件名查找存储的文件名"""
        # 从上传目录中查找匹配的文件
        upload_folder = self.app.config['UPLOAD_FOLDER'] if self.app else './uploads'
        if os.path.exists(upload_folder):
            # 如果我们有原始文件名，尝试根据扩展名查找最近的匹配文件
            if original_name:
                original_ext = original_name.rsplit('.', 1)[-1].lower() if '.' in original_name else ''
                # 查找最近创建的具有相同扩展名的文件
                files_with_ext = []
                for filename in os.listdir(upload_folder):
                    if filename.endswith('.' + original_ext):
                        file_path = os.path.join(upload_folder, filename)
                        creation_time = os.path.getctime(file_path)
                        files_with_ext.append((filename, creation_time))

                if files_with_ext:
                    # 按创建时间排序，返回最新的文件
                    files_with_ext.sort(key=lambda x: x[1], reverse=True)
                    return files_with_ext[0][0]
        return None

    def _get_mime_type(self, filename):
        """根据文件扩展名获取MIME类型"""
        import mimetypes
        mime_type, _ = mimetypes.guess_type(filename)
        return mime_type or 'application/octet-stream'

    def _get_file_size(self, file_path):
        """获取文件大小"""
        try:
            return os.path.getsize(file_path)
        except:
            return 0

    def load_conversation(self, session_id):
        """从文件加载对话记录"""
        file_path = os.path.join(self.history_folder, f"{session_id}.json")
        if os.path.exists(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return None

    def get_all_conversations(self, user_id=None):
        """获取所有历史对话列表，可按用户过滤"""
        history = []
        
        # 如果提供了用户ID，优先从数据库获取该用户的对话
        if user_id:
            try:
                if self.app:
                    with self.app.app_context():  # 使用保存的app实例
                        db_conversations = Conversation.query.filter_by(user_id=user_id).order_by(Conversation.updated_at.desc()).all()
                        for conv in db_conversations:
                            # 获取该对话的文件列表，用于确定是否包含文件
                            files = ConversationFile.query.filter_by(session_id=conv.session_id).all()
                            has_files = len(files) > 0
                            
                            history.append({
                                "session_id": conv.session_id,
                                "created_at": conv.created_at.isoformat() if conv.created_at else conv.updated_at.isoformat(),
                                "title": conv.title or '智能对话',
                                "preview": self.get_preview_text_from_file(conv.history_path),
                                "has_files": has_files,  # 更新为基于数据库的文件检查
                                "model_name": conv.model_name
                            })
                else:
                    print("错误: app实例未设置，无法访问数据库")
            except Exception as e:
                print(f"从数据库获取对话历史失败: {str(e)}")
        
        # 如果用户登录但数据库中没有记录，从文件系统获取该用户的数据
        if user_id:
            # 检查文件系统中是否有该用户的数据
            for filename in os.listdir(self.history_folder):
                if filename.endswith('.json'):
                    file_path = os.path.join(self.history_folder, filename)
                    try:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            data = json.load(f)
                            # 只添加当前用户的数据
                            if data.get('user_id') == user_id:
                                # 检查是否已经在数据库中存在（避免重复）
                                session_id_from_file = data['session_id']
                                if not any(conv['session_id'] == session_id_from_file for conv in history):
                                    history.append({
                                        "session_id": data['session_id'],
                                        "created_at": data['created_at'],
                                        "title": data.get('title', '智能对话'),
                                        "preview": self.get_preview_text_from_file(file_path),
                                        "has_files": self._has_file_in_conversation(data['session_id']),
                                        "user_id": data.get('user_id'),  # 添加用户ID信息
                                        "model_name": data.get('model_name', 'unknown')
                                    })
                    except Exception as e:
                        print(f"加载历史记录错误 {filename}: {str(e)}")
        
        # 如果没有用户ID（未登录），获取所有对话（但实际前端不会调用这个）
        elif not user_id:
            for filename in os.listdir(self.history_folder):
                if filename.endswith('.json'):
                    file_path = os.path.join(self.history_folder, filename)
                    try:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            data = json.load(f)
                            history.append({
                                "session_id": data['session_id'],
                                "created_at": data['created_at'],
                                "title": data.get('title', '智能对话'),
                                "preview": self.get_preview_text_from_file(file_path),
                                "has_files": self._has_file_in_conversation(data['session_id']),
                                "user_id": data.get('user_id'),  # 添加用户ID信息
                                "model_name": data.get('model_name', 'unknown')
                            })
                    except Exception as e:
                        print(f"加载历史记录错误 {filename}: {str(e)}")
        
        history.sort(key=lambda x: x['created_at'], reverse=True)
        return history

    def _has_file_in_conversation(self, session_id):
        """检查对话中是否包含文件"""
        # 尝试从文件加载对话来检查是否有文件
        file_path = os.path.join(self.history_folder, f"{session_id}.json")
        if os.path.exists(file_path):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    # 检查消息中是否包含图片URL或文件
                    for msg in data.get('messages', []):
                        if msg.get('role') == 'user':
                            for content in msg.get('content', []):
                                if content.get('type') in ['image_url', 'file']:
                                    return True
            except:
                pass
        return False

    def get_preview_text_from_file(self, file_path):
        """从文件获取预览文本"""
        if os.path.exists(file_path):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for msg in data.get('messages', []):
                        if msg.get('role') == 'assistant':
                            for content in msg.get('content', []):
                                if content.get('type') == 'text':
                                    return content['text'][:50] + '...' if len(content['text']) > 50 else content['text']
            except Exception as e:
                print(f"获取预览文本失败: {str(e)}")
        return '无内容'

    def delete_conversation(self, session_id, upload_folder, image_filename_mapping):
        """删除历史对话记录"""
        file_path = os.path.join(self.history_folder, f"{session_id}.json")
        image_file = image_filename_mapping.get(session_id) if image_filename_mapping else None

        # 删除对话记录
        if os.path.exists(file_path):
            os.remove(file_path)

        # 删除关联的图片文件
        if image_file:
            image_path = os.path.join(upload_folder, image_file)
            if os.path.exists(image_path):
                os.remove(image_path)
        
        # 同时删除数据库中的记录
        try:
            if self.app:
                with self.app.app_context():  # 使用保存的app实例
                    conversation = Conversation.query.filter_by(session_id=session_id).first()
                    if conversation:
                        db.session.delete(conversation)
                        db.session.commit()
            else:
                print("错误: app实例未设置，无法访问数据库")
        except Exception as e:
            print(f"删除数据库对话记录失败: {str(e)}")
            try:
                db.session.rollback()
            except:
                pass

        return True

    def generate_conversation_title(self, messages):
        """智能生成对话标题"""
        # 关键词列表，用于识别对话主题
        topic_keywords = {
            "编程": ["代码", "编程", "Python", "Java", "JavaScript", "函数", "算法", "bug", "调试"],
            "学习": ["学习", "教育", "课程", "学校", "考试", "作业", "知识"],
            "工作": ["工作", "项目", "会议", "汇报", "职场", "同事", "任务"],
            "生活": ["生活", "日常", "家庭", "朋友", "娱乐", "休闲", "爱好"],
            "技术": ["技术", "科技", "AI", "人工智能", "机器学习", "数据", "系统"],
            "健康": ["健康", "运动", "饮食", "医疗", "健身", "养生"],
            "旅行": ["旅行", "旅游", "景点", "酒店", "机票", "行程"]
        }

        # 首先尝试从用户消息中提取主题
        for msg in messages:
            if msg['role'] == 'user':
                for content in msg['content']:
                    if content['type'] == 'text':
                        user_text = content['text'].lower()

                        # 检查关键词匹配
                        for topic, keywords in topic_keywords.items():
                            for keyword in keywords:
                                if keyword.lower() in user_text:
                                    # 提取前20个字符作为具体描述
                                    preview = user_text[:30].strip()
                                    if len(user_text) > 30:
                                        preview += "..."
                                    return f"{topic} - {preview}"

                        # 如果没有匹配到特定主题，使用第一句话作为标题
                        first_sentence = user_text[:30].strip()
                        if len(first_sentence) > 5:
                            return first_sentence[:25] + '...' if len(first_sentence) > 25 else first_sentence
                        break

        # 尝试从助手回复中提取信息
        for msg in messages:
            if msg['role'] == 'assistant':
                for content in msg['content']:
                    if content['type'] == 'text':
                        assistant_text = content['text']
                        # 提取第一句话
                        first_sentence = assistant_text.split('。')[0] if '。' in assistant_text else assistant_text
                        if first_sentence and len(first_sentence) > 10:
                            return first_sentence[:20] + '...' if len(first_sentence) > 20 else first_sentence
                        break

        # 默认标题
        return f"对话 - {datetime.now().strftime('%m/%d %H:%M')}"

    def get_preview_text(self, messages):
        """生成预览文本"""
        for msg in messages:
            if msg['role'] == 'assistant':
                for content in msg['content']:
                    if content['type'] == 'text':
                        return content['text'][:50] + '...' if len(content['text']) > 50 else content['text']
        return '无内容'