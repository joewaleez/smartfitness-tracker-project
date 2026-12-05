import pytest
from src import create_app

@pytest.fixture
def app(tmp_path):
    db=tmp_path/'test.db'
    app=create_app({'TESTING':True,'SECRET_KEY':'test','DATABASE':str(db)})
    yield app

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture
def logged_in_client(client):
    client.post('/register',data={'name':'Test User','email':'test@example.com','password':'password123'})
    return client
