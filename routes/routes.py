from flask import Blueprint, request, Response, send_from_directory, jsonify, url_for, render_template, session
import uuid
import base64
import json
import time
import os
from services.auth_service import AuthService
from services.token_service import TokenService
from config.db_config import db
from models.conversation_model import ConversationFile

def create_routes(app, model_manager, upload_manager, conversation_service, image_filename_mapping):
    """创建路由蓝图"""
    routes = Blueprint('routes', __name__)
    
    # 初始化认证服务
    auth_service = AuthService()

    @routes.route('/register', methods=['POST'])
    def register():
        """用户注册"""
        try:
            data = request.json
            username = data.get('username')
            email = data.get('email', '')
            phone = data.get('phone', '')
            password = data.get('password')
            role = data.get('role', 'user')  # 默认为普通用户
            
            if not username or not password or not phone or not email:
                return jsonify({"success": False, "message": "必填项目不能为空"}), 400

            # 验证角色参数
            if role not in ['user', 'admin']:
                role = 'user'  # 默认为普通用户

            success, message, user = auth_service.register_user(username, email, phone, password, role)
            
            if success:
                # 将用户信息存储到session
                session['user_id'] = user.user_id
                session['username'] = user.username
                return jsonify({
                    "success": True, 
                    "message": message,
                    "user": user.to_dict()
                })
            else:
                return jsonify({"success": False, "message": message}), 400
        except Exception as e:
            return jsonify({"success": False, "message": f"注册失败: {str(e)}"}), 500

    @routes.route('/login', methods=['POST'])
    def login():
        """用户登录"""
        try:
            data = request.json
            identifier = data.get('identifier')  # 用户名、邮箱或手机号
            password = data.get('password')

            if not identifier or not password:
                return jsonify({"success": False, "message": "账号和密码不能为空"}), 400

            success, message, user = auth_service.login_user(identifier, password)
            
            if success:
                # 将用户信息存储到session
                session['user_id'] = user.user_id
                session['username'] = user.username
                return jsonify({
                    "success": True,
                    "message": message,
                    "user": user.to_dict()
                })
            else:
                return jsonify({"success": False, "message": message}), 400
        except Exception as e:
            return jsonify({"success": False, "message": f"登录失败: {str(e)}"}), 500

    @routes.route('/logout', methods=['POST'])
    def logout():
        """用户登出"""
        session.clear()
        return jsonify({"success": True, "message": "登出成功"})

    @routes.route('/user', methods=['GET'])
    def get_current_user():
        """获取当前登录用户信息"""
        user_id = session.get('user_id')
        if user_id:
            # 从数据库获取用户
            from models.user_model import User
            user = User.query.get(user_id)  # 这里使用user_id是正确的，因为User模型的主键是user_id
            if user:
                return jsonify({
                    "success": True,
                    "user": user.to_dict()
                })
        return jsonify({"success": False, "message": "未登录"}), 401

    @routes.route('/models', methods=['GET'])
    def get_models():
        """获取可用模型列表"""
        models_list = model_manager.get_available_models()
        return jsonify({
            "models": models_list,
            "current_model": model_manager.current_model
        })

    @routes.route('/switch-model', methods=['POST'])
    def switch_model():
        """切换模型"""
        try:
            data = request.json
            new_model = data.get('model')

            success, message = model_manager.switch_model(new_model)
            
            if success:
                return jsonify({
                    "success": True, 
                    "current_model": model_manager.current_model,
                    "message": message
                })
            else:
                return jsonify({"success": False, "error": message}), 400
                
        except RuntimeError as e:
            return jsonify({"success": False, "error": str(e)}), 423
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500

    @routes.route('/uploads/<filename>')
    def uploaded_file(filename):
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

    @routes.route('/upload', methods=['POST'])
    def upload_document():
        if 'document' not in request.files and 'image' not in request.files:
            return {'success': False, 'error': '未选择文件'}, 400

        # 检查是上传文档还是图片
        file = request.files.get('document') or request.files.get('image')
        if file.filename == '':
            return {'success': False, 'error': '空文件名'}, 400

        if not upload_manager.allowed_file(file.filename):
            return {'success': False, 'error': '仅支持PDF, DOC, DOCX, PPT, PPTX, XLS, XLSX, TXT, PNG, JPG, JPEG, GIF'}, 400

        try:
            # 生成安全的文件名
            filename = f"{uuid.uuid4().hex}.{file.filename.rsplit('.', 1)[1].lower()}"
            file_path = upload_manager.save_uploaded_file(file, filename)
            
            # 检查是否是文档类型，如果是则提取文本
            file_ext = file.filename.rsplit('.', 1)[1].lower()
            document_content = ""
            is_document = file_ext in ['pdf', 'docx', 'txt', 'pptx', 'xlsx', 'xls']
            
            if is_document:
                # 对于文档，只保存文件并返回文档信息，不立即处理内容
                result = {
                    'success': True,
                    'documentUrl': url_for('routes.uploaded_file', filename=filename),
                    'documentName': file.filename,  # 原始文件名
                    'documentType': file_ext,
                    'filename': filename  # 返回存储的文件名，用于后续处理
                }
                
                # 如果用户已登录，记录文件信息到数据库
                user_id = session.get('user_id')
                if user_id:
                    try:
                        if app:
                            with app.app_context():
                                # 创建文件记录
                                file_record = ConversationFile(
                                    session_id=None,  # 会话ID将在用户发送消息时设置
                                    user_id=user_id,
                                    file_type='upload',
                                    original_name=file.filename,  # 原始文件名
                                    stored_name=filename,  # 存储后的文件名
                                    file_path=file_path,
                                    mime_type=request.content_type or f'application/{file_ext}',
                                    file_size=os.path.getsize(file_path)
                                )
                                db.session.add(file_record)
                                db.session.commit()
                                print(f"已记录文件信息到数据库: 原始文件名={file.filename}, 存储文件名={filename}")
                    except Exception as e:
                        print(f"记录文件信息到数据库失败: {str(e)}")
                        try:
                            db.session.rollback()
                        except:
                            pass
                
                # 在返回结果中同时包含原始文件名和存储文件名
                result['originalName'] = file.filename  # 添加原始文件名
                return result
            else:
                # 原有的图片处理逻辑
                upload_manager.compress_image(file_path)

                with open(file_path, "rb") as image_file:
                    encoded_image = base64.b64encode(image_file.read()).decode('utf-8')

                new_session_id = str(uuid.uuid4())
                image_filename_mapping[new_session_id] = filename
                
                # 初始化对话历史
                from app import conversations
                conversations[new_session_id] = [{
                    "role": "user",
                    "content": [
                        {"type": "text", "text": "分析这张图片"},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{encoded_image}"
                            }
                        }
                    ]
                }]

                return {
                    'success': True,
                    'imageUrl': url_for('routes.uploaded_file', filename=filename),
                    'sessionId': new_session_id
                }

        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

    @routes.route('/chat', methods=['POST'])  # 改为POST方法以支持JSON数据
    def chat_stream():
        # 从请求体获取数据
        data = request.json
        session_id = data.get('session_id')
        user_input = data.get('message', '').strip()
        document_info = data.get('document')

        # 获取当前用户ID（在请求上下文中）
        user_id = session.get('user_id')

        # 访问全局对话存储
        from app import conversations
        
        if not session_id:
            session_id = str(uuid.uuid4())
            conversations[session_id] = []
        elif session_id not in conversations:
            loaded_data = conversation_service.load_conversation(session_id)
            if loaded_data and 'messages' in loaded_data:
                conversations[session_id] = loaded_data['messages']
            else:
                conversations[session_id] = []

        # 准备用户消息内容
        user_message_content = []
        
        # 添加文本内容
        if user_input:
            user_message_content.append({"type": "text", "text": user_input})
        
        # 如果有文档，读取文档内容并添加到消息中
        if document_info:
            document_filename = document_info.get('filename')
            if document_filename:
                # 构建文档路径
                document_path = os.path.join(app.config['UPLOAD_FOLDER'], document_filename)
                
                # 检查文件是否存在
                if os.path.exists(document_path):
                    # 提取文档文本内容
                    document_content = upload_manager.extract_text_from_document(document_path)
                    
                    # 限制文档内容长度，防止过长
                    if len(document_content) > 10000:  # 限制为10000字符
                        document_content = document_content[:10000] + "... (文档内容过长，已截断)"
                    
                    # 添加文档内容作为文本类型，同时包含原始文件名
                    original_filename = document_info.get('originalName', document_info.get('documentName', document_filename))  # 优先使用原始文件名
                    user_message_content.append({"type": "text", "text": f"文档名称: {original_filename}\n文档内容:\n{document_content}"})
                
        # 只有当有内容时才添加到对话历史
        if user_message_content:
            conversations[session_id].append({
                "role": "user",
                "content": user_message_content
            })
            
            # 如果用户已登录，立即保存用户输入到数据库（创建新的或更新现有）
            if user_id:
                print(f"保存用户输入到数据库: session_id={session_id}, user_id={user_id}, model={model_manager.current_model}")
                conversation_service.save_conversation(
                    session_id, 
                    conversations[session_id], 
                    image_filename_mapping, 
                    user_id=user_id,
                    model_name=model_manager.current_model
                )
                
                # 如果上传了文档，更新数据库中的文件记录
                if document_info:
                    try:
                        if app:
                            with app.app_context():
                                # 更新文件记录中的session_id
                                file_records = ConversationFile.query.filter_by(
                                    stored_name=document_info.get('filename'),  # 使用存储的文件名
                                    session_id=None,
                                    user_id=user_id
                                ).all()
                                
                                for record in file_records:
                                    record.session_id = session_id
                                
                                db.session.commit()
                                print(f"已更新 {len(file_records)} 个文件记录的会话ID为 {session_id}")
                    except Exception as e:
                        print(f"更新文件记录的会话ID失败: {str(e)}")
                        try:
                            db.session.rollback()
                        except:
                            pass
                
                print(f"用户输入已保存: session_id={session_id}")
        # 如果用户输入为空但对话历史也为空，则返回错误
        elif not conversations[session_id]:
            def generate():
                yield f"data: {json.dumps({'error': '请输入消息内容'})}\n\n"
                yield "data: [DONE]\n\n"
            return Response(generate(), mimetype='text/event-stream')

        client = model_manager.get_client(model_manager.current_model)
        model_config = app.config['MODEL_CONFIGS'].get(model_manager.current_model, 
                                                       app.config['MODEL_CONFIGS']["deepseek-chat"])

        def generate():
            full_response = []
            import time
            last_sent_time = time.time()

            try:
                # 准备API消息格式 - 根据模型类型转换格式
                messages_for_api = conversations[session_id].copy()
                
                # 根据对话内容判断是否需要特殊提示词
                system_prompt_content = _get_appropriate_system_prompt(messages_for_api, document_info)
                
                # 在消息列表开头添加系统提示词
                system_prompt = {
                    "role": "system", 
                    "content": system_prompt_content
                }
                messages_for_api.insert(0, system_prompt)

                # DeepSeek API需要简单的role-content格式，而不是复杂的多模态格式
                if model_manager.current_model == "deepseek-chat":
                    messages_for_api = convert_to_deepseek_format(messages_for_api)
                elif model_manager.current_model == "claude-3-5-sonnet":
                    messages_for_api = convert_to_claude_format(messages_for_api)
                elif model_manager.current_model == "mimo-v2-flash":
                    messages_for_api = convert_to_mimo_format(messages_for_api)

                # 确保消息格式正确并且不为空
                if not isinstance(messages_for_api, list) or len(messages_for_api) == 0:
                    yield f"data: {json.dumps({'error': '没有有效的对话内容'})}\n\n"
                    yield "data: [DONE]\n\n"
                    return

                # 打印调试信息
                print(f"发送给模型的完整上下文消息: {json.dumps(messages_for_api, indent=2, ensure_ascii=False)}")

                # 记录请求前的时间，用于估算token使用
                start_time = time.time()
                
                # 使用API调用时的实际模型名称
                api_model_name = model_manager.get_api_model_name(model_manager.current_model)
                print(f"使用API模型名称: {api_model_name} (配置模型: {model_manager.current_model})")
                
                stream = client.chat.completions.create(
                    model=api_model_name,
                    messages=messages_for_api,
                    stream=True,
                    temperature=0.7,
                    max_tokens=2048
                )

                for chunk in stream:
                    if chunk.choices and chunk.choices[0].delta and chunk.choices[0].delta.content is not None:
                        content = chunk.choices[0].delta.content
                        full_response.append(content)
                        yield f"data: {json.dumps({'content': content})}\n\n"

                        # 发送心跳保持连接
                        current_time = time.time()
                        if current_time - last_sent_time > 5:
                            yield ": heartbeat\n\n"
                            last_sent_time = current_time

                # 保存助手回复到对话历史
                if full_response:
                    assistant_message = {
                        "role": "assistant",
                        "content": [{"type": "text", "text": "".join(full_response)}]
                    }
                    conversations[session_id].append(assistant_message)
                
                # 无论API调用是否成功，都尝试保存对话记录（如果用户已登录且有对话内容）
                if user_id and conversations[session_id]:  # 确保用户已登录且有对话内容
                    print(f"保存对话到数据库: session_id={session_id}, user_id={user_id}, model={model_manager.current_model}")
                    conversation_service.save_conversation(
                        session_id, 
                        conversations[session_id], 
                        image_filename_mapping, 
                        user_id=user_id,
                        model_name=model_manager.current_model
                    )
                    print(f"对话已保存: session_id={session_id}")

            except Exception as e:
                error_msg = f"请求失败: {str(e)}"
                if "rate limit" in str(e).lower():
                    error_msg = "API请求过于频繁，请稍后再试"
                elif "invalid api key" in str(e).lower():
                    error_msg = "API密钥无效，请检查配置"
                elif "quota" in str(e).lower():
                    error_msg = "API额度已用完，请检查账户"
                yield f"data: {json.dumps({'error': error_msg})}\n\n"
                print(f"API请求错误: {str(e)}")
            finally:
                # 记录token使用情况
                if user_id:  # 只有在用户登录的情况下才记录
                    try:
                        # 估算token数量 - 这里使用更准确的估算方法
                        # 使用字符数估算token数，通常1个token约等于4个字符
                        prompt_text = ' '.join([str(msg) for msg in messages_for_api if isinstance(msg, dict) and 'content' in msg])
                        completion_text = ''.join(full_response)
                        
                        # 使用更准确的估算方法，不同模型的token计算方式可能不同
                        estimated_prompt_tokens = max(1, len(prompt_text.encode('utf-8')) // 4)
                        estimated_completion_tokens = max(1, len(completion_text.encode('utf-8')) // 4)
                        
                        # 在应用程序上下文中记录token使用
                        with app.app_context():
                            TokenService.record_token_usage(
                                user_id=user_id,
                                session_id=session_id,
                                model_name=model_manager.current_model,
                                prompt_tokens=estimated_prompt_tokens,
                                completion_tokens=estimated_completion_tokens
                            )
                    except Exception as token_error:
                        print(f"记录token使用失败: {str(token_error)}")
                
                yield "data: [DONE]\n\n"

        return Response(generate(), mimetype='text/event-stream')

    def convert_to_deepseek_format(messages):
        """将消息格式转换为DeepSeek API格式 - 简单的role-content格式"""
        deepseek_messages = []
        for msg in messages:
            # 提取所有文本内容并合并
            text_contents = []
            for content in msg.get('content', []):
                if content.get('type') == 'text':
                    text_contents.append(content['text'])

            if text_contents:
                # 将所有文本内容合并为一个字符串
                combined_text = ' '.join(text_contents)
                deepseek_messages.append({
                    "role": msg["role"],
                    "content": combined_text
                })

        return deepseek_messages

    def convert_to_claude_format(messages):
        """将消息格式转换为Claude API格式"""
        claude_messages = []
        for msg in messages:
            if msg['role'] == 'user':
                content_list = []
                for content in msg['content']:
                    if content['type'] == 'text':
                        content_list.append({"type": "text", "text": content['text']})
                    elif content['type'] == 'image_url':
                        content_list.append({
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": "image/jpeg",
                                "data": content['image_url']['url'].split(',')[1]
                            }
                        })
                claude_messages.append({"role": "user", "content": content_list})
            elif msg['role'] == 'assistant':
                claude_messages.append(msg)
        return claude_messages

    def convert_to_mimo_format(messages):
        """将消息格式转换为Mimo API格式"""
        mimo_messages = []
        for msg in messages:
            if msg['role'] in ['user', 'assistant']:
                # 提取所有文本内容
                text_contents = []
                for content in msg['content']:
                    if content['type'] == 'text':
                        text_contents.append(content['text'])
                
                if text_contents:
                    # 合并所有文本内容
                    combined_text = ' '.join(text_contents).strip()
                    if combined_text:
                        mimo_messages.append({
                            "role": "user" if msg['role'] == 'user' else "assistant",
                            "content": combined_text
                        })
        return mimo_messages

    @routes.route('/history', methods=['GET'])
    def get_history():
        """获取所有历史对话列表"""
        try:
            # 获取当前用户ID
            user_id = session.get('user_id')
            if user_id:
                # 如果用户已登录，只获取该用户的历史记录
                history = conversation_service.get_all_conversations(user_id=user_id)
            else:
                # 如果未登录，获取所有历史记录（可能为空）
                history = conversation_service.get_all_conversations()
            return jsonify(history)
        except Exception as e:
            import traceback
            traceback.print_exc()
            return jsonify({"error": str(e)}), 500

    @routes.route('/history/<session_id>', methods=['GET'])
    def get_single_history(session_id):
        """获取单个历史对话详情"""
        try:
            history = conversation_service.load_conversation(session_id)
            if history:
                for msg in history['messages']:
                    if msg['role'] == 'user':
                        for content in msg['content']:
                            if content['type'] == 'image_url':
                                actual_filename = image_filename_mapping.get(session_id)
                                if actual_filename:
                                    content['image_url']['url'] = url_for('routes.uploaded_file', filename=actual_filename)
                return jsonify(history)
            return jsonify({"error": "未找到对话记录"}), 404
        except Exception as e:
            import traceback
            traceback.print_exc()
            return jsonify({"error": str(e)}), 500

    @routes.route('/history/<session_id>', methods=['DELETE'])
    def delete_history(session_id):
        """删除历史对话记录"""
        try:
            # 检查用户权限 - 确保只有对话的创建者才能删除
            user_id = session.get('user_id')
            if not user_id:
                return jsonify({"success": False, "error": "请先登录"}), 401
            
            # 从数据库检查对话是否属于当前用户
            from models.conversation_model import Conversation
            conv_record = Conversation.query.filter_by(session_id=session_id).first()
            
            if not conv_record:
                # 如果数据库中没有记录，检查文件中是否有用户ID
                try:
                    history_data = conversation_service.load_conversation(session_id)
                    if history_data and history_data.get('user_id') != user_id:
                        return jsonify({"success": False, "error": "无权限删除此对话"}), 403
                except:
                    pass
            elif conv_record.user_id != user_id:
                # 如果数据库中有记录但用户ID不匹配，则拒绝删除
                return jsonify({"success": False, "error": "无权限删除此对话"}), 403
            
            from app import conversations
            conversation_service.delete_conversation(session_id, app.config['UPLOAD_FOLDER'], image_filename_mapping)
            if session_id in conversations:
                del conversations[session_id]
            if session_id in image_filename_mapping:
                del image_filename_mapping[session_id]

            return jsonify({"success": True})

        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500

    @routes.route('/token-usage/summary', methods=['GET'])
    def get_token_usage_summary():
        """获取当前用户的token使用汇总"""
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({"error": "未登录"}), 401
        
        try:
            from models.user_model import User
            user = User.query.get(user_id)
            if not user or user.role != 'admin':
                # 普通用户只能查看自己的token使用情况
                summary = TokenService.get_user_token_summary(user_id)
                if summary:
                    return jsonify(summary)
                else:
                    return jsonify({
                        'user_id': user_id,
                        'total_tokens': 0,
                        'updated_at': None
                    })
            else:
                # 管理员可以查看所有用户的token使用情况
                # 这里可以扩展为获取所有用户的汇总信息
                summary = TokenService.get_user_token_summary(user_id)
                if summary:
                    return jsonify(summary)
                else:
                    return jsonify({
                        'user_id': user_id,
                        'total_tokens': 0,
                        'updated_at': None
                    })
        except Exception as e:
            return jsonify({"error": str(e)}), 500

    @routes.route('/token-usage/session/<session_id>', methods=['GET'])
    def get_token_usage_by_session(session_id):
        """获取指定会话的token使用情况"""
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({"error": "未登录"}), 401
        
        try:
            from models.user_model import User
            user = User.query.get(user_id)
            
            if not user or user.role != 'admin':
                # 普通用户只能查看自己拥有的会话的token使用情况
                from models.conversation_model import Conversation
                conv_record = Conversation.query.filter_by(session_id=session_id, user_id=user_id).first()
                if not conv_record:
                    return jsonify({"error": "无权限访问此会话"}), 403
            # 管理员可以访问任何会话的token使用情况
            
            token_usages = TokenService.get_token_usage_by_session(session_id)
            return jsonify(token_usages)
        except Exception as e:
            return jsonify({"error": str(e)}), 500

    @routes.route('/token-usage/user', methods=['GET'])
    def get_token_usage_by_user():
        """获取当前用户的token使用情况"""
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({"error": "未登录"}), 401
        
        try:
            from models.user_model import User
            user = User.query.get(user_id)
            
            # 检查用户权限
            target_user_id = user_id
            if user and user.role == 'admin':
                # 管理员可以查看所有用户的token使用情况，这里简化为查看自己的
                # 可以扩展为查看所有用户或特定用户的token使用情况
                pass
            
            from datetime import datetime, timedelta
            import pytz
            
            # 获取查询参数
            start_date_str = request.args.get('start_date')
            end_date_str = request.args.get('end_date')
            
            start_date = None
            end_date = None
            
            if start_date_str:
                start_date = datetime.fromisoformat(start_date_str.replace('Z', '+00:00'))
            if end_date_str:
                end_date = datetime.fromisoformat(end_date_str.replace('Z', '+00:00'))
            
            token_usages = TokenService.get_token_usage_by_user(target_user_id, start_date, end_date)
            return jsonify(token_usages)
        except Exception as e:
            return jsonify({"error": str(e)}), 500

    @routes.route('/admin/token-usage', methods=['GET'])
    def get_admin_token_usage():
        """管理员专用：获取所有用户的token使用情况汇总"""
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({"error": "未登录"}), 401
        
        try:
            from models.user_model import User
            user = User.query.get(user_id)
            
            if not user or user.role != 'admin':
                return jsonify({"error": "无权限访问"}), 403
            
            # 获取所有用户的token使用汇总
            from sqlalchemy import func
            from models.conversation_model import UserTokenSummary
            
            # 获取总token使用量
            total_tokens = db.session.query(func.sum(UserTokenSummary.total_tokens)).scalar() or 0
            
            # 获取活跃用户数
            active_users = db.session.query(UserTokenSummary).count()
            
            # 获取最近的token使用记录
            recent_usage = TokenService.get_token_usage_by_user(user_id)
            
            return jsonify({
                'total_tokens': total_tokens,
                'active_users': active_users,
                'recent_usage': recent_usage
            })
        except Exception as e:
            return jsonify({"error": str(e)}), 500

    @routes.route('/')
    def index():
        return render_template('index.html')
        
    def _get_appropriate_system_prompt(messages, document_info=None):
        """根据对话内容和文档信息选择合适的系统提示词"""
        try:
            # 导入提示词管理器
            from config.prompt_templates import prompt_manager
            
            # 检查是否是教案生成场景
            if document_info and _is_curriculum_scenario(messages, document_info):
                # 获取文档内容
                document_filename = document_info.get('filename')
                document_content = ""
                if document_filename:
                    document_path = os.path.join(app.config['UPLOAD_FOLDER'], document_filename)
                    if os.path.exists(document_path):
                        document_content = upload_manager.extract_text_from_document(document_path)
                
                # 获取用户最新输入作为补充要求
                user_instruction = ""
                if messages and len(messages) > 0:
                    last_user_message = None
                    for msg in reversed(messages):
                        if msg.get('role') == 'user':
                            for content in msg.get('content', []):
                                if content.get('type') == 'text':
                                    user_instruction = content.get('text', '')
                                    break
                            break
                
                # 返回教案生成专用提示词
                return prompt_manager.get_curriculum_prompt(
                    document_text=document_content,
                    user_instruction=user_instruction
                )
            
            # 默认使用通用助手提示词
            return prompt_manager.get_general_assistant_prompt()
            
        except Exception as e:
            print(f"获取系统提示词时出错: {str(e)}")
            # 出错时返回默认提示词
            return "你是一个专业的AI助手，请用中文回答问题。请提供准确、有用和详细的回答，帮助用户解决问题。"
    
    def _is_curriculum_scenario(messages, document_info):
        """判断是否为教案生成场景"""
        # 检查文档类型
        doc_types = ['doc', 'docx', 'pdf', 'txt']
        file_ext = document_info.get('filename', '').split('.')[-1].lower() if document_info.get('filename') else ''
        
        if file_ext not in doc_types:
            return False
        
        # 检查用户输入中是否包含教案相关关键词
        curriculum_keywords = ['教案', '教学设计', '课程设计', '教学计划', 'lesson plan', 'teaching plan']
        
        # 检查最近的用户消息
        if messages:
            for msg in reversed(messages):
                if msg.get('role') == 'user':
                    for content in msg.get('content', []):
                        if content.get('type') == 'text':
                            text = content.get('text', '').lower()
                            if any(keyword in text for keyword in curriculum_keywords):
                                return True
        
        # 检查文档内容（简单检查）
        document_filename = document_info.get('filename')
        if document_filename:
            document_path = os.path.join(app.config['UPLOAD_FOLDER'], document_filename)
            if os.path.exists(document_path):
                try:
                    # 简单读取文档开头内容进行关键词检查
                    with open(document_path, 'r', encoding='utf-8') as f:
                        content = f.read(1000).lower()  # 读取前1000个字符
                        if any(keyword in content for keyword in ['教学', '课程', '教案', 'lesson', 'teaching']):
                            return True
                except:
                    pass
        
        return False
        
    return routes