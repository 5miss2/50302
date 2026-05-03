from datetime import datetime
from app import db

class Category(db.Model):
    __tablename__ = 'categories'
    
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(20), unique=True, nullable=False, index=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    unit = db.Column(db.String(20), default='kg')  # 计量单位
    base_price = db.Column(db.Float, default=0.0)  # 基础价格（元/单位）
    tax_rate = db.Column(db.Float, default=0.0)  # 税率
    impurity_rate = db.Column(db.Float, default=0.0)  # 默认杂质率
    is_active = db.Column(db.Boolean, default=True)
    sort_order = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    weight_records = db.relationship('WeightRecord', backref='category', lazy='dynamic')
    transactions = db.relationship('Transaction', backref='category', lazy='dynamic')
    
    def to_dict(self):
        return {
            'id': self.id,
            'code': self.code,
            'name': self.name,
            'description': self.description,
            'unit': self.unit,
            'base_price': self.base_price,
            'tax_rate': self.tax_rate,
            'impurity_rate': self.impurity_rate,
            'is_active': self.is_active,
            'sort_order': self.sort_order,
            'created_at': self.created_at.isoformat()
        }
    
    def __repr__(self):
        return f'<Category {self.name}>'
