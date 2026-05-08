from flask import Blueprint, jsonify, request, session
from models import db, Order, ProductionPlan, SlittingScheme, User, Machine
from functools import wraps
from algorithms import generate_production_plan, optimize_slitting_scheme
from errors import (
    ErrorCode, APIError, api_response, error_response, 
    handle_exceptions, log_request, log_error, logger
)
from datetime import datetime
import json

api_bp = Blueprint('api', __name__)

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return error_response(ErrorCode.UNAUTHORIZED, http_status=401)
        return f(*args, **kwargs)
    return decorated_function

@api_bp.route('/health', methods=['GET'])
def health_check():
    return api_response({'status': 'ok'}, '系统运行正常')

# Auth Routes
@api_bp.route('/auth/login', methods=['POST'])
@handle_exceptions
def login():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    log_request('login', {'username': username})
    
    if not username or not password:
        return error_response(ErrorCode.INVALID_PARAMS, '用户名和密码不能为空')
    
    user = User.query.filter_by(username=username).first()
    
    if user and user.check_password(password):
        session['user_id'] = user.id
        session['username'] = user.username
        logger.info(f'User {username} logged in successfully')
        return api_response(user.to_dict(), '登录成功')
    else:
        logger.warning(f'Failed login attempt for user: {username}')
        return error_response(ErrorCode.INVALID_CREDENTIALS, http_status=401)

@api_bp.route('/auth/logout', methods=['POST'])
@handle_exceptions
def logout():
    username = session.get('username', 'unknown')
    session.clear()
    logger.info(f'User {username} logged out')
    return api_response(None, '退出成功')

@api_bp.route('/auth/me', methods=['GET'])
@handle_exceptions
def get_current_user():
    if 'user_id' not in session:
        return error_response(ErrorCode.UNAUTHORIZED, http_status=401)
    
    user = User.query.get(session['user_id'])
    if user:
        return api_response(user.to_dict())
    return error_response(ErrorCode.USER_NOT_FOUND, http_status=404)

@api_bp.route('/auth/register', methods=['POST'])
@handle_exceptions
def register():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    log_request('register', {'username': username})
    
    if not username or not password:
        return error_response(ErrorCode.INVALID_PARAMS, '用户名和密码不能为空')
    
    if User.query.filter_by(username=username).first():
        return error_response(ErrorCode.USER_ALREADY_EXISTS)
    
    new_user = User(username=username)
    new_user.set_password(password)
    db.session.add(new_user)
    db.session.commit()
    
    logger.info(f'New user registered: {username}')
    return api_response(new_user.to_dict(), '注册成功'), 201

# Order Routes
@api_bp.route('/orders', methods=['GET'])
@login_required
@handle_exceptions
def get_orders():
    log_request('get_orders')
    orders = Order.query.all()
    return api_response([order.to_dict() for order in orders])

@api_bp.route('/orders', methods=['POST'])
@login_required
@handle_exceptions
def create_order():
    data = request.json
    log_request('create_order', data)
    
    # 参数验证
    required_fields = ['customer_name', 'product_type', 'quantity']
    for field in required_fields:
        if not data.get(field):
            return error_response(ErrorCode.INVALID_PARAMS, f'缺少必填字段: {field}')
    
    new_order = Order(
        customer_name=data.get('customer_name'),
        product_type=data.get('product_type'),
        quantity=data.get('quantity'),
        width=data.get('width', 0),
        length=data.get('length'),
        quantity_per_roll=data.get('quantity_per_roll', 1)
    )
    db.session.add(new_order)
    db.session.commit()
    
    logger.info(f'Order created: {new_order.id}')
    return api_response(new_order.to_dict(), '订单创建成功'), 201

@api_bp.route('/orders/<int:order_id>', methods=['PUT'])
@login_required
@handle_exceptions
def update_order(order_id):
    log_request('update_order', {'order_id': order_id})
    
    order = Order.query.get(order_id)
    if not order:
        return error_response(ErrorCode.ORDER_NOT_FOUND, http_status=404)
    
    data = request.json
    if 'customer_name' in data:
        order.customer_name = data['customer_name']
    if 'product_type' in data:
        order.product_type = data['product_type']
    if 'quantity' in data:
        order.quantity = data['quantity']
    if 'width' in data:
        order.width = data['width']
    if 'length' in data:
        order.length = data['length']
    if 'status' in data:
        order.status = data['status']
    if 'quantity_per_roll' in data:
        order.quantity_per_roll = data['quantity_per_roll']
    
    db.session.commit()
    logger.info(f'Order updated: {order_id}')
    return api_response(order.to_dict(), '订单更新成功')

@api_bp.route('/orders/<int:order_id>', methods=['DELETE'])
@login_required
@handle_exceptions
def delete_order(order_id):
    log_request('delete_order', {'order_id': order_id})
    
    order = Order.query.get(order_id)
    if not order:
        return error_response(ErrorCode.ORDER_NOT_FOUND, http_status=404)
    
    db.session.delete(order)
    db.session.commit()
    logger.info(f'Order deleted: {order_id}')
    return api_response(None, '订单删除成功')

# Machine Routes
@api_bp.route('/machines', methods=['GET'])
@login_required
@handle_exceptions
def get_machines():
    machines = Machine.query.filter_by(is_active=True).all()
    return api_response([m.to_dict() for m in machines])

@api_bp.route('/machines', methods=['POST'])
@login_required
@handle_exceptions
def create_machine():
    data = request.json
    log_request('create_machine', data)
    
    new_machine = Machine(
        machine_id=data.get('machine_id'),
        machine_name=data.get('machine_name'),
        max_width=data.get('max_width'),
        daily_capacity=data.get('daily_capacity')
    )
    db.session.add(new_machine)
    db.session.commit()
    
    logger.info(f'Machine created: {new_machine.machine_id}')
    return api_response(new_machine.to_dict(), '纸机创建成功'), 201

# Production Plan Routes
@api_bp.route('/plans', methods=['GET'])
@login_required
@handle_exceptions
def get_plans():
    log_request('get_plans')
    plans = ProductionPlan.query.all()
    result = []
    for plan in plans:
        plan_dict = plan.to_dict()
        orders = Order.query.filter_by(plan_id=plan.id).all()
        plan_dict['orders'] = [o.to_dict() for o in orders]
        result.append(plan_dict)
    return api_response(result)

@api_bp.route('/plans', methods=['POST'])
@login_required
@handle_exceptions
def create_plan():
    data = request.json
    log_request('create_plan', data)
    
    if 'order_ids' in data and data['order_ids']:
        orders = Order.query.filter(Order.id.in_(data['order_ids'])).all()
        machines = Machine.query.filter_by(is_active=True).all()
        
        if not machines:
            return error_response(ErrorCode.NO_ACTIVE_MACHINES)
        
        plan_data = generate_production_plan(orders, machines)
        if not plan_data:
            return error_response(ErrorCode.PLAN_GENERATION_FAILED)
        
        plan_info = plan_data[0]
        new_plan = ProductionPlan(
            machine_id=plan_info['machine_id'],
            total_output=plan_info['total_output'],
            status='draft'
        )
        db.session.add(new_plan)
        db.session.flush()
        
        for order_id in plan_info['orders']:
            order = Order.query.get(order_id)
            if order:
                order.plan_id = new_plan.id
                order.status = 'planned'
        
        db.session.commit()
        
        # 返回包含关联订单的完整数据
        plan_dict = new_plan.to_dict()
        related_orders = Order.query.filter_by(plan_id=new_plan.id).all()
        plan_dict['orders'] = [o.to_dict() for o in related_orders]
        
        logger.info(f'Plan created with orders: {new_plan.id}')
        return api_response(plan_dict, '排产计划生成成功'), 201
    else:
        new_plan = ProductionPlan(
            machine_id=data.get('machine_id'),
            total_output=data.get('total_output'),
            status=data.get('status', 'draft')
        )
        db.session.add(new_plan)
        db.session.commit()
        
        plan_dict = new_plan.to_dict()
        plan_dict['orders'] = []
        
        logger.info(f'Manual plan created: {new_plan.id}')
        return api_response(plan_dict, '排产计划创建成功'), 201

@api_bp.route('/plans/<int:plan_id>', methods=['PUT'])
@login_required
@handle_exceptions
def update_plan(plan_id):
    log_request('update_plan', {'plan_id': plan_id})
    
    plan = ProductionPlan.query.get(plan_id)
    if not plan:
        return error_response(ErrorCode.PLAN_NOT_FOUND, http_status=404)
    
    data = request.json
    
    if 'order_ids' in data:
        old_orders = Order.query.filter_by(plan_id=plan_id).all()
        for order in old_orders:
            order.plan_id = None
            order.status = 'pending'
        
        if data['order_ids']:
            new_orders = Order.query.filter(Order.id.in_(data['order_ids'])).all()
            total_output = sum(o.quantity for o in new_orders)
            for order in new_orders:
                order.plan_id = plan_id
                order.status = 'planned'
            plan.total_output = total_output
    
    if 'machine_id' in data:
        plan.machine_id = data['machine_id']
    if 'total_output' in data:
        plan.total_output = data['total_output']
    if 'status' in data:
        plan.status = data['status']
    
    db.session.commit()
    logger.info(f'Plan updated: {plan_id}')
    return api_response(plan.to_dict(), '排产计划更新成功')

