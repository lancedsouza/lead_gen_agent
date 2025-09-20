import streamlit as st
import re
import pandas as pd
from lead_agent.agent import get_lead_agent
from storage.csv_storage import save_lead_to_csv
from storage.email import send_email
from storage.call import make_call  # Your function that calls Twilio or other service

st.set_page_config(page_title="Lead Generation Agent", layout="centered")
st.title("🚀 Lead Generation Assistant (Offline + Outreach)")

agent = get_lead_agent()

# --- Chat Section ---
st.header("💬 Chat with the Agent")

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

user_input = st.text_input("You:", key="user_input")

if user_input:
    st.session_state.chat_history.append(("You", user_input))
    response = agent.invoke({"input": user_input})
    st.session_state.chat_history.append(("Agent", response.content))

    # Extract lead data from response
    name_match = re.search(r"(?i)name[:\s]+(\w+\s?\w+)", response.content)
    email_match = re.search(r"[\w\.-]+@[\w\.-]+", response.content)
    interest_match = re.search(r"(?i)interested in[:\s]+(.+)", response.content)
    phone_match = re.search(r"(?i)(phone|number)[:\s]*([\+\d\s\-()]+)", response.content)

    if name_match and email_match and interest_match:
        name = name_match.group(1)
        email = email_match.group(0)
        interest = interest_match.group(1).strip()
        phone = phone_match.group(2).strip() if phone_match else None

        save_lead_to_csv(name, email, interest)
        st.success("✅ Lead saved!")

        # Send email
        try:
            send_email(
                email,
                "Thanks for your interest!",
                f"Hi {name},\n\nThank you for reaching out about {interest}. We'll be in touch shortly!\n\nBest regards,\nYour Team"
            )
            st.info(f"📧 Email sent to {email}")
        except Exception as e:
            st.warning(f"Failed to send email: {e}")

        # Make call (optional, only if phone number present)
        if phone:
            try:
                script = f"Hello {name}, thank you for your interest in {interest}. We will contact you soon!"
                make_call(phone, script)
                st.info(f"📞 Call initiated to {phone}")
            except Exception as e:
                st.warning(f"Failed to make call: {e}")

for role, message in st.session_state.chat_history:
    st.markdown(f"**{role}:** {message}")

# --- Bulk CSV Upload and Call ---
st.divider()
st.header("📁 Bulk Calling from CSV")

uploaded_file = st.file_uploader("Upload CSV with columns: name, phone, interest", type=["csv"])
script_template = st.text_area(
    "Enter your call script (use {name}, {interest})",
    height=150,
    value="Hello {name}, thank you for your interest in {interest}. We will contact you soon."
)

if uploaded_file and script_template:
    df = pd.read_csv(uploaded_file)
    st.write("✅ Contacts loaded:", df)

    if st.button("📞 Call All Contacts"):
        for idx, row in df.iterrows():
            name = row.get("name", "there")
            phone = row.get("phone")
            interest = row.get("interest", "our services")

            if not phone or pd.isna(phone):
                st.warning(f"Skipping row {idx + 1}: No phone number provided.")
                continue

            try:
                personalized_script = script_template.format(name=name, interest=interest)
                make_call(phone, personalized_script)
                st.success(f"📞 Call initiated to {name} at {phone}")
            except Exception as e:
                st.error(f"❌ Failed to call {name} at {phone}: {e}")
