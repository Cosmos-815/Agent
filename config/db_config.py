import os
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

# 创建数据库实例
db = SQLAlchemy()
migrate = Migrate()

def init_db(app):
    """初始化数据库配置"""
    # 从环境变量获取数据库配置，如果没有则使用默认配置
    database_url = os.environ.get('DATABASE_URL') or 'mysql+pymysql://root:123456@localhost/assistant'
    app.config['SQLALCHEMY_DATABASE_URI'] = database_url
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
        'pool_pre_ping': True,
        'pool_recycle': 300,
    }
    
    db.init_app(app)
    migrate.init_app(app, db)