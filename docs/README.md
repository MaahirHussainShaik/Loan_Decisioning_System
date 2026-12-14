# Mini Loan Origination and Decisioning System

An end-to-end demo of a digital lending workflow: online application, automated workflow, configurable rules-based decision (approve / decline / refer), audit storage, notifications and a reporting dashboard.

> **Disclaimer:** This is a portfolio project using synthetic data only. It is not a real credit product and does not constitute credit advice.

*(Add a screenshot or GIF of the dashboard here once built.)*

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
*(Add the flow diagram and a short description. See Section 1 of your build guide.)*

## 3. How to run
*(Setup commands, how to start the API, n8n, and the dashboard, and how to import the workflow JSON.)*

## 4. Test scenarios
*(Table of scenarios, expected results and actual results.)*

## 5. Process map
*(Before and after diagram, pain points addressed.)*

## 6. Limitations and next steps
*(Summarise 1.8 and add ideas such as AI document extraction, authentication, deployment.)*