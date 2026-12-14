from fastapi import FastAPI
from pydantic import BaseModel, Field
from engine import decide, load_rules
import db
from typing import Literal

app = FastAPI(title='Mini Decision Engine')
db.init_db()

class Application(BaseModel):
    applicant_name: str
    email: str
    monthly_income: float = Field(gt=0)
    monthly_expenses: float = Field(ge=0)
    existing_debt_repayments: float = Field(ge=0, default=0)
    loan_amount: float = Field(gt=0)
    term_months: int = Field(gt=0)
    employment_status: Literal['full_time', 'part_time', 'casual', 'self_employed', 'unemployed']

@app.post('/decision')
def decision(application: Application):
    data = application.model_dump()
    result = decide(data, load_rules())   # reloaded each request so config edits apply live
    app_id = db.save(data, result)
    return {'application_id': app_id, 'applicant_name': data['applicant_name'],
            'email': data['email'], **result}

@app.get('/')
def health():
    return {'status':'ok'}