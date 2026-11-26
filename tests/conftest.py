import pytest
from app import create_app, db

@pytest.fixture()
def app(tmp_path):
    database = tmp_path / 'test.db'
    app = create_app({'TESTING': True, 'SQLALCHEMY_DATABASE_URI': f'sqlite:///{database}', 'SECRET_KEY':'test'})
    yield app
    with app.app_context():
        db.session.remove()
        db.drop_all()

@pytest.fixture()
def client(app):
    return app.test_client()

@pytest.fixture()
def valid_payload():
    return {'name':'Test crane','capacity_t':10,'span_m':25,'lifting_height_m':7.9,'end_approach_m':0.235}
