import os
import json
import sqlite3
import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

# Local imports
from local_DBInteract import local_DBInteract
from system_prompt import system_prompt as base_system_prompt

# Load environment variables
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# SQLite Connection
conn = sqlite3.connect('data/database.db')

# Function to load schema from SQLite DB
def load_schema(conn):
    tables = []
    for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"):
        table_name = r[0]
        cols = []
        for row in conn.execute(f"PRAGMA table_info('{table_name}')"):
            cols.append({
                "cid": row[0],
                "name": row[1],
                "type": row[2],
                "notnull": bool(row[3]),
                "default_value": row[4],
                "pk": bool(row[5])
            })
        tables.append({"table": table_name, "columns": cols})

    schema_str = "\n".join(
        f"{t['table']}(" + 
        ", ".join([f"{c['name']} {c['type']}" + (" PRIMARY KEY" if c['pk'] else "") for c in t['columns']]) + 
        ")" for t in tables
    )

    return schema_str

# Use static SCHEMA (optional) or generate from DB
# schema_str = '''...''' # your hardcoded schema here
schema_str = load_schema(conn)

# Combine with system prompt
final_system_prompt = base_system_prompt + "\n\nSQL Schema:\n" + schema_str

# Function to call OpenAI
def get_openai_response(system_prompt, user_prompt, OPENAI_API_KEY):
    try:
        client = OpenAI(api_key=OPENAI_API_KEY)
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ]
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        st.error(f"OpenAI Error: {e}")
        return None

# -------- Streamlit UI --------
st.set_page_config(page_title="SQL Assistant", layout="centered")
st.title("🧠 GPT SQL Assistant")
st.markdown("Ask questions and GPT will query the database for you.")

# --- Session state for resetting ---
if "user_prompt" not in st.session_state:
    st.session_state.user_prompt = ""
if "response" not in st.session_state:
    st.session_state.response = ""
if "query_result" not in st.session_state:
    st.session_state.query_result = None

# --- Input area ---
st.text_area("🔎 Enter your question:", key="user_prompt", height=100)

col1, col2 = st.columns([1, 1])

with col1:
    submit = st.button("🚀 Submit")
with col2:
    reset = st.button("🔁 Reset")

# --- On Submit ---
if submit and st.session_state.user_prompt.strip():
    with st.spinner("Thinking..."):
        st.session_state.response = get_openai_response(
            final_system_prompt,
            st.session_state.user_prompt,
            OPENAI_API_KEY
        )
        if st.session_state.response:
            st.session_state.query_result = local_DBInteract(
                'data/database.db',
                'fetch',
                st.session_state.response
            )

# --- On Reset ---
if reset:
    st.session_state.user_prompt = ""
    st.session_state.response = ""
    st.session_state.query_result = None
    st.experimental_rerun()

# --- Output Display ---
if st.session_state.response:
    st.subheader("🧾 Generated SQL Query / Instruction:")
    st.code(st.session_state.response, language="sql")

if isinstance(st.session_state.query_result, pd.DataFrame):
    if not st.session_state.query_result.empty:
        st.subheader("📊 Query Result:")
        st.dataframe(st.session_state.query_result)
    else:
        st.info("✅ Query executed, but returned no results.")