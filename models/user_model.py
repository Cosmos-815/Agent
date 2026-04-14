from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from config.db_config import db


class User(db.Model):
    __tablename__ = 'users'

    user_id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    
    # 账号信息
    username = db.Column(db.String(50), nullable=False, unique=True)
    email = db.Column(db.String(100), unique=True)
    phone = db.Column(db.String(20), unique=True, comment='手机号')
    password_hash = db.Column(db.String(255), nullable=False)

    # 角色与状态
    role = db.Column(db.Enum('user', 'admin'), nullable=False, default='user')
    status = db.Column(db.SmallInteger, default=1, comment='1=正常 0=禁用')  # 1=正常 0=禁用

    # 用户资料
    avatar_path = db.Column(db.String(255), comment='用户头像文件路径')

    # 时间信息
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login_at = db.Column(db.DateTime)

    # 索引
    __table_args__ = (
        db.Index('idx_users_role', 'role'),
    )

    def set_password(self, password):
        """设置密码哈希"""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """验证密码"""
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        """转换为字典格式"""
        return {
            'user_id': self.user_id,
            'username': self.username,
            'email': self.email,
            'phone': self.phone,
            'role': self.role,
            'status': self.status,
            'avatar_path': self.avatar_path,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_login_at': self.last_login_at.isoformat() if self.last_login_at else None
        }