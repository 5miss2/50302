from flask import Blueprint, jsonify, request
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from datetime import datetime, timedelta
from app import db
from models import User, Category, Vehicle, WeightRecord, Transaction, ImpurityRule, Ledger

api_bp = Blueprint('api', __name__)

# ==================== 认证相关接口 ====================
@api_bp.route('/auth/login', methods=['POST'])
def login():
    data = request.get_json()
    if not data or 'username' not in data or 'password' not in data:
        return jsonify({'error': '用户名和密码不能为空'}), 400
    
    user = User.query.filter_by(username=data['username']).first()
    if not user or not user.check_password(data['password']):
        return jsonify({'error': '用户名或密码错误'}), 401
    
    if not user.is_active:
        return jsonify({'error': '用户已被禁用'}), 403
    
    user.last_login = datetime.utcnow()
    db.session.commit()
    
    access_token = create_access_token(
        identity=user.id,
        expires_delta=timedelta(hours=8)
    )
    
    return jsonify({
        'message': '登录成功',
        'access_token': access_token,
        'user': user.to_dict()
    }), 200

@api_bp.route('/auth/me', methods=['GET'])
@jwt_required()
def get_current_user():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': '用户不存在'}), 404
    return jsonify(user.to_dict()), 200

# ==================== 品类管理接口 ====================
@api_bp.route('/categories', methods=['GET'])
@jwt_required()
def get_categories():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    is_active = request.args.get('is_active', None)
    
    query = Category.query
    if is_active is not None:
        query = query.filter_by(is_active=is_active == 'true')
    
    pagination = query.order_by(Category.sort_order, Category.id).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'items': [cat.to_dict() for cat in pagination.items],
        'total': pagination.total,
        'page': page,
        'per_page': per_page,
        'pages': pagination.pages
    }), 200

@api_bp.route('/categories/<int:id>', methods=['GET'])
@jwt_required()
def get_category(id):
    category = Category.query.get_or_404(id)
    return jsonify(category.to_dict()), 200

@api_bp.route('/categories', methods=['POST'])
@jwt_required()
def create_category():
    data = request.get_json()
    
    if not data or 'name' not in data:
        return jsonify({'error': '品类名称不能为空'}), 400
    
    if Category.query.filter_by(code=data.get('code')).first():
        return jsonify({'error': '品类编码已存在'}), 400
    
    category = Category(
        code=data.get('code', f'CAT{datetime.now().strftime("%Y%m%d%H%M%S")}'),
        name=data['name'],
        description=data.get('description'),
        unit=data.get('unit', 'kg'),
        base_price=data.get('base_price', 0.0),
        tax_rate=data.get('tax_rate', 0.0),
        impurity_rate=data.get('impurity_rate', 0.0),
        sort_order=data.get('sort_order', 0)
    )
    
    db.session.add(category)
    db.session.commit()
    
    return jsonify({
        'message': '品类创建成功',
        'category': category.to_dict()
    }), 201

@api_bp.route('/categories/<int:id>', methods=['PUT'])
@jwt_required()
def update_category(id):
    category = Category.query.get_or_404(id)
    data = request.get_json()
    
    if 'name' in data:
        category.name = data['name']
    if 'description' in data:
        category.description = data['description']
    if 'unit' in data:
        category.unit = data['unit']
    if 'base_price' in data:
        category.base_price = data['base_price']
    if 'tax_rate' in data:
        category.tax_rate = data['tax_rate']
    if 'impurity_rate' in data:
        category.impurity_rate = data['impurity_rate']
    if 'is_active' in data:
        category.is_active = data['is_active']
    if 'sort_order' in data:
        category.sort_order = data['sort_order']
    
    db.session.commit()
    return jsonify({
        'message': '品类更新成功',
        'category': category.to_dict()
    }), 200

