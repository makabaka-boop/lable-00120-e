from database import db
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    customer_name = db.Column(db.String(100), nullable=False)
    order_date = db.Column(db.DateTime, default=datetime.utcnow)
    product_type = db.Column(db.String(50), nullable=False) # e.g., 包装纸, 文化纸
    quantity = db.Column(db.Float, nullable=False) # in tons
    width = db.Column(db.Float, nullable=False) # 客户需求宽度(mm)
    length = db.Column(db.Float) # 客户需求长度(m)，可选
    quantity_per_roll = db.Column(db.Integer, default=1) # 每卷数量
    status = db.Column(db.String(20), default='pending') # pending, planned, completed
    plan_id = db.Column(db.Integer, db.ForeignKey('production_plan.id'), nullable=True)

    def to_dict(self):
        return {
            'id': self.id,
            'customer_name': self.customer_name,
            'order_date': self.order_date.isoformat() if self.order_date else None,
            'product_type': self.product_type,
            'quantity': self.quantity,
            'width': self.width,
            'length': self.length,
            'quantity_per_roll': self.quantity_per_roll,
            'status': self.status,
            'plan_id': self.plan_id
        }

class Machine(db.Model):
    """纸机配置"""
    id = db.Column(db.Integer, primary_key=True)
    machine_id = db.Column(db.String(50), unique=True, nullable=False)
    machine_name = db.Column(db.String(100), nullable=False)
    max_width = db.Column(db.Float, nullable=False) # 最大宽度(mm)
    daily_capacity = db.Column(db.Float, nullable=False) # 日产能(吨)
    is_active = db.Column(db.Boolean, default=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'machine_id': self.machine_id,
            'machine_name': self.machine_name,
            'max_width': self.max_width,
            'daily_capacity': self.daily_capacity,
            'is_active': self.is_active
        }

class ProductionPlan(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    plan_date = db.Column(db.DateTime, default=datetime.utcnow)
    machine_id = db.Column(db.String(50), nullable=False)
    total_output = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default='draft') # draft, confirmed, completed
    
    def to_dict(self):
        return {
            'id': self.id,
            'plan_date': self.plan_date.isoformat() if self.plan_date else None,
            'machine_id': self.machine_id,
            'total_output': self.total_output,
            'status': self.status
        }

class SlittingScheme(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    plan_id = db.Column(db.Integer, db.ForeignKey('production_plan.id'), nullable=False)
    parent_width = db.Column(db.Float, nullable=False) # 母卷宽度(mm)
    scheme_details = db.Column(db.Text, nullable=False) # JSON string: [{width: 1000, count: 2, order_id: 1}, ...]
    trim_loss = db.Column(db.Float, nullable=False) # 废料宽度(mm)
    efficiency = db.Column(db.Float, nullable=False) # 利用率(%)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        import json
        return {
            'id': self.id,
            'plan_id': self.plan_id,
            'parent_width': self.parent_width,
            'scheme_details': json.loads(self.scheme_details) if self.scheme_details else [],
            'trim_loss': self.trim_loss,
            'efficiency': self.efficiency,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
