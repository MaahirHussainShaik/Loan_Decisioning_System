# Mini Loan Origination and Decisioning System

An end-to-end demo of a digital lending workflow: online application, automated workflow, configurable rules-based decision (approve / decline / refer), audit storage, notifications and a reporting dashboard.

> 🎥 **[Watch the 4-minute walkthrough](https://www.loom.com/share/4d20582eccc04018aaa98f3391a56c5c)** covering the lending policy, architecture, n8n workflow and dashboard.
## 1. Lending Policy

### 1.1 Purpose and scope
This policy defines how the system assesses unsecured personal loan applications from individual applicants. Its goals are to:

- make fast, consistent and explainable decisions
- send borderline or higher-risk cases to a human assessor
- keep every threshold in configuration (`config/rules.yaml`) so policy can change without code changes

### 1.2 Product assumptions

| Item | Value |
|------|-------|
| Product | Unsecured personal loan |
| Loan amount | $1,000 to $50,000 |
| Term | 6 to 60 months |
| Interest rate | 14% p.a., fixed (single rate for simplicity) |
| Repayments | Monthly, amortising (principal and interest) |
| Applicants | Individuals, single applicant |

### 1.3 Application data collected

| Field | Description |
|-------|-------------|
| applicant_name, email | Contact details for notifications |
| monthly_income | Net (after-tax) monthly income |
| monthly_expenses | Living expenses per month, excluding existing debt repayments |
| existing_debt_repayments | Total monthly repayments on existing debts |
| loan_amount | Amount requested |
| term_months | Requested term in months |
| employment_status | full_time, part_time, casual, self_employed or unemployed |

### 1.4 Calculated measures

- **Monthly repayment:** P x r / (1 - (1 + r)^-n), where P is the loan amount, r is the monthly rate (annual rate / 12) and n is the term in months.
- **Debt-to-income ratio (DTI):** (existing debt repayments + new repayment) / monthly income.
- **Surplus:** monthly income - monthly expenses - existing debt repayments - stressed repayment.
- **Stressed repayment:** the repayment recalculated at the product rate plus a 3% buffer (17% p.a.). This tests whether the applicant could still afford the loan if rates rose.

### 1.5 Decision rules

Rules are evaluated in this order: **decline rules first, then refer rules, otherwise approve.**

**Decline** (any one is enough):

| # | Rule | Threshold |
|---|------|-----------|
| D1 | Loan amount outside product limits | Below $1,000 or above $50,000 |
| D2 | Term outside product limits | Below 6 or above 60 months |
| D3 | Ineligible employment status | unemployed |
| D4 | DTI too high | Above 50% |
| D5 | Insufficient surplus | Below $0 |

**Refer to assessor** (only if no decline rule fired):

| # | Rule | Threshold |
|---|------|-----------|
| R1 | DTI in review zone | Above 35% (up to 50%) |
| R2 | Thin surplus | Below $300 |
| R3 | Employment needs verification | casual or self_employed |
| R4 | Large loan | Above $25,000 |

**Approve:** no decline or refer rule fired.

### 1.6 Outputs of every decision
Each decision returns and stores:

- the decision (approve, decline or refer)
- all reasons that applied (not just the first)
- repayment, DTI and surplus
- the **rules version**, so any past decision can be traced back to the policy that made it

### 1.7 Customer communication principles
- Approve: confirm the outcome and next steps.
- Decline: use polite, plain language and do not expose internal thresholds.
- Refer: tell the applicant their application is under review, and send the assessor the full reasons and metrics.

### 1.8 Assumptions and limitations
- Income and expenses are self-declared and not verified.
- No credit bureau, identity, fraud or open banking checks.
- A single interest rate is used, with no risk-based pricing.
- Thresholds are illustrative, not calibrated on real data.
- A real NZ lender would also need to meet its responsible lending obligations under the Credit Contracts and Consumer Finance Act (CCCFA). This demo only approximates the affordability idea.

### 1.9 Policy changes
To change policy, edit `config/rules.yaml` and increment `version`. The API reloads the file on every request, so changes apply immediately, and each stored decision records the version used.

## 2. Architecture

Applicants complete an n8n form. n8n maps the fields and posts JSON to a FastAPI service, which runs a configurable rules engine, stores the application and decision in SQLite, and returns the result. n8n then branches on the decision to send emails (and an assessor alert for referrals). A Streamlit dashboard reads the database.

| Component | Tool | Purpose |
|-----------|------|---------|
| Intake and workflow | n8n (Docker) | Form, routing, notifications |
| Decision API | FastAPI, Pydantic | Validation and decision endpoint |
| Rules engine | Python, YAML | Configurable approve / decline / refer logic |
| Storage | SQLite | Applications and decisions, with audit data |
| Reporting | Streamlit, pandas | Approval rates and referral reasons |
| Testing | pytest | Unit and API tests |
## 3. How to run
```
git clone <your-repo-url>
cd Loan_Decisioning_System
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
pytest
python seed_data.py             # optional: 100 synthetic applications
uvicorn main:app --reload --host 0.0.0.0
streamlit run dashboard.py      # in a second terminal
```
**n8n:**
```
docker run -it --rm --name n8n -p 5678:5678 -v n8n_data:/home/node/.n8n docker.n8n.io/n8nio/n8n
```
Open http://localhost:5678, import `workflows/loan_decisioning.json`, and add your own email (SMTP) credentials. I used Mailtrap's sandbox. The HTTP Request node calls `http://host.docker.internal:8000/decision`.


## 4. Test scenarios
Run `pytest`. All tests pass. Key scenarios:

| Scenario | Expected | Result |
|----------|----------|--------|
| Clean application | Approve | Pass |
| Unemployed | Decline | Pass |
| Casual worker, otherwise strong | Refer | Pass |
| High DTI | Decline | Pass |
| Borderline DTI | Refer | Pass |
| Loan above product maximum | Decline | Pass |
| Large loan, strong income | Refer | Pass |
| Negative surplus | Decline | Pass |
| Thin surplus | Refer | Pass |
| Term too short | Decline | Pass |
| Invalid input via API | 422 rejected | Pass |
| Config change flips a decision | Different outcome | Pass |

## 5. Process map

### Before: manual process
```mermaid
flowchart LR
  A[Customer emails or phones] --> B[Staff re-key details into spreadsheet]
  B --> C[Manual affordability calculation]
  C --> D[Manager reviews every case]
  D --> E[Decision letter written by hand]
```

### After: automated process
```mermaid
flowchart LR
  A[Applicant submits online form] --> B[n8n workflow]
  B --> C[Map and validate fields]
  C --> D[FastAPI /decision]
  D --> E[Rules engine<br/>config/rules.yaml]
  E --> F[(SQLite audit store)]
  E --> G{Decision}
  G -->|Approve| H[Approval email]
  G -->|Decline| I[Decline email]
  G -->|Refer| J[Applicant email and assessor alert]
  F --> K[Streamlit dashboard]
```

### Pain points addressed
| Pain point | How the system addresses it |
|------------|-----------------------------|
| Slow turnaround | Decision in seconds, 24/7 intake |
| Inconsistent decisions | Same rules applied to every application |
| Data entry errors | Validated form feeds the API directly |
| No audit trail | Every decision stored with reasons and rules version |
| Assessor time wasted | Only referred cases reach a human |

## 6. Screenshots

### n8n Workflow & Execution

**End-to-end n8n workflow** — Form trigger, field mapping, FastAPI `/decision` HTTP request (with error branch), decision switch, and Mailtrap email branches.
![n8n workflow](n8n_workflow.png)

**Approved execution path** — Live execution trace showing green checkmarks along the `approve` branch from form submission through email dispatch.
![n8n workflow greenlight path for approve](n8n_workflow_approve.png)

### Automated Email Notifications (Mailtrap)

**Approval notification** — Sent to the applicant with their reference ID and estimated monthly repayment.
![Approval email](email_approve.png)

**Decline notification** — Polite, plain-language decline sent to the applicant without exposing internal policy thresholds.
![Decline email](email_decline.png)

**Referral notification** — Automated email dispatched on the `refer` branch (note: Mailtrap's free sandbox rate/plan limit capped the parallel second email during testing, though both applicant and assessor email nodes are wired in the workflow).
![Referral email](email_refer.png)

### Streamlit Reporting Dashboard

**Overview metrics & employment breakdown** — Summary KPIs (total applications, approval rate, referred %, and declined count) alongside approval rates by employment status.
![Dashboard overview and employment breakdown](dashboard_1.png)

**Decision drivers** — Top reasons triggering decline or referral outcomes across processed applications.
![Dashboard top reasons for decline or referral](dashboard_2.png)

**Audit log** — Recent applications table displaying recorded decisions, calculated metrics, reasons, and policy rules versions.
![Dashboard recent applications table](dashboard_3.png)

## 7. Limitations and next steps
- Self-declared, unverified income and expenses; no bureau, identity, fraud or open banking checks
- Single interest rate and illustrative thresholds, not calibrated on real data
- No authentication on the API; local deployment only
- Next steps: extract income from payslips or bank statements using an AI model (building on my R&D project), API authentication, Docker Compose to start everything with one command, rules versioning