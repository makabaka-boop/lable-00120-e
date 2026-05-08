"""
排产计划和排刀方案算法
"""
import json
from typing import List, Dict, Tuple
from models import Order, Machine, ProductionPlan, SlittingScheme

def generate_production_plan(orders: List[Order], machines: List[Machine], target_date=None):
    """
    根据订单生成排产计划
    
    Args:
        orders: 待处理的订单列表
        machines: 可用纸机列表
        target_date: 目标日期
    
    Returns:
        排产计划列表
    """
    plans = []
    remaining_orders = orders.copy()
    
    # 按产品类型和优先级分组订单
    orders_by_type = {}
    for order in remaining_orders:
        if order.product_type not in orders_by_type:
            orders_by_type[order.product_type] = []
        orders_by_type[order.product_type].append(order)
    
    # 为每个产品类型分配纸机
    for product_type, type_orders in orders_by_type.items():
        # 选择适合的纸机（根据最大宽度）
        suitable_machines = [m for m in machines if m.is_active]
        if not suitable_machines:
            continue
            
        # 按产能排序，优先使用产能大的
        suitable_machines.sort(key=lambda x: x.daily_capacity, reverse=True)
        
        current_machine = suitable_machines[0]
        total_quantity = sum(o.quantity for o in type_orders)
        
        # 计算需要多少天
        days_needed = total_quantity / current_machine.daily_capacity
        
        plan = {
            'machine_id': current_machine.machine_id,
            'total_output': total_quantity,
            'orders': [o.id for o in type_orders],
            'days_needed': days_needed
        }
        plans.append(plan)
    
    return plans

def calculate_slitting_scheme(parent_width: float, orders: List[Dict], min_trim: float = 5.0):
    """
    计算最优排刀方案（一维背包问题变种）
    
    Args:
        parent_width: 母卷宽度(mm)
        orders: 订单需求列表 [{width: 1000, count: 2, order_id: 1}, ...]
        min_trim: 最小废料宽度(mm)
    
    Returns:
        最优排刀方案
    """
    if not orders:
        return None
    
    # 展开订单需求为单个宽度需求
    width_demands = []
    for order in orders:
        width = order['width']
        count = order.get('count', 1)
        for _ in range(count):
            width_demands.append({
                'width': width,
                'order_id': order.get('order_id')
            })
    
    # 过滤掉超过母卷宽度的需求
    valid_demands = [d for d in width_demands if d['width'] <= parent_width]
    if not valid_demands:
        return None
    
    # 使用贪心算法：优先放置大宽度，尽量填满母卷
    valid_demands.sort(key=lambda x: x['width'], reverse=True)
    
    schemes = []
    remaining_demands = valid_demands.copy()
    
    while remaining_demands:
        current_scheme = []
        current_width = 0
        
        # 尝试填充当前母卷
        i = 0
        while i < len(remaining_demands):
            demand = remaining_demands[i]
            # 只要能放下就放入
            if current_width + demand['width'] <= parent_width:
                current_scheme.append(demand)
                current_width += demand['width']
                remaining_demands.pop(i)
            else:
                i += 1
        
        if current_scheme:
            trim_loss = parent_width - current_width
            efficiency = (current_width / parent_width) * 100 if parent_width > 0 else 0
            
            # 统计每个宽度的数量
            scheme_summary = {}
            for item in current_scheme:
                width_key = str(item['width'])
                if width_key not in scheme_summary:
                    scheme_summary[width_key] = {
                        'width': item['width'],
                        'count': 0,
                        'order_id': item.get('order_id')
                    }
                scheme_summary[width_key]['count'] += 1
            
            schemes.append({
                'items': list(scheme_summary.values()),
                'total_width': current_width,
                'trim_loss': trim_loss,
                'efficiency': round(efficiency, 2)
            })
        else:
            # 如果无法放置任何需求，跳过最大的（不应该发生，因为已过滤）
            if remaining_demands:
                remaining_demands.pop(0)
    
    if not schemes:
        return None
    
    # 计算整体效率
    total_used = sum(s['total_width'] for s in schemes)
    total_parent = parent_width * len(schemes)
    overall_efficiency = (total_used / total_parent) * 100 if total_parent > 0 else 0
    
    return {
        'schemes': schemes,
        'parent_width': parent_width,
        'total_rolls': len(schemes),
        'overall_efficiency': round(overall_efficiency, 2),
        'total_trim_loss': sum(s['trim_loss'] for s in schemes)
    }

def optimize_slitting_scheme(parent_width: float, orders: List[Dict], max_iterations: int = 100):
    """
    优化排刀方案（使用多次尝试找到更好的方案）
    
    Args:
        parent_width: 母卷宽度
        orders: 订单需求
        max_iterations: 最大迭代次数
    
    Returns:
        最优方案
    """
    best_scheme = None
    best_efficiency = 0
    
    # 尝试不同的订单排列顺序
    import random
    for _ in range(max_iterations):
        shuffled_orders = orders.copy()
        random.shuffle(shuffled_orders)
        
        scheme = calculate_slitting_scheme(parent_width, shuffled_orders)
        if scheme and scheme['overall_efficiency'] > best_efficiency:
            best_efficiency = scheme['overall_efficiency']
            best_scheme = scheme
    
    return best_scheme or calculate_slitting_scheme(parent_width, orders)
