from datetime import datetime
from app import db

class Transaction(db.Model):
    __tablename__ = 'transactions'
    
    id = db.Column(db.Integer, primary_key=True)
    transaction_no = db.Column(db.String(50), unique=True, nullable=False, index=True)  # 交易单号
    
    weight_record_id = db.Column(db.Integer, db.ForeignKey('weight_records.id'), unique=True, index=True)
    vehicle_id = db.Column(db.Integer, db.ForeignKey('vehicles.id'), index=True)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), index=True)
    operator_id = db.Column(db.Integer, db.ForeignKey('users.id'), index=True)
    
    weight = db.Column(db.Float, default=0.0)  # 结算重量
    unit_price = db.Column(db.Float, default=0.0)  # 单价（元/单位）
    base_amount = db.Column(db.Float, default=0.0)  # 基础金额
    
    impurity_rate = db.Column(db.Float, default=0.0)  # 杂质率
    impurity_weight = db.Column(db.Float, default=0.0)  # 杂质重量
    impurity_deduction = db.Column(db.Float, default=0.0)  # 杂质扣减金额
    
    other_deduction = db.Column(db.Float, default=0.0)  # 其他扣减金额
    tax_amount = db.Column(db.Float, default=0.0)  # 税额
    total_amount = db.Column(db.Float, default=0.0)  # 应付金额
    actual_amount = db.Column(db.Float, default=0.0)  # 实付金额
    
    payment_method = db.Column(db.String(20), default='cash')  # 支付方式：cash, bank, wechat, alipay
    payment_status = db.Column(db.String(20), default='unpaid')  # unpaid, partial, paid
    transaction_time = db.Column(db.DateTime, default=datetime.utcnow)
    
    print_count = db.Column(db.Integer, default=0)  # 打印次数
    last_print_time = db.Column(db.DateTime)
    
    status = db.Column(db.String(20), default='completed')  # completed, cancelled, reversed
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    ledger_entries = db.relationship('Ledger', backref='transaction', lazy='dynamic')
    
    def calculate_amounts(self):
        if self.weight and self.unit_price:
            self.base_amount = self.weight * self.unit_price
            self.impurity_deduction = self.impurity_weight * self.unit_price if self.impurity_weight else 0
            total_before_tax = self.base_amount - self.impurity_deduction - self.other_deduction
            if self.category and self.category.tax_rate:
                self.tax_amount = total_before_tax * (self.category.tax_rate / 100)
            self.total_amount = total_before_tax - self.tax_amount
            if self.actual_amount == 0:
                self.actual_amount = self.total_amount
    
    def to_dict(self):
        return {
            'id': self.id,
            'transaction_no': self.transaction_no,
            'weight_record_id': self.weight_record_id,
            'vehicle_id': self.vehicle_id,
            'category_id': self.category_id,
            'operator_id': self.operator_id,
            'weight': self.weight,
            'unit_price': self.unit_price,
            'base_amount': self.base_amount,
            'impurity_rate': self.impurity_rate,
            'impurity_weight': self.impurity_weight,
            'impurity_deduction': self.impurity_deduction,
            'other_deduction': self.other_deduction,
            'tax_amount': self.tax_amount,
            'total_amount': self.total_amount,
            'actual_amount': self.actual_amount,
            'payment_method': self.payment_method,
            'payment_status': self.payment_status,
            'transaction_time': self.transaction_time.isoformat() if self.transaction_time else None,
            'print_count': self.print_count,
            'last_print_time': self.last_print_time.isoformat() if self.last_print_time else None,
            'status': self.status,
            'notes': self.notes,
            'created_at': self.created_at.isoformat()
        }
    
    def __repr__(self):
        return f'<Transaction {self.transaction_no}>'
