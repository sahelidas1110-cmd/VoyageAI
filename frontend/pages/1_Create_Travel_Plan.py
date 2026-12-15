
from datetime import date, timedelta

import streamlit as st

from api_client import create_travel_request

st.set_page_config(
    page_title="Create Travel Plan | VoyageAI",
    page_icon="✈️",
    layout="wide",
)

st.title("Create Your Travel Plan")
st.write("Tell us about your upcoming journey.")

st.divider()

with st.form("travel_request_form"):

    st.subheader("Destination")

    country = st.text_input(
        "Country",
        placeholder="e.g. Japan",
    )

    locations = st.text_input(
        "Cities or locations",
        placeholder="e.g. Tokyo, Kyoto, Osaka",
        help="Separate multiple locations with commas.",
    )

    st.divider()

    st.subheader("Travel Dates")

    col1, col2 = st.columns(2)

    with col1:
        start_date = st.date_input(
            "Start date",
            value=None,
        )

    with col2:
        end_date = st.date_input(
            "End date",
            value=None,
        )

    st.divider()

    st.subheader("Travelers")

    col1, col2, col3 = st.columns(3)

    with col1:
        adults = st.number_input(
            "Adults",
            min_value=1,
            max_value=20,
            value=2,
        )

    with col2:
        children = st.number_input(
            "Children",
            min_value=0,
            max_value=20,
            value=0,
        )

    with col3:
        infants = st.number_input(
            "Infants",
            min_value=0,
            max_value=20,
            value=0,
        )

    st.divider()

    st.subheader("Budget Currency")

    currency = st.selectbox(
        "Select your preferred currency",
        options=["INR", "USD", "EUR", "GBP", "JPY", "CHF"],
        index=0,
        help="Currency used to display your estimated travel expenses.",
    )

    total_budget = st.number_input(
        "Total trip budget",
        min_value=0.0,
        value=0.0,
        step=1000.0,
        help="Enter your maximum total trip budget. Leave at 0 if you don't have a fixed budget.",
    )

    submitted = st.form_submit_button(
        "Create Travel Request",
        type="primary",
    )

if submitted:

    if not country.strip():
        st.error("Please enter a destination country.")

    elif start_date and end_date and end_date < start_date:
        st.error("End date cannot be before the start date.")

    else:
        duration = (
            (end_date - start_date).days + 1
            if start_date and end_date
            else 7
        )

        payload = {
            "start_date": start_date.isoformat() if start_date else None,
            "end_date": end_date.isoformat() if end_date else None,
            "trip_duration_days": duration,
            "number_of_adults": adults,
            "number_of_children": children,
            "number_of_infants": infants,
            "currency": currency,
            "total_budget": total_budget if total_budget > 0 else None,
            "destinations": [
                {
                    "country": country.strip(),
                    "locations": [
                        location.strip()
                        for location in locations.split(",")
                        if location.strip()
                    ],
                }
            ],
        }

        try:
            with st.spinner("Saving your travel request..."):
                result = create_travel_request(payload)

            st.success("Travel request created successfully!")

            st.write("Travel Request ID:", result["id"])

        except Exception as exc:
            st.error("Unable to create the travel request.")
            st.caption(str(exc))
