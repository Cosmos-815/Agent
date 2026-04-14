from datetime import datetime
from config.db_config import db
from models.conversation_model import TokenUsage, UserTokenSummary


class TokenService:
    @staticmethod
    def record_token_usage(user_id, session_id, model_name, prompt_tokens=0, completion_tokens=0):
        """记录token使用情况"""
        try:
            # 创建新的token使用记录
            token_usage = TokenUsage(
                user_id=user_id,
                session_id=session_id,
                model_name=model_name,
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens
            )
            
            db.session.add(token_usage)
            
            # 更新用户token汇总
            user_summary = UserTokenSummary.query.filter_by(user_id=user_id).first()
            if user_summary:
                user_summary.total_tokens += token_usage.total_tokens
                user_summary.updated_at = datetime.utcnow()
            else:
                user_summary = UserTokenSummary(
                    user_id=user_id,
                    total_tokens=token_usage.total_tokens
                )
                db.session.add(user_summary)
            
            db.session.commit()
            return True
        except Exception as e:
            print(f"记录token使用失败: {str(e)}")
            db.session.rollback()
            return False

    @staticmethod
    def get_user_token_summary(user_id):
        """获取用户的token汇总"""
        try:
            summary = UserTokenSummary.query.filter_by(user_id=user_id).first()
            if summary:
                return {
                    'user_id': summary.user_id,
                    'total_tokens': summary.total_tokens,
                    'updated_at': summary.updated_at.isoformat() if summary.updated_at else None
                }
            return {
                'user_id': user_id,
                'total_tokens': 0,
                'updated_at': None
            }
        except Exception as e:
            print(f"获取用户token汇总失败: {str(e)}")
            return {
                'user_id': user_id,
                'total_tokens': 0,
                'updated_at': None
            }

    @staticmethod
    def get_token_usage_by_session(session_id):
        """获取指定会话的token使用情况"""
        try:
            token_usages = TokenUsage.query.filter_by(session_id=session_id).all()
            return [token_usage.to_dict() for token_usage in token_usages]
        except Exception as e:
            print(f"获取会话token使用情况失败: {str(e)}")
            return []

    @staticmethod
    def get_token_usage_by_user(user_id, start_date=None, end_date=None):
        """获取用户在指定时间范围内的token使用情况"""
        try:
            query = TokenUsage.query.filter_by(user_id=user_id)
            
            if start_date:
                query = query.filter(TokenUsage.created_at >= start_date)
            if end_date:
                query = query.filter(TokenUsage.created_at <= end_date)
                
            token_usages = query.order_by(TokenUsage.created_at.desc()).all()
            return [token_usage.to_dict() for token_usage in token_usages]
        except Exception as e:
            print(f"获取用户token使用情况失败: {str(e)}")
            return []
            
    @staticmethod
    def get_daily_token_usage_by_user(user_id, start_date=None, end_date=None):
        """获取用户每日token使用情况"""
        try:
            from sqlalchemy import func
            query = db.session.query(
                func.date(TokenUsage.created_at).label('date'),
                func.sum(TokenUsage.prompt_tokens).label('total_prompt_tokens'),
                func.sum(TokenUsage.completion_tokens).label('total_completion_tokens'),
                func.sum(TokenUsage.total_tokens).label('total_tokens')
            ).filter(TokenUsage.user_id == user_id)
            
            if start_date:
                query = query.filter(TokenUsage.created_at >= start_date)
            if end_date:
                query = query.filter(TokenUsage.created_at <= end_date)
                
            results = query.group_by(func.date(TokenUsage.created_at)).order_by(func.date(TokenUsage.created_at)).all()
            
            daily_stats = []
            for result in results:
                daily_stats.append({
                    'date': result.date.isoformat() if result.date else None,
                    'prompt_tokens': result.total_prompt_tokens or 0,
                    'completion_tokens': result.total_completion_tokens or 0,
                    'total_tokens': result.total_tokens or 0
                })
                
            return daily_stats
        except Exception as e:
            print(f"获取用户每日token使用情况失败: {str(e)}")
            return []