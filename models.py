from datetime import datetime
from uuid import uuid4

from .extensions import db, bcrypt


class User(db.Model):
    __tablename__ = 'users'

    user_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    full_name = db.Column(db.String(120), nullable=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(40), nullable=False, default='User')
    organisation = db.Column(db.String(120), nullable=True)
    point_balance = db.Column(db.Integer, default=0, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    current_latitude = db.Column(db.Numeric(10, 7), nullable=True)
    current_longitude = db.Column(db.Numeric(10, 7), nullable=True)
    current_location_at = db.Column(db.DateTime, nullable=True)

    @property
    def password(self):
        raise AttributeError('Password is not readable.')

    @password.setter
    def password(self, value):
        self.password_hash = bcrypt.generate_password_hash(value).decode('utf-8')

    def verify_password(self, value):
        return bcrypt.check_password_hash(self.password_hash, value)

    def to_public_dict(self):
        return {
            'id': self.user_id,
            'name': self.name,
            'email': self.email,
            'role': self.role,
            'organisation': self.organisation,
            'point_balance': self.point_balance,
            'current_location': {'latitude': float(self.current_latitude), 'longitude': float(self.current_longitude), 'captured_at': self.current_location_at.isoformat()} if self.current_latitude is not None and self.current_longitude is not None else None,
        }


class PickupRequest(db.Model):
    __tablename__ = 'pickup_requests'

    pickup_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    waste_category = db.Column(db.String(80), nullable=False)
    estimated_weight = db.Column(db.Numeric(10, 2), nullable=False)
    pickup_address = db.Column(db.String(255), nullable=False)
    status = db.Column(db.String(32), default='Pending', nullable=False)
    verification_token = db.Column(db.String(64), default=lambda: uuid4().hex, unique=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    agent_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=True)
    latitude = db.Column(db.Numeric(10, 7), nullable=True)
    longitude = db.Column(db.Numeric(10, 7), nullable=True)
    location_captured_at = db.Column(db.DateTime, nullable=True)

    user = db.relationship('User', foreign_keys=[user_id])
    agent = db.relationship('User', foreign_keys=[agent_id])


class PickupLog(db.Model):
    __tablename__ = 'pickup_logs'

    log_id = db.Column(db.Integer, primary_key=True)
    pickup_id = db.Column(db.Integer, db.ForeignKey('pickup_requests.pickup_id'), nullable=False)
    verified_weight = db.Column(db.Numeric(10, 2), nullable=False)
    points_awarded = db.Column(db.Integer, nullable=False)
    verified_by_staff_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    pickup = db.relationship('PickupRequest')
    staff = db.relationship('User', foreign_keys=[verified_by_staff_id])


class PayoutTransaction(db.Model):
    __tablename__ = 'payout_transactions'

    payout_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    points_deducted = db.Column(db.Integer, nullable=False)
    naira_amount = db.Column(db.Numeric(10, 2), nullable=False)
    payout_reference = db.Column(db.String(120), unique=True, nullable=False)
    bank_code = db.Column(db.String(30), nullable=False)
    account_number = db.Column(db.String(30), nullable=False)
    status = db.Column(db.String(32), default='Pending', nullable=False)
    redemption_code = db.Column(db.String(80), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    user = db.relationship('User')


class SupportComplaint(db.Model):
    __tablename__ = 'support_complaints'

    complaint_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    subject = db.Column(db.String(160), nullable=False)
    message = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(32), default='Open', nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    user = db.relationship('User')