@api_bp.route('/plans/<int:plan_id>', methods=['DELETE'])
@login_required
@handle_exceptions
def delete_plan(plan_id):
    log_request('delete_plan', {'plan_id': plan_id})
    
    plan = ProductionPlan.query.get(plan_id)
    if not plan:
        return error_response(ErrorCode.PLAN_NOT_FOUND, http_status=404)
    
    orders = Order.query.filter_by(plan_id=plan_id).all()
    for order in orders:
        order.plan_id = None
        order.status = 'pending'
    
    db.session.delete(plan)
    db.session.commit()
    logger.info(f'Plan deleted: {plan_id}')
    return api_response(None, '排产计划删除成功')

# Slitting Scheme Routes
@api_bp.route('/plans/<int:plan_id>/slitting-scheme', methods=['POST'])
@login_required
@handle_exceptions
def generate_slitting_scheme(plan_id):
    log_request('generate_slitting_scheme', {'plan_id': plan_id})
    
    plan = ProductionPlan.query.get(plan_id)
    if not plan:
        return error_response(ErrorCode.PLAN_NOT_FOUND, http_status=404)
    
    data = request.json or {}
    parent_width = data.get('parent_width')
    
    if not parent_width:
        machine = Machine.query.filter_by(machine_id=plan.machine_id).first()
        if machine:
            parent_width = machine.max_width
        else:
            return error_response(ErrorCode.SCHEME_INVALID_WIDTH, '请指定母卷宽度')
    
    orders = Order.query.filter_by(plan_id=plan_id).all()
    if not orders:
        return error_response(ErrorCode.PLAN_NO_ORDERS)
    
    # 构建订单ID到客户名称的映射
    order_map = {o.id: o.customer_name for o in orders}
    
    order_demands = []
    for order in orders:
        order_demands.append({
            'width': order.width,
            'count': order.quantity_per_roll,
            'order_id': order.id
        })
    
    scheme_result = optimize_slitting_scheme(parent_width, order_demands)
    
    if not scheme_result:
        return error_response(ErrorCode.SCHEME_GENERATION_FAILED)
    
    # 在保存前，给 scheme_result 添加客户名称
    for scheme in scheme_result['schemes']:
        for item in scheme.get('items', []):
            order_id = item.get('order_id')
            item['customer_name'] = order_map.get(order_id, '-') if order_id else '-'
    
    scheme_details_json = json.dumps(scheme_result['schemes'], ensure_ascii=False)
    total_trim = scheme_result['total_trim_loss']
    efficiency = scheme_result['overall_efficiency']
    
    new_scheme = SlittingScheme(
        plan_id=plan_id,
        parent_width=parent_width,
        scheme_details=scheme_details_json,
        trim_loss=total_trim,
        efficiency=efficiency
    )
    db.session.add(new_scheme)
    db.session.commit()
    
    logger.info(f'Slitting scheme generated for plan: {plan_id}, efficiency: {efficiency}%')
    return api_response(new_scheme.to_dict(), '排刀方案生成成功'), 201

@api_bp.route('/plans/<int:plan_id>/slitting-scheme', methods=['GET'])
@login_required
@handle_exceptions
def get_slitting_scheme(plan_id):
    scheme = SlittingScheme.query.filter_by(plan_id=plan_id).order_by(SlittingScheme.created_at.desc()).first()
    if not scheme:
        return error_response(ErrorCode.SCHEME_NOT_FOUND, http_status=404)
    
    # 获取订单ID到客户名称的映射
    scheme_dict = scheme.to_dict()
    order_ids = set()
    for item in scheme_dict.get('scheme_details', []):
        for detail in item.get('items', []):
            if detail.get('order_id'):
                order_ids.add(detail['order_id'])
    
    orders = Order.query.filter(Order.id.in_(order_ids)).all()
    order_map = {o.id: o.customer_name for o in orders}
    
    # 替换 order_id 为 customer_name
    for item in scheme_dict.get('scheme_details', []):
        for detail in item.get('items', []):
            order_id = detail.get('order_id')
            detail['customer_name'] = order_map.get(order_id, '-') if order_id else '-'
    
    return api_response(scheme_dict)

@api_bp.route('/slitting-schemes', methods=['GET'])
@login_required
@handle_exceptions
def get_all_slitting_schemes():
    schemes = SlittingScheme.query.all()
    return api_response([s.to_dict() for s in schemes])
