from flask import request
from flask_jwt_extended import get_jwt, get_jwt_identity, jwt_required
from flask_restful import Resource
from ..extensions import db
from .pickups import serialize
from ..models import PickupRequest, User


class DispatchResource(Resource):
    @jwt_required()
    def get(self):
        if get_jwt().get('role') not in ('Staff', 'Admin'):
            return {'error': 'Staff or Admin role required'}, 403
        state = request.args.get('state')
        query = PickupRequest.query.filter(PickupRequest.status.in_(['Pending', 'Dispatched']))
        if state:
            query = query.filter(PickupRequest.pickup_address.ilike(f'%{state}%'))
        pickups = query.order_by(PickupRequest.created_at.asc()).all()
        return {'pickups': [serialize(item) for item in pickups]}, 200

    @jwt_required()
    def post(self):
        if get_jwt().get('role') not in ('Staff', 'Admin'):
            return {'error': 'Staff or Admin role required'}, 403
        identity = int(get_jwt_identity())
        pickup = PickupRequest.query.filter_by(pickup_id=(request.get_json(silent=True) or {}).get('pickup_id')).first()
        if not pickup:
            return {'error': 'pickup not found'}, 404
        pickup.agent_id = identity
        pickup.status = 'Dispatched'
        db.session.commit()
        return {'id': pickup.pickup_id, 'status': pickup.status}, 200


class LiveLocationsResource(Resource):
    @jwt_required()
    def get(self):
        if get_jwt().get('role') not in ('Staff', 'Admin'):
            return {'error': 'Staff or Admin role required'}, 403
        users = User.query.filter(User.current_latitude.isnot(None), User.current_longitude.isnot(None)).all()
        return {'locations': [{'name': user.name, 'email': user.email, 'latitude': float(user.current_latitude), 'longitude': float(user.current_longitude), 'captured_at': user.current_location_at.isoformat()} for user in users]}, 200
