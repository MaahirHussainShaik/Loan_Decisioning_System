import json
import sqlite3

import pandas as pd
import streamlit as st

from db import DB_PATH

st.set_page_config(page_title='Lending Decisions', layout='wide')
st.title('Lending Decisions Dashboard')
st.caption('Synthetic demo data. Not a real credit product.')


@st.cache_data(ttl=5)
def load_data():
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql(
        'SELECT a.id, a.created_at, a.applicant_name, a.monthly_income, a.loan_amount, '
        'a.term_months, a.employment_status, d.decision, d.reasons, d.dti, d.surplus, '
        'd.repayment, d.rules_version '
        'FROM applications a JOIN decisions d ON d.application_id = a.id', conn)
    conn.close()
    return df


if st.button('Refresh'):
    st.cache_data.clear()

df = load_data()
if df.empty:
    st.info('No applications yet. Run seed_data.py or submit one through the API.')
    st.stop()

approval_rate = (df['decision'] == 'approve').mean()
c1, c2, c3, c4 = st.columns(4)
c1.metric('Applications', len(df))
c2.metric('Approval rate', f'{approval_rate:.0%}')
c3.metric('Referred', int((df['decision'] == 'refer').sum()))
c4.metric('Declined', int((df['decision'] == 'decline').sum()))

left, right = st.columns(2)
with left:
    st.subheader('Decisions')
    st.bar_chart(df['decision'].value_counts())
with right:
    st.subheader('Approval rate by employment status')
    by_emp = df.groupby('employment_status')['decision'].apply(lambda s: (s == 'approve').mean())
    st.bar_chart(by_emp)

st.subheader('Top reasons for decline or referral')
reasons = df[df['decision'] != 'approve']['reasons'].apply(json.loads).explode()
st.bar_chart(reasons.value_counts())

st.subheader('Recent applications')
st.dataframe(df.sort_values('id', ascending=False).head(25), use_container_width=True)