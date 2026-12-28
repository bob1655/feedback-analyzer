import pandas as pd
import requests
import streamlit as st

API = "http://localhost:8000"
st.set_page_config(page_title="Feedback Analyzer", layout="wide")
st.title("AI Customer Feedback Analyzer")

try:
    file = st.file_uploader("Upload a CSV with a 'feedback' column", type="csv")
    if file and st.button("Analyse"):
        with st.spinner("Analysing, this can take a few minutes..."):
            r = requests.post(f"{API}/analyze", files={"file": (file.name, file.getvalue())}, timeout=3600)
        if r.ok:
            body = r.json()
            st.success(f"{body['saved']} saved, {len(body['failed'])} failed")
            if body["failed"]:
                st.write(body["failed"][:3])
        else:
            st.error(r.text)

    response = requests.get(f"{API}/results", timeout=30)
    response.raise_for_status()
    df = pd.DataFrame(response.json())
except requests.RequestException as error:
    st.error(f"Cannot reach the API. Is it running? ({error})")
    st.stop()

if df.empty:
    st.info("No results yet.")
    st.stop()

a, b, c = st.columns(3)
a.metric("Messages", len(df))
b.metric("Negative", int((df.sentiment == "negative").sum()))
c.metric("High priority", int((df.priority == "high").sum()))

left, right = st.columns(2)
left.subheader("Recurring issues")
left.bar_chart(df[df.category != "none"].category.value_counts())
right.subheader("Sentiment")
right.bar_chart(df.sentiment.value_counts())

st.subheader("Feedback per day")
days = pd.to_datetime(df.created_at, utc=True).dt.date
st.bar_chart(df.groupby([days, "sentiment"]).size().unstack(fill_value=0))

st.subheader("All results")
chosen = st.multiselect("Priority", ["high", "medium", "low"], default=["high", "medium", "low"])
st.dataframe(df[df.priority.isin(chosen)], hide_index=True)
