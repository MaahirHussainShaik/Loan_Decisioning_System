import copy
import pytest
from engine import decide, load_rules

RULES = load_rules()
BASE = dict(monthly_income=5000, monthly_expenses=2500,
            existing_debt_repayments=200, loan_amount=10000,
            term_months=36, employment_status='full_time')

SCENARIOS = [
    ('clean', {}, 'approve'),
    ('unemployed', {'employment_status': 'unemployed'}, 'decline'),
    ('casual', {'employment_status': 'casual'}, 'refer'),
    ('self_employed', {'employment_status': 'self_employed'}, 'refer'),
    ('high_dti', dict(monthly_income=3000, monthly_expenses=1000, existing_debt_repayments=800,
                      loan_amount=25000, term_months=36), 'decline'),
    ('borderline_dti', dict(monthly_income=4000, monthly_expenses=1500, existing_debt_repayments=800,
                            loan_amount=20000, term_months=36), 'refer'),
    ('amount_too_high', {'loan_amount': 60000}, 'decline'),
    ('large_loan_strong_income', dict(monthly_income=10000, monthly_expenses=3000, existing_debt_repayments=0,
                                      loan_amount=30000, term_months=60), 'refer'),
    ('negative_surplus', dict(monthly_income=3000, monthly_expenses=2800, existing_debt_repayments=0,
                              loan_amount=5000, term_months=24), 'decline'),
    ('thin_surplus', dict(monthly_income=3000, monthly_expenses=2500, existing_debt_repayments=0,
                          loan_amount=5000, term_months=24), 'refer'),
    ('term_too_short', {'term_months': 3}, 'decline'),
]

@pytest.mark.parametrize('name, overrides, expected', SCENARIOS)
def test_scenarios(name, overrides, expected):
    assert decide({**BASE, **overrides}, RULES)['decision'] == expected

def test_decline_beats_refer():
    result = decide({**BASE, 'employment_status': 'unemployed', 'loan_amount': 30000}, RULES)
    assert result['decision'] == 'decline'

def test_multiple_reasons_are_returned():
    result = decide({**BASE, 'employment_status': 'casual', 'loan_amount': 30000}, RULES)
    assert len(result['reasons']) >= 2

def test_config_change_changes_decision():
    app = {**BASE, **dict(monthly_income=4000, monthly_expenses=1500,
                          existing_debt_repayments=800, loan_amount=20000)}
    assert decide(app, RULES)['decision'] == 'refer'
    relaxed = copy.deepcopy(RULES)
    relaxed['refer']['dti_above'] = 0.45
    assert decide(app, relaxed)['decision'] == 'approve'