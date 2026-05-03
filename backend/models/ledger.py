from datetime import datetime
from app import db

class Ledger(db.Model):
    __tablename__ = 'ledgers'
    
    id = db.Column(db.Integer, primary_key=True)
    ledger_no = db.Column(db.String(50), unique=True, nullable=False, index=True)  # 台账编号
    
    transaction_id = db.Column(db.Integer, db.ForeignKey('transactions.id'), index=True)
    
    entry_type = db.Column(db.String(20), nullable=False)  # income, expense, adjustment
    entry_category = db.Column(db.String(50), index=True)  # 收支分类：采购、销售、费用等
    
    amount = db.Column(db.Float, default=0.0)  # 金额
    currency = db.Column(db.String(10), default='CNY')
    
    transaction_date = db.Column(db.DateTime, index=True)  # 交易日期
    accounting_period = db.Column(db.String(20), index=True)  # 会计期间：2024-01
    
    description = db.Column(db.String(500))
    reference_no = db.Column(db.String(50), index=True)  # 参考单号
    
    operator_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    is_reconciled = db.Column(db.Boolean, default=False)  # 是否已对账
    reconciled_at = db.Column(db.DateTime)
    reconciled_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    
    status = db.Column(db.String(20), default='active')  # active, cancelled, adjusted
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'ledger_no': self.ledger_no,
            'transaction_id': self.transaction_id,
            'entry_type': self.entry_type,
            'entry_category': self.entry_category,
            'amount': self.amount,
            'currency': self.currency,
            'transaction_date': self.transaction_date.isoformat() if self.transaction_date else None,
            'accounting_period': self.accounting_period,
            'description': self.description,
            'reference_no': self.reference_no,
            'operator_id': self.operator_id,
            'is_reconciled': self.is_reconciled,
            'reconciled_at': self.reconciled_at.isoformat() if self.reconciled_at else None,
            'reconciled_by': self.reconciled_by,
            'status': self.status,
            'notes': self.notes,
            'created_at': self.created_at.isoformat()
        }
    
    def __repr__(self):
        return f'<Ledger {self.ledger_no}>'
