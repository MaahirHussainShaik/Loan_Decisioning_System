import random
from collections import Counter
import db
from engine import decide, load_rules

random.seed(42)
RULES = load_rules()
FIRST = ['Aroha', 'Liam', 'Mei', 'Noah', 'Priya', 'Tane', 'Olivia', 'Wiremu', 'Sofia', 'Jack']
LAST = ['Smith', 'Patel', 'Wong', 'Williams', 'Taylor', 'Kaur', 'Brown', 'Singh', 'Wilson', 'Lee']

def make_application(i):
    income = random.randint(2500, 9000)
    return dict(
        applicant_name=f'{random.choice(FIRST)} {random.choice(LAST)}',
        email=f'applicant{i}@example.com',
        monthly_income=income,
        monthly_expenses=round(income * random.uniform(0.3, 0.8)),
        existing_debt_repayments=0 if random.random() < 0.4 else round(income * random.uniform(0.02, 0.35)),
        loan_amount=random.randrange(2000, 45000, 500),
        term_months=random.choice([12, 24, 36, 48, 60]),
        employment_status=random.choices(
            ['full_time', 'part_time', 'casual', 'self_employed', 'unemployed'],
            weights=[55, 15, 12, 14, 4])[0],
    )

if __name__ == '__main__':
    db.init_db()
    counts = Counter()
    for i in range(100):
        app = make_application(i)
        result = decide(app, RULES)
        db.save(app, result)
        counts[result['decision']] += 1
    print('Seeded 100 synthetic applications:', dict(counts))