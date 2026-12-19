from contextlib import closing
# Password reset tests (FR-05)
import sqlite3


def _last_link(client):
    msg = client.application.config['MAIL_OUTBOX'][-1]
    return msg['body'].strip().split('\n')[-1]


def test_password_reset_end_to_end(client):
    client.post('/register', data={'name': 'Reset Me', 'email': 'reset@example.com', 'password': 'oldpassword1'})
    client.post('/logout')
    r = client.post('/forgot-password', data={'email': 'reset@example.com'}, follow_redirects=True)
    assert b'a reset link has been sent' in r.data
    link = _last_link(client)
    token = link.rsplit('/', 1)[-1]
    r = client.post(f'/reset-password/{token}', data={'password': 'newpassword1', 'confirm_password': 'newpassword1'},
                    follow_redirects=True)
    assert b'has been updated' in r.data
    assert b'Invalid email or password' in client.post('/login', data={'email': 'reset@example.com', 'password': 'oldpassword1'},
                                                       follow_redirects=True).data
    r = client.post('/login', data={'email': 'reset@example.com', 'password': 'newpassword1'}, follow_redirects=True)
    assert b'Welcome back' in r.data


def test_reset_response_does_not_reveal_accounts(client):
    # FR-05 rule: the response must not disclose whether the email is registered
    client.post('/register', data={'name': 'Known', 'email': 'known@example.com', 'password': 'password123'})
    client.post('/logout')
    client.get('/login')  # consume the logout flash so both responses are compared on equal terms
    known = client.post('/forgot-password', data={'email': 'known@example.com'}, follow_redirects=True).data
    unknown = client.post('/forgot-password', data={'email': 'nobody@example.com'}, follow_redirects=True).data
    assert known == unknown
    assert len(client.application.config['MAIL_OUTBOX']) == 1  # only the real account received a message


def test_reset_token_is_single_use_and_stored_hashed(client):
    client.post('/register', data={'name': 'Once', 'email': 'once@example.com', 'password': 'password123'})
    client.post('/logout')
    client.post('/forgot-password', data={'email': 'once@example.com'})
    token = _last_link(client).rsplit('/', 1)[-1]
    with closing(sqlite3.connect(client.application.config['DATABASE'])) as c:
        stored = c.execute("SELECT token_hash FROM password_reset_tokens").fetchone()[0]
    assert stored != token and len(stored) == 64  # only the SHA-256 hash is persisted
    client.post(f'/reset-password/{token}', data={'password': 'firstnewpass', 'confirm_password': 'firstnewpass'})
    r = client.post(f'/reset-password/{token}', data={'password': 'secondnewpass', 'confirm_password': 'secondnewpass'},
                    follow_redirects=True)
    assert b'invalid or has expired' in r.data


def test_expired_reset_token_is_rejected(client):
    client.post('/register', data={'name': 'Late', 'email': 'late@example.com', 'password': 'password123'})
    client.post('/logout')
    client.post('/forgot-password', data={'email': 'late@example.com'})
    token = _last_link(client).rsplit('/', 1)[-1]
    with closing(sqlite3.connect(client.application.config['DATABASE'])) as c:
        c.execute("UPDATE password_reset_tokens SET expires_at='2000-01-01T00:00:00'")
        c.commit()
    r = client.post(f'/reset-password/{token}', data={'password': 'latenewpass', 'confirm_password': 'latenewpass'},
                    follow_redirects=True)
    assert b'invalid or has expired' in r.data
