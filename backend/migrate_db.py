"""
数据库迁移脚本：更新数据库表结构
"""
import os
import sqlite3
from app import create_app
from database import db

def migrate_table(cursor, table_name, columns_to_add):
    """迁移单个表的结构"""
    print(f"\n检查表: {table_name}")
    
    # 获取当前表结构
    cursor.execute(f'PRAGMA table_info("{table_name}")')
    columns = {row[1]: row[2] for row in cursor.fetchall()}
    
    if not columns:
        print(f"  表 {table_name} 不存在，将自动创建")
        return
    
    print(f"  当前列: {list(columns.keys())}")
    
    # 添加缺失的列
    for col_name, col_def in columns_to_add.items():
        if col_name not in columns:
            try:
                sql = f'ALTER TABLE "{table_name}" ADD COLUMN {col_name} {col_def}'
                cursor.execute(sql)
                print(f"  ✓ 添加列: {col_name}")
            except Exception as e:
                print(f"  ✗ 添加列 {col_name} 失败: {e}")
        else:
            print(f"  - 列 {col_name} 已存在")

def migrate_database():
    """迁移数据库表结构"""
    app = create_app()
    
    with app.app_context():
        conn = db.engine.raw_connection()
        cursor = conn.cursor()
        
        # 迁移 order 表
        order_columns = {
            'width': 'FLOAT NOT NULL DEFAULT 0',
            'length': 'FLOAT',
            'quantity_per_roll': 'INTEGER NOT NULL DEFAULT 1',
            'plan_id': 'INTEGER'
        }
        migrate_table(cursor, 'order', order_columns)
        
        # 迁移 production_plan 表
        plan_columns = {
            'status': 'VARCHAR(20) DEFAULT \'draft\''
        }
        migrate_table(cursor, 'production_plan', plan_columns)
        
        # 迁移 slitting_scheme 表
        scheme_columns = {
            'parent_width': 'FLOAT NOT NULL DEFAULT 0',
            'trim_loss': 'FLOAT NOT NULL DEFAULT 0',
            'created_at': 'DATETIME'
        }
        migrate_table(cursor, 'slitting_scheme', scheme_columns)
        
        # 检查并更新 NULL 值
        try:
            cursor.execute('SELECT COUNT(*) FROM "order" WHERE width IS NULL')
            null_count = cursor.fetchone()[0]
            if null_count > 0:
                cursor.execute('UPDATE "order" SET width = 0 WHERE width IS NULL')
                print("  ✓ 更新了 NULL width 值")
        except Exception as e:
            print(f"  注意: {e}")
        
        conn.commit()
        conn.close()
        
        print("\n数据库迁移完成！")
        print("注意: SQLite 不支持直接添加外键约束，plan_id 外键关系由应用层维护")

if __name__ == '__main__':
    migrate_database()
