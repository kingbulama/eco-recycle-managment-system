from datetime import datetime
from decimal import Decimal
from flask import request
from flask_jwt_extended import get_jwt, get_jwt_identity, jwt_required
from flask_restful import Resource
from ..extensions import db
from ..models import PickupLog, PickupRequest, User

COEFFICIENTS = {'Plastic': 15, 'Metal': 18, 'Paper & cardboard': 10, 'Glass': 12, 'E-Waste': 25, 'Organic': 4}


def serialize(pickup):
    location = None
    if pickup.latitude is not None and pickup.longitude is not None:
        location = {'latitude': float(pickup.latitude), 'longitude': float(pickup.longitude), 'captured_at': pickup.location_captured_at.isoformat() if pickup.location_captured_at else None}
    return {'id': pickup.pickup_id, 'material': pickup.waste_category, 'estimated_weight': float(pickup.estimated_weight), 'address': pickup.pickup_address, 'status': pickup.status, 'qr_token': pickup.verification_token, 'location': location}


class PickupResource(Resource):
    @jwt_required()
    def get(self):
        identity = int(get_jwt_identity())
        pickups = PickupRequest.query.filter_by(user_id=identity).order_by(PickupRequest.created_at.desc()).all()
        return {'pickups': [serialize(item) for item in pickups]}, 200

    @jwt_required()
    def post(self):
        data = request.get_json(silent=True) or {}
        try:
            weight = Decimal(str(data['estimated_weight']))
            if weight <= 0 or not data.get('waste_category') or not data.get('pickup_address'):
                raise ValueError
        except (KeyError, ValueError, ArithmeticError):
            return {'error': 'material, state, and a positive weight_kg are required'}, 400
        identity = int(get_jwt_identity())
        location = data.get('location') or {}
        pickup = PickupRequest(user_id=identity, waste_category=data['waste_category'], estimated_weight=weight, pickup_address=data['pickup_address'], latitude=location.get('latitude'), longitude=location.get('longitude'), location_captured_at=datetime.fromisoformat(location['captured_at']) if location.get('captured_at') else None)
        db.session.add(pickup)
        db.session.commit()
        return serialize(pickup), 201


class PickupVerifyResource(Resource):
    @jwt_required()
    def post(self, pickup_id):
        identity = int(get_jwt_identity())
        claims = get_jwt()
        if claims.get('role') not in ('Staff', 'Admin'):
            return {'error': 'Staff or Admin role required'}, 403
        pickup = PickupRequest.query.filter_by(pickup_id=pickup_id).with_for_update().first()
        token = (request.get_json(silent=True) or {}).get('qr_token')
        if not pickup or pickup.verification_token != token:
            return {'error': 'pickup pass is invalid'}, 404
        if pickup.status not in ('Pending', 'Dispatched'):
            return {'error': f'pickup is already {pickup.status}'}, 409
        data = request.get_json(silent=True) or {}
        verified_weight = Decimal(str(data.get('verified_weight', pickup.estimated_weight)))
        if verified_weight <= 0:
            return {'error': 'verified_weight must be positive'}, 400
        pickup.status = 'Verified'
        points = int(verified_weight * COEFFICIENTS.get(pickup.waste_category, 1))
        user = db.session.query(User).filter_by(user_id=pickup.user_id).with_for_update().one()
        user.point_balance += points
        db.session.add(PickupLog(pickup_id=pickup.pickup_id, verified_weight=verified_weight, points_awarded=points, verified_by_staff_id=identity))
        db.session.commit()
        return {'pickup': serialize(pickup), 'earned_points': points}, 200
