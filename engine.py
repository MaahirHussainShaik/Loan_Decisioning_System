import yaml
from pathlib import Path

RULES_PATH = Path(__file__).parent/ 'config' / 'rules.yaml'

def load_rules(path=RULES_PATH):
    with open(path) as f:
        return yaml.safe_load(f)

def monthly_repayment(principal, annual_rate, months):
    r = annual_rate / 12
    if r == 0:
        return principal / months
    return principal * r / (1 - (1 + r) ** -months)

def decide(app, rules):
    lim, pricing = rules['loan_limits'], rules['pricing']
    dec, ref = rules['decline'], rules['refer']
    declines, refers = [], []

    amount, term = app['loan_amount'], app['term_months']
    income = app['monthly_income']
    repayment = monthly_repayment(amount, pricing['annual_rate'], term)
    stressed = monthly_repayment(amount, pricing['annual_rate'] + pricing['stress_buffer'], term)
    dti = (app['existing_debt_repayments'] + repayment) / income
    surplus = income - app['monthly_expenses'] - app['existing_debt_repayments'] - stressed

    # Hard decline rules
    if not lim['min_amount'] <= amount <= lim['max_amount']:
        declines.append('Loan amount is outside product limits')
    if not lim['min_term_months'] <= term <= lim['max_term_months']:
        declines.append('Loan term is outside product limits')
    if app['employment_status'] in dec['employment']:
        declines.append('Employment status is not eligible')
    if dti > dec['max_dti']:
        declines.append('Debt-to-income ratio exceeds the maximum')
    if surplus < dec['min_surplus']:
        declines.append('Insufficient surplus after stressed repayment')

    # Caution rules that send the application to a human
    if dti > ref['dti_above']:
        refers.append('Debt-to-income ratio is in the review zone')
    if surplus < ref['surplus_below']:
        refers.append('Monthly surplus is thin')
    if app['employment_status'] in ref['employment']:
        refers.append('Employment type needs manual verification')
    if amount > ref['amount_above']:
        refers.append('Loan amount needs assessor sign-off')

    if declines:
        decision, reasons = 'decline', declines
    elif refers:
        decision, reasons = 'refer', refers
    else:
        decision, reasons = 'approve', ['Meets all policy criteria']

    return {
        'decision': decision,
        'reasons': reasons,
        'metrics': {
            'repayment': round(repayment, 2),
            'dti': round(dti, 4),
            'surplus': round(surplus, 2),
        },
        'rules_version': rules['version'],
    }