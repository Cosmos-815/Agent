from datetime import datetime
from config.db_config import db


class Conversation(db.Model):
    __tablename__ = 'conversations'

    session_id = db.Column(db.CHAR(36), nullable=False, primary_key=True, comment='UUID')  # UUID
    user_id = db.Column(db.BigInteger, nullable=False)
    title = db.Column(db.String(255))
    model_name = db.Column(db.String(50), nullable=False)
    history_path = db.Column(db.String(255), nullable=False)
    has_files = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 外键约束和索引定义
    __table_args__ = (
        db.Index('user_id_idx', 'user_id'),
        db.ForeignKeyConstraint(['user_id'], ['users.user_id'], name='fk_conversations_user_id', ondelete='CASCADE')
    )

    def to_dict(self):
        """转换为字典格式"""
        return {
            'session_id': self.session_id,
            'user_id': self.user_id,
            'title': self.title,
            'model_name': self.model_name,
            'history_path': self.history_path,
            'has_files': self.has_files,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }


class ConversationFile(db.Model):
    __tablename__ = 'conversation_files'

    file_id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    session_id = db.Column(db.CHAR(36), nullable=False)
    user_id = db.Column(db.BigInteger, nullable=False)
    file_type = db.Enum('upload', 'image', 'model_output', name='file_type_enum')
    original_name = db.Column(db.String(255))
    stored_name = db.Column(db.String(255), nullable=False)
    file_path = db.Column(db.String(255), nullable=False)
    mime_type = db.Column(db.String(100))
    file_size = db.Column(db.BigInteger)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # 外键约束和索引定义
    __table_args__ = (
        db.UniqueConstraint('session_id', 'stored_name', name='idx_file_unique'),
        db.Index('fk_conversation_files_user_id', 'user_id'),
        db.ForeignKeyConstraint(['session_id'], ['conversations.session_id'], name='fk_conversation_files_session_id', ondelete='CASCADE'),
        db.ForeignKeyConstraint(['user_id'], ['users.user_id'], name='fk_conversation_files_user_id', ondelete='CASCADE')
    )

    def to_dict(self):
        """转换为字典格式"""
        return {
            'file_id': self.file_id,
            'session_id': self.session_id,
            'user_id': self.user_id,
            'file_type': self.file_type,
            'original_name': self.original_name,
            'stored_name': self.stored_name,
            'file_path': self.file_path,
            'mime_type': self.mime_type,
            'file_size': self.file_size,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class TokenUsage(db.Model):
    __tablename__ = 'token_usage'

    token_id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    user_id = db.Column(db.BigInteger, nullable=False)
    session_id = db.Column(db.CHAR(36))
    model_name = db.Column(db.String(50), nullable=False)
    prompt_tokens = db.Column(db.Integer, default=0)
    completion_tokens = db.Column(db.Integer, default=0)
    # total_tokens是生成列，这里我们仅定义，实际计算在应用层
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # 外键约束和索引定义
    __table_args__ = (
        db.Index('idx_token_user', 'user_id'),
        db.Index('idx_token_model', 'model_name'),
        db.Index('session_id_idx', 'session_id'),
        db.Index('idx_token_usage_session', 'session_id'),
        db.Index('idx_token_usage_created', 'created_at'),
        db.ForeignKeyConstraint(['session_id'], ['conversations.session_id'], name='fk_token_usage_session_id', ondelete='CASCADE'),
        db.ForeignKeyConstraint(['user_id'], ['users.user_id'], name='fk_token_usage_user_id', ondelete='CASCADE')
    )
    
    @property
    def total_tokens(self):
        """计算总token数"""
        return self.prompt_tokens + self.completion_tokens

    def to_dict(self):
        """转换为字典格式"""
        return {
            'token_id': self.token_id,
            'user_id': self.user_id,
            'session_id': self.session_id,
            'model_name': self.model_name,
            'prompt_tokens': self.prompt_tokens,
            'completion_tokens': self.completion_tokens,
            'total_tokens': self.total_tokens,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class UserTokenSummary(db.Model):
    __tablename__ = 'user_token_summary'

    user_id = db.Column(db.BigInteger, primary_key=True)
    total_tokens = db.Column(db.BigInteger, default=0)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 外键约束定义
    __table_args__ = (
        db.ForeignKeyConstraint(['user_id'], ['users.user_id'], name='user_token_summary_ibfk_1', ondelete='CASCADE'),
    )

    def to_dict(self):
        """转换为字典格式"""
        return {
            'user_id': self.user_id,
            'total_tokens': self.total_tokens,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }