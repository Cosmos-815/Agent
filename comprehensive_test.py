#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
AI助手项目综合测试文件
测试项目的所有核心功能模块
"""

import unittest
import sys
import os
import tempfile
import shutil
import json
from datetime import datetime
from unittest.mock import Mock, patch, MagicMock

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 模拟Flask应用和数据库配置
class MockApp:
    def __init__(self):
        self.config = {
            'UPLOAD_FOLDER': tempfile.mkdtemp(),
            'MODEL_CONFIGS': {
                'deepseek-chat': {'api_key': 'test-key'}
            }
        }
    
    def app_context(self):
        return MockAppContext()

class MockAppContext:
    def __enter__(self):
        return self
    def __exit__(self, *args):
        pass

# 模拟数据库
class MockColumn:
    def __init__(self, *args, **kwargs):
        self.args = args
        self.kwargs = kwargs

class MockDateTime:
    def __init__(self, year=None, month=None, day=None, hour=0, minute=0, second=0):
        from datetime import datetime as dt
        if year is None:
            self.dt = dt.now()
        else:
            self.dt = dt(year, month, day, hour, minute, second)
    
    def isoformat(self):
        return self.dt.isoformat()
    
    def __getattr__(self, name):
        return getattr(self.dt, name)

class MockBaseModel:
    def __init__(self, **kwargs):
        # 处理日期字段
        for key, value in kwargs.items():
            if key in ['created_at', 'updated_at', 'last_login_at'] and value is None:
                setattr(self, key, MockDateTime())
            elif isinstance(value, datetime):
                setattr(self, key, MockDateTime(value.year, value.month, value.day, 
                                              value.hour, value.minute, value.second))
            else:
                setattr(self, key, value)
    
    def to_dict(self):
        result = {}
        for key, value in self.__dict__.items():
            if hasattr(value, 'isoformat'):
                result[key] = value.isoformat() if value else None
            else:
                result[key] = value
        return result

class MockDB:
    def __init__(self):
        self.session = MockSession()
    
    def Column(self, *args, **kwargs):
        return MockColumn()
    
    def String(self, length):
        class StringType:
            def __init__(self, length):
                self.length = length
        return StringType(length)
    
    def Integer(self):
        return int
    
    def SmallInteger(self):
        return int
    
    def DateTime(self):
        return datetime
    
    def Boolean(self):
        return bool
    
    def BigInteger(self):
        return int
    
    def CHAR(self, length):
        class CharType:
            def __init__(self, length):
                self.length = length
        return CharType(length)
    
    def Enum(self, *args, **kwargs):
        class EnumType:
            def __init__(self, *args, **kwargs):
                pass
        return EnumType(*args, **kwargs)
    
    class Model(MockBaseModel):
        def __init__(self, **kwargs):
            super().__init__(**kwargs)
    
    def query(self, model):
        return MockQuery()
    
    def Index(self, *args):
        return None
    
    def ForeignKeyConstraint(self, *args, **kwargs):
        return None
    
    def UniqueConstraint(self, *args, **kwargs):
        return None
    
    def Table(self, *args, **kwargs):
        return None
    
    def MetaData(self):
        return None

class MockSession:
    def add(self, obj):
        pass
    
    def commit(self):
        pass
    
    def rollback(self):
        pass
    
    def query(self, model):
        return MockQuery()

class MockQuery:
    def filter_by(self, **kwargs):
        return self
    
    def first(self):
        return None
    
    def all(self):
        return []
    
    def filter(self, condition):
        return self
    
    def order_by(self, order):
        return self

# 替换真实的数据库配置
import config.db_config
config.db_config.db = MockDB()

from models.user_model import User
from models.conversation_model import Conversation, ConversationFile, TokenUsage, UserTokenSummary
from services.auth_service import AuthService
from services.conversation_service import ConversationHistoryManager
from services.token_service import TokenService
from utils.upload_manager import UploadManager


class TestUserModel(unittest.TestCase):
    """测试用户模型"""

    def setUp(self):
        """测试前准备"""
        self.test_user = User(
            username="testuser",
            email="test@example.com",
            phone="13800138000",
            role="user"
        )
        self.test_user.set_password("TestPassword123")

    def test_user_creation(self):
        """测试用户创建"""
        self.assertEqual(self.test_user.username, "testuser")
        self.assertEqual(self.test_user.email, "test@example.com")
        self.assertEqual(self.test_user.phone, "13800138000")
        self.assertEqual(self.test_user.role, "user")

    def test_password_hashing(self):
        """测试密码哈希"""
        self.assertTrue(self.test_user.check_password("TestPassword123"))
        self.assertFalse(self.test_user.check_password("WrongPassword"))

    def test_user_to_dict(self):
        """测试用户转字典"""
        user_dict = self.test_user.to_dict()
        self.assertIn('user_id', user_dict)
        self.assertIn('username', user_dict)
        self.assertIn('email', user_dict)
        self.assertIn('phone', user_dict)
        self.assertIn('role', user_dict)


class TestAuthService(unittest.TestCase):
    """测试认证服务"""

    def setUp(self):
        """测试前准备"""
        self.auth_service = AuthService()

    def test_email_validation(self):
        """测试邮箱验证"""
        # 有效邮箱
        self.assertTrue(self.auth_service.validate_email("test@example.com"))
        self.assertTrue(self.auth_service.validate_email("user.name@domain.co.uk"))
        
        # 无效邮箱
        self.assertFalse(self.auth_service.validate_email("invalid-email"))
        self.assertFalse(self.auth_service.validate_email("@example.com"))
        self.assertFalse(self.auth_service.validate_email("test@"))

    def test_phone_validation(self):
        """测试手机号验证"""
        # 有效手机号
        self.assertTrue(self.auth_service.validate_phone("13800138000"))
        self.assertTrue(self.auth_service.validate_phone("15912345678"))
        
        # 无效手机号
        self.assertFalse(self.auth_service.validate_phone("12345678901"))  # 不是1开头
        self.assertFalse(self.auth_service.validate_phone("1380013800"))   # 长度不够
        self.assertFalse(self.auth_service.validate_phone("abcd1234567"))  # 包含字母

    def test_password_validation(self):
        """测试密码强度验证"""
        # 有效密码
        is_valid, msg = self.auth_service.validate_password("Test123456")
        self.assertTrue(is_valid)
        self.assertEqual(msg, "密码强度符合要求")
        
        # 无效密码 - 长度不足
        is_valid, msg = self.auth_service.validate_password("Test123")
        self.assertFalse(is_valid)
        
        # 无效密码 - 缺少数字
        is_valid, msg = self.auth_service.validate_password("TestPassword")
        self.assertFalse(is_valid)
        
        # 无效密码 - 缺少字母
        is_valid, msg = self.auth_service.validate_password("123456789")
        self.assertFalse(is_valid)

    @patch('services.auth_service.User')
    @patch('services.auth_service.db')
    def test_register_user_success(self, mock_db, mock_user_class):
        """测试用户注册成功"""
        # 模拟查询结果为空
        mock_user_class.query.filter_by.return_value.first.return_value = None
        
        # 模拟用户对象
        mock_user_instance = Mock()
        mock_user_class.return_value = mock_user_instance
        
        success, message, user = self.auth_service.register_user(
            "newuser", "new@example.com", "13800138000", "Test123456"
        )
        
        self.assertTrue(success)
        self.assertEqual(message, "注册成功")
        self.assertIsNotNone(user)

    @patch('services.auth_service.User')
    def test_register_user_duplicate_username(self, mock_user_class):
        """测试重复用户名注册"""
        # 模拟查询行为：第一次查询用户名存在，后续查询邮箱和手机号不存在
        def side_effect_func(**kwargs):
            if 'username' in kwargs:
                # 用户名查询返回已存在的用户
                mock_user = Mock()
                mock_user.username = "existinguser"
                return mock_user
            else:
                # 邮箱和手机号查询返回None
                return None
        
        mock_user_class.query.filter_by.return_value.first.side_effect = lambda: side_effect_func()
        
        success, message, user = self.auth_service.register_user(
            "existinguser", "new@example.com", "13800138000", "Test123456"
        )
        
        self.assertFalse(success)
        self.assertEqual(message, "用户名已存在")
        self.assertIsNone(user)

    @patch('services.auth_service.User')
    def test_login_user_success(self, mock_user_class):
        """测试用户登录成功"""
        # 模拟用户对象
        mock_user = Mock()
        mock_user.status = 1
        mock_user.check_password.return_value = True
        mock_user_class.query.filter_by.return_value.first.return_value = mock_user
        
        # 模拟数据库提交
        with patch('services.auth_service.db') as mock_db:
            success, message, user = self.auth_service.login_user("testuser", "Test123456")
            
            self.assertTrue(success)
            self.assertEqual(message, "登录成功")
            self.assertIsNotNone(user)

    @patch('services.auth_service.User')
    def test_login_user_wrong_password(self, mock_user_class):
        """测试密码错误登录"""
        mock_user = Mock()
        mock_user.status = 1
        mock_user.check_password.return_value = False
        mock_user_class.query.filter_by.return_value.first.return_value = mock_user
        
        success, message, user = self.auth_service.login_user("testuser", "WrongPassword")
        
        self.assertFalse(success)
        self.assertEqual(message, "密码错误")
        self.assertIsNone(user)


class TestUploadManager(unittest.TestCase):
    """测试文件上传管理器"""

    def setUp(self):
        """测试前准备"""
        self.temp_dir = tempfile.mkdtemp()
        self.allowed_extensions = {'txt', 'pdf', 'docx', 'jpg', 'png'}
        self.upload_manager = UploadManager(self.temp_dir, self.allowed_extensions)

    def tearDown(self):
        """测试后清理"""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_allowed_file(self):
        """测试文件扩展名验证"""
        # 允许的文件
        self.assertTrue(self.upload_manager.allowed_file("test.txt"))
        self.assertTrue(self.upload_manager.allowed_file("document.pdf"))
        self.assertTrue(self.upload_manager.allowed_file("image.jpg"))
        
        # 不允许的文件
        self.assertFalse(self.upload_manager.allowed_file("script.exe"))
        self.assertFalse(self.upload_manager.allowed_file("malware.bat"))
        self.assertFalse(self.upload_manager.allowed_file("no_extension"))

    def test_save_uploaded_file(self):
        """测试文件保存"""
        # 创建模拟文件对象
        mock_file = Mock()
        mock_file.filename = "test.txt"
        
        file_path = self.upload_manager.save_uploaded_file(mock_file, "test.txt")
        
        # 验证文件路径
        expected_path = os.path.join(self.temp_dir, "test.txt")
        self.assertEqual(file_path, expected_path)

    def test_extract_text_from_txt(self):
        """测试TXT文件文本提取"""
        # 创建测试文件
        test_content = "这是测试文本内容\n第二行内容"
        test_file_path = os.path.join(self.temp_dir, "test.txt")
        
        with open(test_file_path, 'w', encoding='utf-8') as f:
            f.write(test_content)
        
        extracted_text = self.upload_manager.extract_text_from_txt(test_file_path)
        self.assertEqual(extracted_text, test_content)

    def test_extract_text_from_unsupported_format(self):
        """测试不支持格式的文本提取"""
        file_path = os.path.join(self.temp_dir, "test.unsupported")
        result = self.upload_manager.extract_text_from_document(file_path)
        self.assertIn("不支持的文档格式", result)


class TestConversationModels(unittest.TestCase):
    """测试对话相关模型"""

    def setUp(self):
        """测试前准备"""
        # 创建测试对话记录
        self.test_conversation = Conversation(
            session_id="test-session-id",
            user_id=1,
            title="测试对话",
            model_name="deepseek-chat",
            history_path="/path/to/history.json",
            has_files=False
        )

    def test_conversation_creation(self):
        """测试对话记录创建"""
        self.assertEqual(self.test_conversation.session_id, "test-session-id")
        self.assertEqual(self.test_conversation.user_id, 1)
        self.assertEqual(self.test_conversation.title, "测试对话")
        self.assertEqual(self.test_conversation.model_name, "deepseek-chat")

    def test_conversation_to_dict(self):
        """测试对话转字典"""
        conv_dict = self.test_conversation.to_dict()
        self.assertIn('session_id', conv_dict)
        self.assertIn('user_id', conv_dict)
        self.assertIn('title', conv_dict)
        self.assertIn('model_name', conv_dict)
        self.assertIn('created_at', conv_dict)

    def test_token_usage_properties(self):
        """测试Token使用记录属性"""
        token_usage = TokenUsage(
            user_id=1,
            session_id="test-session",
            model_name="deepseek-chat",
            prompt_tokens=100,
            completion_tokens=50
        )
        
        self.assertEqual(token_usage.total_tokens, 150)
        self.assertEqual(token_usage.prompt_tokens, 100)
        self.assertEqual(token_usage.completion_tokens, 50)

    def test_user_token_summary(self):
        """测试用户Token汇总"""
        summary = UserTokenSummary(
            user_id=1,
            total_tokens=1000
        )
        
        self.assertEqual(summary.user_id, 1)
        self.assertEqual(summary.total_tokens, 1000)


class TestConversationHistoryManager(unittest.TestCase):
    """测试对话历史管理器"""

    def setUp(self):
        """测试前准备"""
        self.temp_dir = tempfile.mkdtemp()
        mock_app = MockApp()
        self.history_manager = ConversationHistoryManager(self.temp_dir, mock_app)

    def tearDown(self):
        """测试后清理"""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_generate_conversation_title(self):
        """测试对话标题生成"""
        # 测试编程相关对话
        messages = [
            {
                "role": "user",
                "content": [{"type": "text", "text": "帮我写一个Python函数"}]
            }
        ]
        title = self.history_manager.generate_conversation_title(messages)
        self.assertIn("编程", title)

        # 测试学习相关对话
        messages = [
            {
                "role": "user",
                "content": [{"type": "text", "text": "如何学习机器学习"}]
            }
        ]
        title = self.history_manager.generate_conversation_title(messages)
        self.assertIn("学习", title)

    def test_get_preview_text(self):
        """测试预览文本生成"""
        messages = [
            {
                "role": "assistant",
                "content": [{"type": "text", "text": "这是助手的回答内容"}]
            }
        ]
        preview = self.history_manager.get_preview_text(messages)
        self.assertEqual(preview, "这是助手的回答内容")

    def test_save_and_load_conversation(self):
        """测试对话保存和加载"""
        session_id = "test-session-123"
        messages = [
            {
                "role": "user",
                "content": [{"type": "text", "text": "你好"}]
            },
            {
                "role": "assistant",
                "content": [{"type": "text", "text": "你好！有什么可以帮助你的吗？"}]
            }
        ]
        
        # 保存对话
        self.history_manager.save_conversation(session_id, messages, {}, user_id=1, title="测试对话")
        
        # 加载对话
        loaded_data = self.history_manager.load_conversation(session_id)
        
        self.assertIsNotNone(loaded_data)
        self.assertEqual(loaded_data["session_id"], session_id)
        self.assertEqual(len(loaded_data["messages"]), 2)
        self.assertEqual(loaded_data["title"], "测试对话")

    def test_has_file_in_conversation(self):
        """测试检查对话是否包含文件"""
        session_id = "test-session-with-file"
        messages_with_file = [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": "分析这张图片"},
                    {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64,test"}}
                ]
            }
        ]
        
        # 保存包含文件的对话
        self.history_manager.save_conversation(session_id, messages_with_file, {}, user_id=1)
        
        # 检查是否包含文件
        has_files = self.history_manager._has_file_in_conversation(session_id)
        self.assertTrue(has_files)


class TestTokenService(unittest.TestCase):
    """测试Token服务"""

    @patch('services.token_service.db')
    @patch('services.token_service.TokenUsage')
    @patch('services.token_service.UserTokenSummary')
    def test_record_token_usage(self, mock_summary_class, mock_token_class, mock_db):
        """测试记录token使用"""
        # 模拟现有的用户汇总记录
        mock_summary = Mock()
        mock_summary.total_tokens = 100
        mock_summary_class.query.filter_by.return_value.first.return_value = mock_summary
        
        # 模拟新的token使用记录
        mock_token_usage = Mock()
        mock_token_usage.total_tokens = 150
        mock_token_class.return_value = mock_token_usage
        
        success = TokenService.record_token_usage(
            user_id=1,
            session_id="test-session",
            model_name="deepseek-chat",
            prompt_tokens=100,
            completion_tokens=50
        )
        
        self.assertTrue(success)
        mock_db.session.add.assert_called()
        mock_db.session.commit.assert_called()

    @patch('services.token_service.UserTokenSummary')
    def test_get_user_token_summary(self, mock_summary_class):
        """测试获取用户token汇总"""
        # 模拟用户汇总记录
        mock_summary = Mock()
        mock_summary.user_id = 1
        mock_summary.total_tokens = 1000
        mock_summary.updated_at = datetime.now()
        mock_summary_class.query.filter_by.return_value.first.return_value = mock_summary
        
        summary = TokenService.get_user_token_summary(user_id=1)
        
        self.assertEqual(summary['user_id'], 1)
        self.assertEqual(summary['total_tokens'], 1000)
        self.assertIsNotNone(summary['updated_at'])

    @patch('services.token_service.TokenUsage')
    def test_get_token_usage_by_session(self, mock_token_class):
        """测试获取会话token使用情况"""
        # 模拟token使用记录
        mock_token_usage = Mock()
        mock_token_usage.to_dict.return_value = {
            'token_id': 1,
            'user_id': 1,
            'session_id': 'test-session',
            'prompt_tokens': 100,
            'completion_tokens': 50,
            'total_tokens': 150
        }
        mock_token_class.query.filter_by.return_value.all.return_value = [mock_token_usage]
        
        usage_list = TokenService.get_token_usage_by_session('test-session')
        
        self.assertEqual(len(usage_list), 1)
        self.assertEqual(usage_list[0]['total_tokens'], 150)


class TestIntegration(unittest.TestCase):
    """集成测试"""

    def setUp(self):
        """测试前准备"""
        self.temp_upload_dir = tempfile.mkdtemp()
        self.temp_history_dir = tempfile.mkdtemp()
        self.allowed_extensions = {'txt', 'pdf', 'jpg', 'png'}
        
        self.upload_manager = UploadManager(self.temp_upload_dir, self.allowed_extensions)
        mock_app = MockApp()
        self.history_manager = ConversationHistoryManager(self.temp_history_dir, mock_app)
        self.auth_service = AuthService()

    def tearDown(self):
        """测试后清理"""
        shutil.rmtree(self.temp_upload_dir, ignore_errors=True)
        shutil.rmtree(self.temp_history_dir, ignore_errors=True)

    def test_complete_conversation_flow(self):
        """测试完整的对话流程"""
        # 1. 用户注册
        with patch('services.auth_service.User') as mock_user_class, \
             patch('services.auth_service.db') as mock_db:
            
            # 模拟查询结果为空（用户名、邮箱、手机号都不存在）
            mock_user_class.query.filter_by.return_value.first.return_value = None
            mock_user_instance = Mock()
            mock_user_instance.user_id = 1
            mock_user_instance.username = "integration_test_user"
            mock_user_class.return_value = mock_user_instance
            
            success, message, user = self.auth_service.register_user(
                "integration_test_user",
                "integration@test.com",
                "13800138000",
                "Test123456"
            )
            self.assertTrue(success)
            self.assertIsNotNone(user)
        
        # 2. 上传文件
        mock_file = Mock()
        mock_file.filename = "test.txt"
        
        upload_result = self.upload_manager.save_uploaded_file(mock_file, "test.txt")
        self.assertTrue(os.path.exists(upload_result))
        
        # 3. 创建对话
        session_id = "integration-test-session"
        messages = [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": "分析这个文档"},
                    {"type": "text", "text": "文档名称: test.txt\n文档内容:\n测试文档内容"}
                ]
            }
        ]
        
        # 4. 保存对话历史
        self.history_manager.save_conversation(
            session_id, messages, {}, user_id=1, title="集成测试对话"
        )
        
        # 5. 验证对话保存成功
        loaded_conversation = self.history_manager.load_conversation(session_id)
        self.assertIsNotNone(loaded_conversation)
        self.assertEqual(loaded_conversation["title"], "集成测试对话")
        self.assertEqual(len(loaded_conversation["messages"]), 1)

    def test_token_recording_integration(self):
        """测试token记录集成"""
        with patch('services.token_service.db') as mock_db, \
             patch('services.token_service.TokenUsage') as mock_token_class, \
             patch('services.token_service.UserTokenSummary') as mock_summary_class:
            
            # 模拟数据库操作
            mock_summary = Mock()
            mock_summary.total_tokens = 0
            mock_summary_class.query.filter_by.return_value.first.return_value = None
            
            mock_token_usage = Mock()
            mock_token_usage.total_tokens = 200
            mock_token_class.return_value = mock_token_usage
            
            # 记录token使用
            success = TokenService.record_token_usage(
                user_id=1,
                session_id="integration-session",
                model_name="deepseek-chat",
                prompt_tokens=120,
                completion_tokens=80
            )
            
            self.assertTrue(success)
            mock_db.session.add.assert_called()
            mock_db.session.commit.assert_called()


def run_tests():
    """运行所有测试"""
    # 创建测试套件
    test_suite = unittest.TestSuite()
    
    # 添加所有测试类
    test_classes = [
        TestUserModel,
        TestAuthService,
        TestUploadManager,
        TestConversationModels,
        TestConversationHistoryManager,
        TestTokenService,
        TestIntegration
    ]
    
    for test_class in test_classes:
        tests = unittest.TestLoader().loadTestsFromTestCase(test_class)
        test_suite.addTests(tests)
    
    # 运行测试
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    # 输出测试结果总结
    print("\n" + "="*50)
    print("测试结果总结:")
    print(f"运行测试数: {result.testsRun}")
    print(f"失败数: {len(result.failures)}")
    print(f"错误数: {len(result.errors)}")
    print(f"成功率: {((result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun * 100):.1f}%")
    print("="*50)
    
    return result.wasSuccessful()


if __name__ == '__main__':
    print("开始运行AI助手项目综合测试...")
    success = run_tests()
    sys.exit(0 if success else 1)