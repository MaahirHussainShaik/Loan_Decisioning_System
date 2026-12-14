import json, sqlite3
from pathlib import Path

DB_PATH = str(Path(__file__).parent / 'data' / 'lending.db')


def get_conn():
    Path(DB_PATH).parent.mkdir(exist_ok=True)
    return sqlite3.connect(DB_PATH)

def init_db():
    with get_conn() as c:
        c.executescript('''
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            applicant_name TEXT, email TEXT,
            monthly_income REAL, monthly_expenses REAL,
            existing_debt_repayments REAL,
            loan_amount REAL, term_months INTEGER,
            employment_status TEXT
        );
        CREATE TABLE IF NOT EXISTS decisions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            application_id INTEGER REFERENCES applications(id),
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            decision TEXT, reasons TEXT,
            dti REAL, surplus REAL, repayment REAL,
            rules_version TEXT
        );
        ''')

def save(app, result):
    m = result['metrics']
    with get_conn() as c:
        cur = c.execute(
            'INSERT INTO applications (applicant_name, email, monthly_income, monthly_expenses, '
            'existing_debt_repayments, loan_amount, term_months, employment_status) '
            'VALUES (?,?,?,?,?,?,?,?)',
            (app['applicant_name'], app['email'], app['monthly_income'],
             app['monthly_expenses'], app['existing_debt_repayments'],
             app['loan_amount'], app['term_months'], app['employment_status']))
        app_id = cur.lastrowid
        c.execute(
            'INSERT INTO decisions (application_id, decision, reasons, dti, surplus, repayment, rules_version) '
            'VALUES (?,?,?,?,?,?,?)',
            (app_id, result['decision'], json.dumps(result['reasons']),
             m['dti'], m['surplus'], m['repayment'], result['rules_version']))
    return app_id