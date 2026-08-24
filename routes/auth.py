from datetime import datetime
from flask import request
from flask_jwt_extended import create_access_token, get_jwt, get_jwt_identity, jwt_required
from flask_restful import Resource

from ..extensions import db
from ..models import User


class RegisterResource(Resource):
    def post(self):
        data = request.get_json(silent=True) or {}
        email = (data.get('email') or '').strip().lower()
        password = data.get('password')
        name = (data.get('name') or '').strip()
        role = (data.get('role') or 'User').strip().title()

        if not email or not password or not name:
            return {'error': 'name, email, and password are required'}, 400
        if role not in {'User', 'Staff', 'Admin'}:
            return {'error': 'role must be one of User, Staff, Admin'}, 400
        if User.query.filter_by(email=email).first():
            return {'error': 'email already registered'}, 409

        user = User(name=name, full_name=name, email=email, role=role, organisation=data.get('organisation'))
        user.password = password
        db.session.add(user)
        db.session.commit()
        return {'message': 'registered', 'user': user.to_public_dict()}, 201


class LoginResource(Resource):
    def post(self):
        data = request.get_json(silent=True) or {}
        email = (data.get('email') or '').strip().lower()
        password = data.get('password') or ''
        user = User.query.filter_by(email=email).first()
        if not user or not user.verify_password(password):
            return {'error': 'invalid credentials'}, 401
        token = create_access_token(
            identity=str(user.user_id),
            additional_claims={'role': user.role, 'email': user.email},
        )
        return {'access_token': token, 'user': user.to_public_dict()}, 200


class MeResource(Resource):
    @jwt_required()
    def get(self):
        identity = get_jwt_identity()
        user = User.query.get(int(identity))
        return user.to_public_dict(), 200


class LocationResource(Resource):
    @jwt_required()
    def put(self):
        data = request.get_json(silent=True) or {}
        try:
            latitude = float(data['latitude'])
            longitude = float(data['longitude'])
            if not -90 <= latitude <= 90 or not -180 <= longitude <= 180:
                raise ValueError
        except (KeyError, TypeError, ValueError):
            return {'error': 'valid latitude and longitude are required'}, 400
        user = User.query.get(int(get_jwt_identity()))
        user.current_latitude = latitude
        user.current_longitude = longitude
        user.current_location_at = datetime.utcnow()
        db.session.commit()
        return {'location': user.to_public_dict()['current_location']}, 200