@api_bp.route('/categories/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_category(id):
    category = Category.query.get_or_404(id)
    
    if category.weight_records.count() > 0 or category.transactions.count() > 0:
        return jsonify({'error': '该品类已被使用，无法删除'}), 400
    
    db.session.delete(category)
    db.session.commit()
    return jsonify({'message': '品类删除成功'}), 200

# ==================== 车辆管理接口 ====================
@api_bp.route('/vehicles', methods=['GET'])
@jwt_required()
def get_vehicles():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    plate_number = request.args.get('plate_number', None)
    
    query = Vehicle.query
    if plate_number:
        query = query.filter(Vehicle.plate_number.contains(plate_number))
    
    pagination = query.order_by(Vehicle.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'items': [v.to_dict() for v in pagination.items],
        'total': pagination.total,
        'page': page,
        'per_page': per_page,
        'pages': pagination.pages
    }), 200

@api_bp.route('/vehicles/<int:id>', methods=['GET'])
@jwt_required()
def get_vehicle(id):
    vehicle = Vehicle.query.get_or_404(id)
    return jsonify(vehicle.to_dict()), 200

@api_bp.route('/vehicles/plate/<string:plate>', methods=['GET'])
@jwt_required()
def get_vehicle_by_plate(plate):
    vehicle = Vehicle.query.filter_by(plate_number=plate).first()
    if not vehicle:
        return jsonify({'error': '车辆不存在'}), 404
    return jsonify(vehicle.to_dict()), 200

@api_bp.route('/vehicles', methods=['POST'])
@jwt_required()
def create_vehicle():
    data = request.get_json()
    
    if not data or 'plate_number' not in data:
        return jsonify({'error': '车牌号不能为空'}), 400
    
    if Vehicle.query.filter_by(plate_number=data['plate_number']).first():
        return jsonify({'error': '车牌号已存在'}), 400
    
    vehicle = Vehicle(
        plate_number=data['plate_number'],
        vehicle_type=data.get('vehicle_type'),
        driver_name=data.get('driver_name'),
        driver_phone=data.get('driver_phone'),
        tare_weight=data.get('tare_weight', 0.0),
        max_weight=data.get('max_weight', 0.0),
        description=data.get('description')
    )
    
    db.session.add(vehicle)
    db.session.commit()
    
    return jsonify({
        'message': '车辆创建成功',
        'vehicle': vehicle.to_dict()
    }), 201

@api_bp.route('/vehicles/<int:id>', methods=['PUT'])
@jwt_required()
def update_vehicle(id):
    vehicle = Vehicle.query.get_or_404(id)
    data = request.get_json()
    
    for key in ['vehicle_type', 'driver_name', 'driver_phone', 
                'tare_weight', 'max_weight', 'description', 'is_active']:
        if key in data:
            setattr(vehicle, key, data[key])
    
    db.session.commit()
    return jsonify({
        'message': '车辆更新成功',
        'vehicle': vehicle.to_dict()
    }), 200

@api_bp.route('/vehicles/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_vehicle(id):
    vehicle = Vehicle.query.get_or_404(id)
    
    if vehicle.weight_records.count() > 0 or vehicle.transactions.count() > 0:
        return jsonify({'error': '该车辆已被使用，无法删除'}), 400
    
    db.session.delete(vehicle)
    db.session.commit()
    return jsonify({'message': '车辆删除成功'}), 200

# ==================== 过磅记录接口 ====================
@api_bp.route('/weight-records', methods=['GET'])
@jwt_required()
def get_weight_records():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    status = request.args.get('status', None)
    record_no = request.args.get('record_no', None)
    
    query = WeightRecord.query
    if status:
        query = query.filter_by(status=status)
    if record_no:
        query = query.filter(WeightRecord.record_no.contains(record_no))
    
    pagination = query.order_by(WeightRecord.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'items': [r.to_dict() for r in pagination.items],
        'total': pagination.total,
        'page': page,
        'per_page': per_page,
        'pages': pagination.pages
    }), 200

@api_bp.route('/weight-records/<int:id>', methods=['GET'])
@jwt_required()
def get_weight_record(id):
    record = WeightRecord.query.get_or_404(id)
    return jsonify(record.to_dict()), 200

@api_bp.route('/weight-records', methods=['POST'])
@jwt_required()
def create_weight_record():
    data = request.get_json()
    user_id = get_jwt_identity()
    
    if not data or 'vehicle_id' not in data:
        return jsonify({'error': '车辆信息不能为空'}), 400
    
    vehicle = Vehicle.query.get(data['vehicle_id'])
    if not vehicle:
        return jsonify({'error': '车辆不存在'}), 404
    
    record_no = f'WR{datetime.now().strftime("%Y%m%d%H%M%S")}'
    
    weight_record = WeightRecord(
        record_no=record_no,
        vehicle_id=data['vehicle_id'],
        category_id=data.get('category_id'),
        weigh_in_time=datetime.utcnow(),
        gross_weight=data.get('gross_weight', 0.0),
        tare_weight=data.get('tare_weight', vehicle.tare_weight),
        impurity_rate=data.get('impurity_rate', 0.0),
        scale_source=data.get('scale_source', 'manual'),
        operator_id=user_id,
        status='pending',
        notes=data.get('notes')
    )
    
    weight_record.calculate_weights()
    
    db.session.add(weight_record)
    db.session.commit()
    
    return jsonify({
        'message': '过磅记录创建成功',
        'weight_record': weight_record.to_dict()
    }), 201

@api_bp.route('/weight-records/<int:id>/complete', methods=['POST'])
@jwt_required()
def complete_weight_record(id):
    weight_record = WeightRecord.query.get_or_404(id)
    data = request.get_json()
    
    if weight_record.status == 'completed':
        return jsonify({'error': '该过磅记录已完成'}), 400
    
    if 'gross_weight' in data:
        weight_record.gross_weight = data['gross_weight']
    if 'tare_weight' in data:
        weight_record.tare_weight = data['tare_weight']
    if 'impurity_rate' in data:
        weight_record.impurity_rate = data['impurity_rate']
    if 'category_id' in data:
        weight_record.category_id = data['category_id']
    
    weight_record.weigh_out_time = datetime.utcnow()
    weight_record.calculate_weights()
    weight_record.status = 'completed'
    
    db.session.commit()
    
    return jsonify({
        'message': '过磅完成',
        'weight_record': weight_record.to_dict()
    }), 200

# ==================== 交易结算接口 ====================
@api_bp.route('/transactions', methods=['GET'])
@jwt_required()
def get_transactions():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    transaction_no = request.args.get('transaction_no', None)
    payment_status = request.args.get('payment_status', None)
    start_date = request.args.get('start_date', None)
    end_date = request.args.get('end_date', None)
    
    query = Transaction.query
    if transaction_no:
        query = query.filter(Transaction.transaction_no.contains(transaction_no))
    if payment_status:
        query = query.filter_by(payment_status=payment_status)
    if start_date:
        query = query.filter(Transaction.transaction_time >= datetime.fromisoformat(start_date))
    if end_date:
        query = query.filter(Transaction.transaction_time <= datetime.fromisoformat(end_date))
    
    pagination = query.order_by(Transaction.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'items': [t.to_dict() for t in pagination.items],
        'total': pagination.total,
        'page': page,
        'per_page': per_page,
        'pages': pagination.pages
    }), 200

@api_bp.route('/transactions/<int:id>', methods=['GET'])
@jwt_required()
def get_transaction(id):
    transaction = Transaction.query.get_or_404(id)
    return jsonify(transaction.to_dict()), 200

@api_bp.route('/transactions', methods=['POST'])
@jwt_required()
def create_transaction():
    data = request.get_json()
    user_id = get_jwt_identity()
    
    if not data or 'weight_record_id' not in data:
        return jsonify({'error': '过磅记录不能为空'}), 400
    
    weight_record = WeightRecord.query.get(data['weight_record_id'])
    if not weight_record:
        return jsonify({'error': '过磅记录不存在'}), 404
    
    if weight_record.status != 'completed':
        return jsonify({'error': '过磅记录未完成'}), 400
    
    existing_transaction = Transaction.query.filter_by(
        weight_record_id=data['weight_record_id']
    ).first()
    if existing_transaction:
        return jsonify({'error': '该过磅记录已存在交易'}), 400
    
    category = Category.query.get(weight_record.category_id)
    unit_price = data.get('unit_price', category.base_price if category else 0.0)
    
    transaction_no = f'TR{datetime.now().strftime("%Y%m%d%H%M%S")}'
    
    transaction = Transaction(
        transaction_no=transaction_no,
        weight_record_id=data['weight_record_id'],
        vehicle_id=weight_record.vehicle_id,
        category_id=weight_record.category_id,
        operator_id=user_id,
        weight=weight_record.actual_weight,
        unit_price=unit_price,
        impurity_rate=weight_record.impurity_rate,
        impurity_weight=weight_record.impurity_weight,
        other_deduction=data.get('other_deduction', 0.0),
        payment_method=data.get('payment_method', 'cash'),
        payment_status='paid' if data.get('actual_amount', 0) > 0 else 'unpaid',
        actual_amount=data.get('actual_amount', 0.0),
        transaction_time=datetime.utcnow(),
        notes=data.get('notes')
    )
    
    transaction.calculate_amounts()
    
    db.session.add(transaction)
    
    ledger_no = f'LG{datetime.now().strftime("%Y%m%d%H%M%S")}'
    ledger = Ledger(
        ledger_no=ledger_no,
        transaction_id=transaction.id,
        entry_type='expense',
        entry_category='采购',
        amount=transaction.actual_amount,
        transaction_date=transaction.transaction_time,
        accounting_period=transaction.transaction_time.strftime('%Y-%m'),
        description=f'收购废品-{category.name if category else ""}',
        reference_no=transaction.transaction_no,
        operator_id=user_id
    )
    
    db.session.add(ledger)
    db.session.commit()
    
    return jsonify({
        'message': '交易创建成功',
        'transaction': transaction.to_dict(),
        'ledger': ledger.to_dict()
    }), 201

# ==================== 台账接口 ====================
@api_bp.route('/ledgers', methods=['GET'])
@jwt_required()
def get_ledgers():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    entry_type = request.args.get('entry_type', None)
    entry_category = request.args.get('entry_category', None)
    accounting_period = request.args.get('accounting_period', None)
    is_reconciled = request.args.get('is_reconciled', None)
    
    query = Ledger.query
    if entry_type:
        query = query.filter_by(entry_type=entry_type)
    if entry_category:
        query = query.filter_by(entry_category=entry_category)
    if accounting_period:
        query = query.filter_by(accounting_period=accounting_period)
    if is_reconciled is not None:
        query = query.filter_by(is_reconciled=is_reconciled == 'true')
    
    pagination = query.order_by(Ledger.transaction_date.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    base_query = Ledger.query
    if entry_category:
        base_query = base_query.filter_by(entry_category=entry_category)
    if accounting_period:
        base_query = base_query.filter_by(accounting_period=accounting_period)
    if is_reconciled is not None:
        base_query = base_query.filter_by(is_reconciled=is_reconciled == 'true')
    
    if entry_type == 'income':
        income_total = base_query.filter_by(entry_type='income').with_entities(
            db.func.sum(Ledger.amount)
        ).scalar() or 0
        expense_total = 0
    elif entry_type == 'expense':
        income_total = 0
        expense_total = base_query.filter_by(entry_type='expense').with_entities(
            db.func.sum(Ledger.amount)
        ).scalar() or 0
    elif entry_type == 'adjustment':
        income_total = 0
        expense_total = 0
    else:
        income_total = base_query.filter_by(entry_type='income').with_entities(
            db.func.sum(Ledger.amount)
        ).scalar() or 0
        expense_total = base_query.filter_by(entry_type='expense').with_entities(
            db.func.sum(Ledger.amount)
        ).scalar() or 0
    
    return jsonify({
        'items': [l.to_dict() for l in pagination.items],
        'total': pagination.total,
        'page': page,
        'per_page': per_page,
        'pages': pagination.pages,
        'summary': {
            'income_total': income_total,
            'expense_total': expense_total,
            'net_profit': income_total - expense_total
        }
    }), 200

@api_bp.route('/ledgers/<int:id>', methods=['GET'])
@jwt_required()
def get_ledger(id):
    ledger = Ledger.query.get_or_404(id)
    return jsonify(ledger.to_dict()), 200

@api_bp.route('/ledgers/reconcile', methods=['POST'])
@jwt_required()
def reconcile_ledgers():
    data = request.get_json()
    user_id = get_jwt_identity()
    
    ledger_ids = data.get('ledger_ids', [])
    if not ledger_ids:
        return jsonify({'error': '请选择要对账的记录'}), 400
    
    ledgers = Ledger.query.filter(Ledger.id.in_(ledger_ids)).all()
    for ledger in ledgers:
        ledger.is_reconciled = True
        ledger.reconciled_at = datetime.utcnow()
        ledger.reconciled_by = user_id
    
    db.session.commit()
    
    return jsonify({
        'message': f'成功对账 {len(ledgers)} 条记录',
        'count': len(ledgers)
    }), 200

# ==================== 杂质规则接口 ====================
@api_bp.route('/impurity-rules', methods=['GET'])
@jwt_required()
def get_impurity_rules():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    category_id = request.args.get('category_id', None)
    
    query = ImpurityRule.query
    if category_id:
        query = query.filter_by(category_id=category_id)
    
    pagination = query.order_by(ImpurityRule.priority.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'items': [r.to_dict() for r in pagination.items],
        'total': pagination.total,
        'page': page,
        'per_page': per_page,
        'pages': pagination.pages
    }), 200

