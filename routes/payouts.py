import hashlib
import hmac
from uuid import uuid4
from flask import Blueprint, current_app, request
from flask_jwt_extended import get_jwt, get_jwt_identity, jwt_required
from flask_restful import Resource
from ..extensions import db
from ..models import PayoutTransaction, User

webhook = Blueprint('paystack_webhook', __name__)


class PayoutResource(Resource):
    @jwt_required()
    def get(self):
        identity = int(get_jwt_identity())
        payouts = PayoutTransaction.query.filter_by(user_id=identity).order_by(PayoutTransaction.created_at.desc()).all()
        return {'payouts': [{'reference': item.payout_reference, 'points': item.points_deducted, 'amount_naira': float(item.naira_amount), 'status': item.status, 'bank_code': item.bank_code, 'account_number': item.account_number, 'created_at': item.created_at.isoformat()} for item in payouts]}, 200

    @jwt_required()
    def post(self):
        if get_jwt().get('role') != 'User':
            return {'error': 'User role required'}, 403
        data = request.get_json(silent=True) or {}
        try:
            points = int(data.get('points', 0))
        except (TypeError, ValueError):
            return {'error': 'points must be a positive whole number'}, 400
        if points <= 0:
            return {'error': 'points must be positive'}, 400
        identity = int(get_jwt_identity())
        data = request.get_json(silent=True) or {}
        bank_code = str(data.get('bank_code', '')).strip()
        account_number = str(data.get('account_number', '')).strip()
        if not bank_code or not account_number:
            return {'error': 'bank_code and account_number are required'}, 400
        with db.session.begin():
            user = db.session.query(User).filter_by(user_id=identity).with_for_update().one()
            if user.point_balance < points:
                return {'error': 'insufficient points'}, 422
            reference = f'RL-{uuid4().hex}'
            payout = PayoutTransaction(user_id=user.user_id, points_deducted=points, naira_amount=points * 14.05, payout_reference=reference, redemption_code=f'REDEEM-{uuid4().hex[:10].upper()}', bank_code=bank_code, account_number=account_number, status='Pending')
            user.point_balance -= points
            db.session.add(payout)
        return {'reference': reference, 'redemption_code': payout.redemption_code, 'status': payout.status, 'amount_naira': float(payout.naira_amount)}, 201


class PayoutApprovalResource(Resource):
    @jwt_required()
    def get(self):
        if get_jwt().get('role') not in ('Staff', 'Admin'):
            return {'error': 'Staff or Admin role required'}, 403
        payouts = PayoutTransaction.query.order_by(PayoutTransaction.created_at.desc()).all()
        return {'payouts': [{'reference': item.payout_reference, 'email': item.user.email, 'points': item.points_deducted, 'amount_naira': float(item.naira_amount), 'status': item.status, 'bank_code': item.bank_code, 'account_number': item.account_number} for item in payouts]}, 200

    @jwt_required()
    def post(self, reference):
        if get_jwt().get('role') not in ('Staff', 'Admin'):
            return {'error': 'Staff or Admin role required'}, 403
        payout = PayoutTransaction.query.filter_by(payout_reference=reference).first()
        if not payout:
            return {'error': 'payout not found'}, 404
        if payout.status != 'Pending':
            return {'error': f'payout is already {payout.status}'}, 409
        action = (request.get_json(silent=True) or {}).get('action', 'approve').lower()
        if action not in ('approve', 'reject'):
            return {'error': 'action must be approve or reject'}, 400
        payout.status = 'Approved' if action == 'approve' else 'Rejected'
        if action == 'reject':
            user = db.session.query(User).filter_by(user_id=payout.user_id).with_for_update().one()
            user.point_balance += payout.points_deducted
        db.session.commit()
        return {'reference': payout.payout_reference, 'status': payout.status, 'amount_naira': float(payout.naira_amount)}, 200


@webhook.post('/api/webhooks/paystack')
def paystack_webhook():
    signature = request.headers.get('x-paystack-signature', '')
    secret = current_app.config['PAYSTACK_SECRET_KEY']
    expected = hmac.new(secret.encode(), request.get_data(), hashlib.sha512).hexdigest()
    if not secret or not hmac.compare_digest(signature, expected):
        return {'error': 'invalid signature'}, 401
    payload = request.get_json(silent=True) or {}
    data = payload.get('data', {})
    reference = data.get('reference')
    payout = PayoutTransaction.query.filter_by(payout_reference=reference).first()
    if not payout:
        return {'error': 'unknown reference'}, 404
    if payout.status != 'Success':
        payout.status = 'Success' if payload.get('event') == 'transfer.success' else 'Failed'
        db.session.commit()
    return {'received': True}, 200
