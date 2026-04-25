from fastapi.testclient import TestClient

from auth import app as auth_module


class FakeCursor:
    def __init__(self, fetchone_result=None):
        self.fetchone_result = fetchone_result
        self.executed = []
        self.closed = False

    def execute(self, query, params):
        self.executed.append((query, params))

    def fetchone(self):
        return self.fetchone_result

    def close(self):
        self.closed = True


class FakeConnection:
    def __init__(self, cursor):
        self._cursor = cursor
        self.committed = False
        self.closed = False

    def cursor(self, dictionary=False):
        return self._cursor

    def commit(self):
        self.committed = True

    def close(self):
        self.closed = True


client = TestClient(auth_module.app)


def test_status_returns_ok():
    response = client.get("/api/status")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_send_code_success(monkeypatch):
    fake_cursor = FakeCursor()
    fake_conn = FakeConnection(fake_cursor)
    monkeypatch.setattr(auth_module, "get_db", lambda: fake_conn)

    response = client.post("/api/send-code", data={"phone": "+7 (999) 123-45-67"})

    assert response.status_code == 200
    assert response.json() == {"success": True}
    assert fake_conn.committed is True
    assert fake_cursor.closed is True
    assert fake_conn.closed is True
    assert fake_cursor.executed, "SQL query should be executed"
    query, params = fake_cursor.executed[0]
    assert "INSERT INTO vtb" in query
    assert params[0] == "+79991234567"


def test_verify_code_success(monkeypatch):
    fake_cursor = FakeCursor(fetchone_result={"id": 42, "status": "no_pai"})
    fake_conn = FakeConnection(fake_cursor)
    monkeypatch.setattr(auth_module, "get_db", lambda: fake_conn)

    response = client.post("/api/verify-code", data={"phone": "+7 (999) 123-45-67", "code": "000000"})

    assert response.status_code == 200
    assert response.json() == {"success": True, "status": "no_pai", "id": 42}
    assert fake_cursor.closed is True
    assert fake_conn.closed is True
