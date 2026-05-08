"""
错误处理模块 - 定义错误码、错误类和日志记录
"""
import logging
import traceback
from functools import wraps
from flask import jsonify
from datetime import datetime

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger('paper-cutting')


# 错误码定义
class ErrorCode:
    # 通用错误 1xxx
    SUCCESS = 0
    UNKNOWN_ERROR = 1000
    INVALID_PARAMS = 1001
    DATABASE_ERROR = 1002
    
    # 认证错误 2xxx
    UNAUTHORIZED = 2001
    INVALID_CREDENTIALS = 2002
    USER_NOT_FOUND = 2003
    USER_ALREADY_EXISTS = 2004
    
    # 订单错误 3xxx
    ORDER_NOT_FOUND = 3001
    ORDER_INVALID_STATUS = 3002
    ORDER_ALREADY_PLANNED = 3003
    
    # 计划错误 4xxx
    PLAN_NOT_FOUND = 4001
    PLAN_NO_ORDERS = 4002
    PLAN_GENERATION_FAILED = 4003
    NO_ACTIVE_MACHINES = 4004
    
    # 排刀方案错误 5xxx
    SCHEME_NOT_FOUND = 5001
    SCHEME_GENERATION_FAILED = 5002
    SCHEME_INVALID_WIDTH = 5003


# 错误消息映射
ERROR_MESSAGES = {
    ErrorCode.SUCCESS: '操作成功',
    ErrorCode.UNKNOWN_ERROR: '未知错误',
    ErrorCode.INVALID_PARAMS: '参数无效',
    ErrorCode.DATABASE_ERROR: '数据库错误',
    
    ErrorCode.UNAUTHORIZED: '未授权，请先登录',
    ErrorCode.INVALID_CREDENTIALS: '用户名或密码错误',
    ErrorCode.USER_NOT_FOUND: '用户不存在',
    ErrorCode.USER_ALREADY_EXISTS: '用户名已存在',
    
    ErrorCode.ORDER_NOT_FOUND: '订单不存在',
    ErrorCode.ORDER_INVALID_STATUS: '订单状态无效',
    ErrorCode.ORDER_ALREADY_PLANNED: '订单已被排产',
    
    ErrorCode.PLAN_NOT_FOUND: '排产计划不存在',
    ErrorCode.PLAN_NO_ORDERS: '计划中没有关联订单',
    ErrorCode.PLAN_GENERATION_FAILED: '排产计划生成失败',
    ErrorCode.NO_ACTIVE_MACHINES: '没有可用的纸机',
    
    ErrorCode.SCHEME_NOT_FOUND: '排刀方案不存在',
    ErrorCode.SCHEME_GENERATION_FAILED: '排刀方案生成失败',
    ErrorCode.SCHEME_INVALID_WIDTH: '母卷宽度无效',
}


class APIError(Exception):
    """API 错误基类"""
    def __init__(self, code: int, message: str = None, details: dict = None):
        self.code = code
        self.message = message or ERROR_MESSAGES.get(code, '未知错误')
        self.details = details or {}
        super().__init__(self.message)
    
    def to_dict(self):
        return {
            'error': True,
            'code': self.code,
            'message': self.message,
            'details': self.details,
            'timestamp': datetime.utcnow().isoformat()
        }


def api_response(data=None, message='操作成功', code=ErrorCode.SUCCESS):
    """统一的成功响应格式"""
    return jsonify({
        'error': False,
        'code': code,
        'message': message,
        'data': data,
        'timestamp': datetime.utcnow().isoformat()
    })


def error_response(code: int, message: str = None, details: dict = None, http_status: int = 400):
    """统一的错误响应格式"""
    return jsonify({
        'error': True,
        'code': code,
        'message': message or ERROR_MESSAGES.get(code, '未知错误'),
        'details': details or {},
        'timestamp': datetime.utcnow().isoformat()
    }), http_status


def handle_exceptions(f):
    """异常处理装饰器"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            return f(*args, **kwargs)
        except APIError as e:
            logger.warning(f'API Error: {e.code} - {e.message}', extra={'details': e.details})
            return jsonify(e.to_dict()), 400
        except Exception as e:
            error_id = datetime.utcnow().strftime('%Y%m%d%H%M%S%f')
            logger.error(f'Unexpected Error [{error_id}]: {str(e)}\n{traceback.format_exc()}')
            return error_response(
                ErrorCode.UNKNOWN_ERROR,
                f'服务器内部错误，错误ID: {error_id}',
                http_status=500
            )
    return decorated_function


def log_request(action: str, details: dict = None):
    """记录请求日志"""
    logger.info(f'Action: {action}', extra={'details': details or {}})


def log_error(action: str, error: Exception, details: dict = None):
    """记录错误日志"""
    logger.error(f'Error in {action}: {str(error)}', extra={
        'details': details or {},
        'traceback': traceback.format_exc()
    })
