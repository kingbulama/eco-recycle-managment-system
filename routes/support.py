from flask import request
from flask_jwt_extended import get_jwt_identity, jwt_required
from flask_restful import Resource
from ..extensions import db
from ..models import SupportComplaint


class ComplaintResource(Resource):
    @jwt_required()
    def get(self):
        complaints = SupportComplaint.query.filter_by(user_id=int(get_jwt_identity())).order_by(SupportComplaint.created_at.desc()).all()
        return {'complaints': [{'id': item.complaint_id, 'subject': item.subject, 'message': item.message, 'status': item.status, 'created_at': item.created_at.isoformat()} for item in complaints]}, 200

    @jwt_required()
    def post(self):
        data = request.get_json(silent=True) or {}
        subject = str(data.get('subject', '')).strip()
        message = str(data.get('message', '')).strip()
        if not subject or not message:
            return {'error': 'subject and message are required'}, 400
        complaint = SupportComplaint(user_id=int(get_jwt_identity()), subject=subject, message=message)
        db.session.add(complaint)
        db.session.commit()
        return {'id': complaint.complaint_id, 'status': complaint.status}, 201