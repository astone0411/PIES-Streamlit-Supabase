import os
import streamlit as st
import psycopg
import pandas as pd

# ---------------------------
# Page config
# ---------------------------
st.set_page_config(page_title="People Database", layout="centered")
st.title("👤 People Database")

# ---------------------------
# Database connection helper
# ---------------------------
@st.cache_resource
def get_connection():
    return psycopg.connect(
        host="aws-1-us-west-1.pooler.supabase.com",
        port=6543,
        dbname="postgres",
        user="postgres.xovmkkshwlluphengwtx",
        password=os.environ["SUPABASE_DB_PASSWORD"],
        sslmode="require",
    )

# ---------------------------
# Insert function
# ---------------------------
def insert_person(first, last, age, sex):
    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute(
            """
            insert into people (first_name, last_name, age, sex)
            values (%s, %s, %s, %s);
            """,
            (first, last, age, sex),
        )
        conn.commit()

# ---------------------------
# Fetch function
# ---------------------------
def fetch_people():
    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute(
            "select id, first_name, last_name, age, sex from people order by id desc;"
        )
        rows = cur.fetchall()

    return pd.DataFrame(
        rows, columns=["id", "first_name", "last_name", "age", "sex"]
    )

# ---------------------------
# Form to add a person
# ---------------------------
st.subheader("➕ Add a New Person")

with st.form("add_person_form", clear_on_submit=True):
    col1, col2 = st.columns(2)

    with col1:
        first_name = st.text_input("First name")
        age = st.number_input("Age", min_value=0, max_value=120, step=1)

    with col2:
        last_name = st.text_input("Last name")
        sex = st.selectbox("Sex", ["F", "M", "Other"])

    submitted = st.form_submit_button("Add person")

    if submitted:
        if not first_name or not last_name:
            st.error("First and last name are required.")
        else:
            insert_person(first_name, last_name, age, sex)
            st.success("✅ Person added!")
            st.rerun()  # refresh table immediately

# ---------------------------
# Display table
# ---------------------------
st.subheader("📋 People in Database")

df = fetch_people()

if df.empty:
    st.info("No people in the database yet.")
else:
    st.dataframe(df, use_container_width=True)