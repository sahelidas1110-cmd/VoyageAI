
import httpx
import os
import streamlit as st

API_BASE_URL = os.getenv(
    "VOYAGEAI_API_URL",
    "http://localhost:8000/api/v1",
)

st.set_page_config(
    page_title="VoyageAI",
    page_icon="✈️",
    layout="wide",
)

st.title("✈️ VoyageAI")
st.subheader("Your AI-powered travel planning assistant")

st.write(
    "Plan personalized journeys with the help of "
    "collaborative AI agents."
)

st.divider()

st.header("Backend Connection")

try:
    response = httpx.get(
        f"{API_BASE_URL}/health",
        timeout=5.0,
    )
    response.raise_for_status()

    health_data = response.json()

    if health_data["status"] == "healthy":
        st.success("Connected to VoyageAI API successfully!")
        st.write(f"Application: {health_data['application']}")
    else:
        st.warning("API is responding but not healthy.")

except httpx.HTTPError as exc:
    st.error("Unable to connect to the VoyageAI API.")
    st.caption(f"Connection details: {exc}")
    st.info("Make sure the FastAPI backend is running.")
