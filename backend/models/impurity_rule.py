from datetime import datetime
from app import db

class ImpurityRule(db.Model):
    __tablename__ = 'impurity_rules'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    code = db.Column(db.String(50), unique=True, nullable=False, index=True)
    
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), index=True)
    vehicle_type = db.Column(db.String(50))  # 适用车辆类型，NULL表示所有
    
    min_weight = db.Column(db.Float, default=0.0)  # 最小重量（kg）
    max_weight = db.Column(db.Float)  # 最大重量（kg），NULL表示无上限
    
    base_rate = db.Column(db.Float, default=0.0)  # 基础杂质率（%）
    extra_rate_per_100kg = db.Column(db.Float, default=0.0)  # 每超过100kg额外增加的杂质率
    
    deduction_amount = db.Column(db.Float, default=0.0)  # 固定扣重金额（元）
    deduction_weight = db.Column(db.Float, default=0.0)  # 固定扣重重量（kg）
    
    description = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True)
    priority = db.Column(db.Integer, default=0)  # 优先级，数值越大越优先
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    category = db.relationship('Category', backref='impurity_rules')
    
    def calculate_impurity_rate(self, weight):
        rate = self.base_rate
        if self.extra_rate_per_100kg > 0 and weight > 0:
            extra_100kg = (weight - self.min_weight) // 100
            if extra_100kg > 0:
                rate += extra_100kg * self.extra_rate_per_100kg
        return rate
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'code': self.code,
            'category_id': self.category_id,
            'vehicle_type': self.vehicle_type,
            'min_weight': self.min_weight,
            'max_weight': self.max_weight,
            'base_rate': self.base_rate,
            'extra_rate_per_100kg': self.extra_rate_per_100kg,
            'deduction_amount': self.deduction_amount,
            'deduction_weight': self.deduction_weight,
            'description': self.description,
            'is_active': self.is_active,
            'priority': self.priority,
            'created_at': self.created_at.isoformat()
        }
    
    def __repr__(self):
        return f'<ImpurityRule {self.name}>'
