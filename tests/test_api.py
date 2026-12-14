from fastapi.testclient import TestClient
import db
from main import app

def test_decision_endpoint(tmp_path, monkeypatch):
    monkeypatch.setattr(db, 'DB_PATH', str(tmp_path / 'test.db'))
    db.init_db()
    client = TestClient(app)
    body = dict(applicant_name='Test User', email='test@example.com', monthly_income=5000,
                monthly_expenses=2500, existing_debt_repayments=200, loan_amount=10000,
                term_months=36, employment_status='full_time')
    r = client.post('/decision', json=body)
    assert r.status_code == 200
    assert r.json()['decision'] == 'approve'

def test_invalid_input_rejected():
    client = TestClient(app)
    r = client.post('/decision', json={'applicant_name': 'x'})
    assert r.status_code == 422