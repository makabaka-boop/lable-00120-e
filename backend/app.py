from flask import Flask
from flask_cors import CORS
from database import db
from routes import api_bp
from models import User, Machine, Order

def create_app():
    import os
    app = Flask(__name__)
    # 使用 instance 文件夹存储数据库
    instance_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'instance')
    os.makedirs(instance_path, exist_ok=True)
    db_path = os.path.join(instance_path, 'production.db')
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = 'your-secret-key-change-in-production'
    
    # 配置 CORS 支持 session cookie
    CORS(app, supports_credentials=True, origins=['http://localhost:5173', 'http://localhost:8080'])
    
    db.init_app(app)
    
    app.register_blueprint(api_bp, url_prefix='/api')
    
    with app.app_context():
        db.create_all()
        # 初始化默认数据
        init_default_user()
        init_default_machines()
        init_test_orders()
        
    return app

def init_default_user():
    """初始化默认管理员账号"""
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(username='admin')
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()
        print("默认管理员账号已创建: admin / admin123")

def init_default_machines():
    """初始化默认纸机配置"""
    machines = [
        {'machine_id': 'PM-01', 'machine_name': '纸机1号', 'max_width': 3200, 'daily_capacity': 100},
        {'machine_id': 'PM-02', 'machine_name': '纸机2号', 'max_width': 2800, 'daily_capacity': 80},
        {'machine_id': 'PM-03', 'machine_name': '纸机3号', 'max_width': 3600, 'daily_capacity': 120},
    ]
    
    for m_data in machines:
        machine = Machine.query.filter_by(machine_id=m_data['machine_id']).first()
        if not machine:
            machine = Machine(**m_data)
            db.session.add(machine)
    
    db.session.commit()
    print("默认纸机配置已创建")

def init_test_orders():
    """初始化测试订单数据"""
    # 检查是否已有订单
    if Order.query.count() > 0:
        return
    
    test_orders = [
        {'customer_name': '华东包装有限公司', 'product_type': '包装纸', 'quantity': 15.5, 'width': 1200, 'quantity_per_roll': 3},
        {'customer_name': '文华印刷厂', 'product_type': '文化纸', 'quantity': 8.0, 'width': 900, 'quantity_per_roll': 2},
        {'customer_name': '办公用品批发商', 'product_type': '静电复印纸', 'quantity': 5.0, 'width': 700, 'quantity_per_roll': 5},
        {'customer_name': '精品礼盒制造', 'product_type': '白卡纸', 'quantity': 12.0, 'width': 1000, 'quantity_per_roll': 2},
        {'customer_name': '南方纸业贸易', 'product_type': '包装纸', 'quantity': 20.0, 'width': 1500, 'quantity_per_roll': 4},
        {'customer_name': '学生文具公司', 'product_type': '文化纸', 'quantity': 6.5, 'width': 800, 'quantity_per_roll': 3},
        {'customer_name': '快递包装供应商', 'product_type': '包装纸', 'quantity': 25.0, 'width': 1100, 'quantity_per_roll': 5},
        {'customer_name': '高档印刷公司', 'product_type': '白卡纸', 'quantity': 10.0, 'width': 850, 'quantity_per_roll': 2},
    ]
    
    for order_data in test_orders:
        order = Order(**order_data)
        db.session.add(order)
    
    db.session.commit()
    print(f"测试订单数据已创建: {len(test_orders)} 条")

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5001)
