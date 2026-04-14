from models.user_model import User
from config.db_config import db
from datetime import datetime
import re


class AuthService:
    @staticmethod
    def validate_email(email):
        """验证邮箱格式"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None

    @staticmethod
    def validate_phone(phone):
        """验证手机号格式（中国手机号）"""
        pattern = r'^1[3-9]\d{9}$'
        return re.match(pattern, phone) is not None

    @staticmethod
    def validate_password(password):
        """验证密码强度"""
        # 密码至少8位，包含字母和数字
        if len(password) < 8:
            return False, "密码长度至少8位"
        
        has_letter = any(c.isalpha() for c in password)
        has_digit = any(c.isdigit() for c in password)
        
        if not (has_letter and has_digit):
            return False, "密码必须包含字母和数字"
        
        return True, "密码强度符合要求"

    def register_user(self, username, email, phone, password, role='user'):
        """注册新用户"""
        # 验证输入
        if not username or len(username) < 3 or len(username) > 20:
            return False, "用户名长度应在3-20个字符之间", None

        if email and email.strip():
            if not self.validate_email(email):
                return False, "邮箱格式不正确", None
            # 检查邮箱是否已存在
            existing_email_user = User.query.filter_by(email=email).first()
            if existing_email_user:
                return False, "邮箱已被注册", None

        if phone and phone.strip():
            if not self.validate_phone(phone):
                return False, "手机号格式不正确", None
            # 检查手机号是否已存在
            existing_phone_user = User.query.filter_by(phone=phone).first()
            if existing_phone_user:
                return False, "手机号已被注册", None

        # 验证密码强度
        is_valid, msg = self.validate_password(password)
        if not is_valid:
            return False, msg, None

        # 检查用户名是否已存在
        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            return False, "用户名已存在", None
        
        # 验证角色是否有效
        if role not in ['user', 'admin']:
            role = 'user'  # 默认为普通用户

        # 创建新用户
        user = User(
            username=username,
            email=email if email and email.strip() else None,
            phone=phone if phone and phone.strip() else None,
            role=role
        )
        user.set_password(password)

        try:
            db.session.add(user)
            db.session.commit()
            return True, "注册成功", user
        except Exception as e:
            db.session.rollback()
            return False, f"注册失败: {str(e)}", None

    def login_user(self, identifier, password):
        """用户登录 - identifier可以是用户名、邮箱或手机号"""
        # 根据输入格式判断是用户名、邮箱还是手机号
        user = None
        
        # 首先尝试通过用户名查找
        user = User.query.filter_by(username=identifier).first()
        
        if not user:
            # 如果不是用户名，尝试通过邮箱查找
            if self.validate_email(identifier):
                user = User.query.filter_by(email=identifier).first()
        
        if not user:
            # 如果不是邮箱，尝试通过手机号查找
            if self.validate_phone(identifier):
                user = User.query.filter_by(phone=identifier).first()
        
        if not user:
            return False, "用户不存在", None
        
        if user.status == 0:
            return False, "账户已被禁用", None
        
        if not user.check_password(password):
            return False, "密码错误", None
        
        # 更新最后登录时间
        user.last_login_at = datetime.utcnow()
        try:
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            # 即使更新登录时间失败，也不影响登录
            pass
        
        return True, "登录成功", user

    def get_user_by_id(self, user_id):
        """根据ID获取用户"""
        return User.query.get(user_id)