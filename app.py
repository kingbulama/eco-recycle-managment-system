from flask import Flask, send_from_directory
from sqlalchemy import inspect, text
from flask_restful import Api

from .config import Config
from .extensions import bcrypt, db, jwt
from .models import User
from .routes import auth, dispatch, payouts, pickups, support


def create_app(config_object=None):
    base_dir = __import__('pathlib').Path(__file__).resolve().parent.parent
    app = Flask(__name__, static_folder=str(base_dir), static_url_path='')
    app.config.from_object(config_object or Config)
    app.config['JSON_SORT_KEYS'] = False

    db.init_app(app)
    bcrypt.init_app(app)
    jwt.init_app(app)

    api = Api(app)

    api.add_resource(auth.RegisterResource, '/api/auth/register')
    api.add_resource(auth.LoginResource, '/api/auth/login')
    api.add_resource(auth.MeResource, '/api/auth/me')
    api.add_resource(auth.LocationResource, '/api/auth/location')
    api.add_resource(pickups.PickupResource, '/api/pickups')
    api.add_resource(pickups.PickupVerifyResource, '/api/pickups/<int:pickup_id>/verify')
    api.add_resource(payouts.PayoutResource, '/api/payouts')
    api.add_resource(payouts.PayoutApprovalResource, '/api/payouts/review', '/api/payouts/<string:reference>/review')
    api.add_resource(dispatch.DispatchResource, '/api/dispatch')
    api.add_resource(dispatch.LiveLocationsResource, '/api/dispatch/locations')
    api.add_resource(support.ComplaintResource, '/api/support/complaints')

    @app.route('/')
    def index_redirect():
        return send_from_directory(base_dir, 'login.html')

    @app.route('/api/health')
    def health_check():
        return {'status': 'ok'}, 200

    with app.app_context():
        db.create_all()
        user_columns = {column['name'] for column in inspect(db.engine).get_columns('users')}
        legacy_user_columns = {
            'name': "TEXT NOT NULL DEFAULT 'Resident'",
            'full_name': "TEXT NOT NULL DEFAULT 'Resident'",
            'organisation': 'VARCHAR(120)',
            'current_latitude': 'NUMERIC(10, 7)',
            'current_longitude': 'NUMERIC(10, 7)',
            'current_location_at': 'DATETIME',
        }
        for column, definition in legacy_user_columns.items():
            if column not in user_columns:
                db.session.execute(text(f'ALTER TABLE users ADD COLUMN {column} {definition}'))
        db.session.commit()
        if app.config.get('DEMO_MODE'):
            demo_admin = User.query.filter_by(email=app.config['DEMO_ADMIN_EMAIL']).first()
            if not demo_admin:
                demo_admin = User(name='Operations Administrator', email=app.config['DEMO_ADMIN_EMAIL'], role='Admin')
                db.session.add(demo_admin)
            demo_admin.password = app.config['DEMO_ADMIN_PASSWORD']
            demo_admin.role = 'Admin'
            db.session.commit()
        pickup_columns = {column['name'] for column in inspect(db.engine).get_columns('pickup_requests')}
        for column, definition in {'latitude': 'NUMERIC(10, 7)', 'longitude': 'NUMERIC(10, 7)', 'location_captured_at': 'DATETIME'}.items():
            if column not in pickup_columns:
                db.session.execute(text(f'ALTER TABLE pickup_requests ADD COLUMN {column} {definition}'))
        payout_columns = {column['name'] for column in inspect(db.engine).get_columns('payout_transactions')}
        if 'redemption_code' not in payout_columns:
            db.session.execute(text('ALTER TABLE payout_transactions ADD COLUMN redemption_code VARCHAR(80)'))
        db.session.commit()

    return app


if __name__ == '__main__':
    create_app().run(host='0.0.0.0', port=5000, debug=True)
