from datetime import datetime
from app import db

class WeightRecord(db.Model):
    __tablename__ = 'weight_records'
    
    id = db.Column(db.Integer, primary_key=True)
    record_no = db.Column(db.String(50), unique=True, nullable=False, index=True)  # 过磅单号
    vehicle_id = db.Column(db.Integer, db.ForeignKey('vehicles.id'), index=True)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), index=True)
    
    weigh_in_time = db.Column(db.DateTime, nullable=False)  # 进站过磅时间
    weigh_out_time = db.Column(db.DateTime)  # 出站过磅时间
    
    gross_weight = db.Column(db.Float, default=0.0)  # 毛重（kg）
    tare_weight = db.Column(db.Float, default=0.0)  # 皮重（kg）
    net_weight = db.Column(db.Float, default=0.0)  # 净重（kg）
    
    impurity_rate = db.Column(db.Float, default=0.0)  # 杂质率（%）
    impurity_weight = db.Column(db.Float, default=0.0)  # 杂质重量（kg）
    actual_weight = db.Column(db.Float, default=0.0)  # 实际结算重量（kg）
    
    scale_source = db.Column(db.String(20))  # 重量来源：manual(手动), scale(磅秤)
    operator_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    status = db.Column(db.String(20), default='pending')  # pending, completed, cancelled
    
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    transaction = db.relationship('Transaction', backref='weight_record', uselist=False)
    
    def calculate_weights(self):
        if self.gross_weight > 0 and self.tare_weight > 0:
            self.net_weight = max(0, self.gross_weight - self.tare_weight)
            self.impurity_weight = self.net_weight * (self.impurity_rate / 100)
            self.actual_weight = self.net_weight - self.impurity_weight
    
    def to_dict(self):
        return {
            'id': self.id,
            'record_no': self.record_no,
            'vehicle_id': self.vehicle_id,
            'category_id': self.category_id,
            'weigh_in_time': self.weigh_in_time.isoformat() if self.weigh_in_time else None,
            'weigh_out_time': self.weigh_out_time.isoformat() if self.weigh_out_time else None,
            'gross_weight': self.gross_weight,
            'tare_weight': self.tare_weight,
            'net_weight': self.net_weight,
            'impurity_rate': self.impurity_rate,
            'impurity_weight': self.impurity_weight,
            'actual_weight': self.actual_weight,
            'scale_source': self.scale_source,
            'operator_id': self.operator_id,
            'status': self.status,
            'notes': self.notes,
            'created_at': self.created_at.isoformat()
        }
    
    def __repr__(self):
        return f'<WeightRecord {self.record_no}>'
