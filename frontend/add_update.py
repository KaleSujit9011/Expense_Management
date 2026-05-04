import streamlit as st
import datetime
import requests

API_URL = "http://localhost:8000"

def add_update_tab():
    st.title("Add / Update Daily Expenses")

    selected_date = st.date_input(
        "Enter Date:",
        datetime.date(2024, 8, 1),
        key="start_date_add_update",
    ).strftime("%Y-%m-%d")

    # Fetch existing expenses
    response = requests.get(f"{API_URL}/expenses/{selected_date}")
    existing_expenses = []

    if response.status_code == 200 and response.text.strip():
        try:
            existing_expenses = response.json()  # Directly assign the list
        except ValueError:
            st.error("Response could not be decoded as JSON.")
    else:
        st.warning("No existing expenses found for this date.")

    # Fetch categories from backend (assuming response is a list)
    categories_response = requests.get(f"{API_URL}/categories")
    category_options = {}
    if categories_response.status_code == 200:
        try:
            categories_data = categories_response.json()  # Directly assign the list
            category_options = {cat["name"]: cat["category_id"] for cat in categories_data}
        except ValueError:
            st.error("Failed to decode categories response.")
    else:
        st.error("Failed to load categories from backend.")

    with st.form(key="expense_form"):
        st.markdown("### Enter Expenses")

        if existing_expenses:
            st.markdown("#### Existing Expenses")
            for exp in existing_expenses:
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.write(f"₹ {exp['amount']}")
                with col2:
                    st.write(exp.get('category', 'Unknown'))
                with col3:
                    st.write(exp.get('description', exp.get('notes', '')))

        expenses = []
        st.markdown("#### Add New Expenses")

        for i in range(2):
            col1, col2, col3 = st.columns(3)
            with col1:
                amount_input = st.number_input(
                    label="Amount",
                    min_value=0.0,
                    step=10.0,
                    value=0.0,
                    key=f"amount_{i}",
                    label_visibility="collapsed"
                )
            with col2:
                if category_options:
                    category_input = st.selectbox(
                        label="Category",
                        options=list(category_options.keys()),
                        key=f"category_{i}",
                        label_visibility="collapsed"
                    )
                    category_id = category_options[category_input]
                else:
                    st.error("Categories not loaded.")
                    category_id = None
            with col3:
                notes_input = st.text_input(
                    label="Notes",
                    value="",
                    key=f"notes_{i}",
                    label_visibility="collapsed"
                )

            if amount_input > 0.0 and category_id is not None:
                expenses.append({
                    "amount": amount_input,
                    "category_id": category_id,
                    "notes": notes_input
                })

        submit_button = st.form_submit_button("Submit")

        if submit_button:
            if not expenses:
                st.warning("⚠ Please enter at least one valid expense.")
                return

            try:
                # if submit_button:
                #     st.write(f"Payload: {expenses}")  # Debug: Show what's sent
                update_response = requests.post(f"{API_URL}/expenses/{selected_date}", json=expenses)
                if update_response.status_code == 200:
                    st.success("Expenses updated successfully.")
                    st.rerun()
                elif update_response.status_code == 422:
                    st.error(f"Validation error: {update_response.json()}")
                else:
                    st.error(f"Failed to update expenses. Status: {update_response.status_code}")
            except Exception as e:
                st.error(f"Network error: {e}")