@api_bp.route('/impurity-rules/<int:id>', methods=['GET'])
@jwt_required()
def get_impurity_rule(id):
    rule = ImpurityRule.query.get_or_404(id)
    return jsonify(rule.to_dict()), 200

@api_bp.route('/impurity-rules', methods=['POST'])
@jwt_required()
def create_impurity_rule():
    data = request.get_json()
    
    if not data or 'name' not in data:
        return jsonify({'error': '规则名称不能为空'}), 400
    
    if not data.get('code'):
        data['code'] = f'IR{datetime.now().strftime("%Y%m%d%H%M%S")}'
    
    rule = ImpurityRule(
        name=data['name'],
        code=data['code'],
        category_id=data.get('category_id'),
        vehicle_type=data.get('vehicle_type'),
        min_weight=data.get('min_weight', 0.0),
        max_weight=data.get('max_weight'),
        base_rate=data.get('base_rate', 0.0),
        extra_rate_per_100kg=data.get('extra_rate_per_100kg', 0.0),
        deduction_amount=data.get('deduction_amount', 0.0),
        deduction_weight=data.get('deduction_weight', 0.0),
        description=data.get('description'),
        priority=data.get('priority', 0)
    )
    
    db.session.add(rule)
    db.session.commit()
    
    return jsonify({
        'message': '杂质规则创建成功',
        'rule': rule.to_dict()
    }), 201

# ==================== 统计接口 ====================
@api_bp.route('/statistics/dashboard', methods=['GET'])
@jwt_required()
def get_dashboard_stats():
    today = datetime.utcnow().date()
    today_start = datetime.combine(today, datetime.min.time())
    
    today_transactions = Transaction.query.filter(
        Transaction.transaction_time >= today_start
    ).all()
    
    today_amount = sum(t.actual_amount for t in today_transactions)
    today_weight = sum(t.weight for t in today_transactions)
    today_count = len(today_transactions)
    
    pending_weigh = WeightRecord.query.filter_by(status='pending').count()
    unpaid_transactions = Transaction.query.filter_by(payment_status='unpaid').count()
    
    recent_transactions = Transaction.query.order_by(
        Transaction.created_at.desc()
    ).limit(10).all()
    
    return jsonify({
        'today': {
            'amount': today_amount,
            'weight': today_weight,
            'count': today_count
        },
        'pending': {
            'weigh_count': pending_weigh,
            'unpaid_count': unpaid_transactions
        },
        'recent_transactions': [t.to_dict() for t in recent_transactions]
    }), 200
