import unittest
from backend.app import create_app
from backend.extensions import db
from backend.models import User


class TestApiContract(unittest.TestCase):
    def setUp(self):
        class TestConfig:
            TESTING = True
            SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
            SQLALCHEMY_TRACK_MODIFICATIONS = False
            JWT_SECRET_KEY = 'test-secret'
            REDIS_URL = 'redis://localhost:6379/0'
            PAYSTACK_SECRET_KEY = ''
            CORS_ORIGINS = ['*']

        self.app = create_app(TestConfig)
        self.client = self.app.test_client()
        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def token(self, email, password, role):
        response = self.client.post('/api/auth/register', json={'name': role, 'email': email, 'password': password, 'role': role})
        self.assertEqual(response.status_code, 201)
        response = self.client.post('/api/auth/login', json={'email': email, 'password': password})
        self.assertEqual(response.status_code, 200)
        return response.json['access_token']

    def test_user_can_create_pickup_and_staff_can_verify_once(self):
        user_token = self.token('user@example.com', 'password', 'User')
        staff_token = self.token('staff@example.com', 'password', 'Staff')
        pickup = self.client.post('/api/pickups', headers={'Authorization': f'Bearer {user_token}'}, json={'waste_category': 'Plastic', 'estimated_weight': 10, 'pickup_address': 'Lagos'}).json
        verification = self.client.post(f"/api/pickups/{pickup['id']}/verify", headers={'Authorization': f'Bearer {staff_token}'}, json={'qr_token': pickup['qr_token'], 'verified_weight': 12})
        self.assertEqual(verification.status_code, 200)
        duplicate = self.client.post(f"/api/pickups/{pickup['id']}/verify", headers={'Authorization': f'Bearer {staff_token}'}, json={'qr_token': pickup['qr_token'], 'verified_weight': 12})
        self.assertEqual(duplicate.status_code, 409)

    def test_staff_cannot_redeem_points(self):
        staff_token = self.token('staff2@example.com', 'password', 'Staff')
        response = self.client.post('/api/payouts', headers={'Authorization': f'Bearer {staff_token}'}, json={'points': 1, 'bank_code': '058', 'account_number': '0123456789'})
        self.assertEqual(response.status_code, 403)


if __name__ == '__main__':
    unittest.main()
