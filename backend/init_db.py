from app import create_app, db
from models import User, Category, Vehicle, ImpurityRule
from datetime import datetime

app = create_app('development')

def init_database():
    with app.app_context():
        print('创建数据库表...')
        db.create_all()
        print('数据库表创建成功！')
        
        print('创建默认管理员账户...')
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            admin = User(
                username='admin',
                real_name='系统管理员',
                role='admin',
                is_active=True
            )
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print('默认管理员账户创建成功！')
            print('用户名: admin')
            print('密码: admin123')
        else:
            print('管理员账户已存在。')
        
        print('创建默认废品品类...')
        default_categories = [
            {'code': 'IRON', 'name': '废铁', 'unit': 'kg', 'base_price': 2.5, 'tax_rate': 0.0, 'impurity_rate': 5.0},
            {'code': 'COPPER', 'name': '废铜', 'unit': 'kg', 'base_price': 45.0, 'tax_rate': 0.0, 'impurity_rate': 3.0},
            {'code': 'ALUMINUM', 'name': '废铝', 'unit': 'kg', 'base_price': 12.0, 'tax_rate': 0.0, 'impurity_rate': 4.0},
            {'code': 'PLASTIC', 'name': '废塑料', 'unit': 'kg', 'base_price': 1.2, 'tax_rate': 0.0, 'impurity_rate': 10.0},
            {'code': 'PAPER', 'name': '废纸', 'unit': 'kg', 'base_price': 0.8, 'tax_rate': 0.0, 'impurity_rate': 8.0},
            {'code': 'STEEL', 'name': '废钢', 'unit': 'kg', 'base_price': 2.8, 'tax_rate': 0.0, 'impurity_rate': 6.0},
            {'code': 'ELECTRONIC', 'name': '电子废品', 'unit': 'kg', 'base_price': 8.0, 'tax_rate': 0.0, 'impurity_rate': 15.0},
        ]
        
        for cat_data in default_categories:
            existing = Category.query.filter_by(code=cat_data['code']).first()
            if not existing:
                category = Category(**cat_data)
                db.session.add(category)
        
        db.session.commit()
        print('默认废品品类创建成功！')
        
        print('创建示例车辆...')
        example_vehicles = [
            {'plate_number': '京A12345', 'vehicle_type': '货车', 'driver_name': '张三', 'driver_phone': '13800138001', 'tare_weight': 5000.0},
            {'plate_number': '京B67890', 'vehicle_type': '三轮车', 'driver_name': '李四', 'driver_phone': '13800138002', 'tare_weight': 500.0},
        ]
        
        for veh_data in example_vehicles:
            existing = Vehicle.query.filter_by(plate_number=veh_data['plate_number']).first()
            if not existing:
                vehicle = Vehicle(**veh_data)
                db.session.add(vehicle)
        
        db.session.commit()
        print('示例车辆创建成功！')
        
        print('创建示例杂质规则...')
        example_rules = [
            {
                'code': 'IRON_LIGHT',
                'name': '废铁轻载规则',
                'category_code': 'IRON',
                'min_weight': 0.0,
                'max_weight': 1000.0,
                'base_rate': 3.0,
                'priority': 10
            },
            {
                'code': 'IRON_HEAVY',
                'name': '废铁重载规则',
                'category_code': 'IRON',
                'min_weight': 1000.0,
                'base_rate': 5.0,
                'extra_rate_per_100kg': 0.1,
                'priority': 20
            },
        ]
        
        for rule_data in example_rules:
            category_code = rule_data.pop('category_code', None)
            existing = ImpurityRule.query.filter_by(code=rule_data['code']).first()
            if not existing:
                if category_code:
                    category = Category.query.filter_by(code=category_code).first()
                    if category:
                        rule_data['category_id'] = category.id
                rule = ImpurityRule(**rule_data)
                db.session.add(rule)
        
        db.session.commit()
        print('示例杂质规则创建成功！')
        
        print('\n数据库初始化完成！')
        print('='*50)
        print('系统访问地址: http://localhost:5000')
        print('API文档: http://localhost:5000/api')
        print('='*50)

if __name__ == '__main__':
    init_database()
