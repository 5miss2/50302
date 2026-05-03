from datetime import datetime
from app import db

class Vehicle(db.Model):
    __tablename__ = 'vehicles'
    
    id = db.Column(db.Integer, primary_key=True)
    plate_number = db.Column(db.String(20), unique=True, nullable=False, index=True)
    vehicle_type = db.Column(db.String(50))  # 车辆类型：货车、三轮车等
    driver_name = db.Column(db.String(50))  # 司机姓名
    driver_phone = db.Column(db.String(20))  # 司机电话
    tare_weight = db.Column(db.Float, default=0.0)  # 车辆皮重（kg）
    max_weight = db.Column(db.Float, default=0.0)  # 最大载重（kg）
    description = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True)
    last_weigh_in = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    weight_records = db.relationship('WeightRecord', backref='vehicle', lazy='dynamic')
    transactions = db.relationship('Transaction', backref='vehicle', lazy='dynamic')
    
    def to_dict(self):
        return {
            'id': self.id,
            'plate_number': self.plate_number,
            'vehicle_type': self.vehicle_type,
            'driver_name': self.driver_name,
            'driver_phone': self.driver_phone,
            'tare_weight': self.tare_weight,
            'max_weight': self.max_weight,
            'description': self.description,
            'is_active': self.is_active,
            'last_weigh_in': self.last_weigh_in.isoformat() if self.last_weigh_in else None,
            'created_at': self.created_at.isoformat()
        }
    
    def __repr__(self):
        return f'<Vehicle {self.plate_number}>'
