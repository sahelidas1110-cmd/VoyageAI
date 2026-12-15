
import httpx
import streamlit as st

from api_client import (
    get_travel_requests,
    get_workflow_executions,
    resume_workflow,
    start_workflow,
)

st.set_page_config(
    page_title="My Trips | VoyageAI",
    page_icon="✈️",
    layout="wide",
)

st.title("My Trips")
st.write("View and manage your saved travel requests.")

st.divider()

# Single-selection Enum fields.
single_enum_fields = {
    "travel_pace": [
        "relaxed",
        "moderate",
        "fast",
    ],
    "budget_preference": [
        "low",
        "moderate",
        "luxury",
    ],
    "accommodation_budget": [
        "budget",
        "mid_range",
        "premium",
        "luxury",
    ],
    "date_flexibility": [
        "fixed",
        "flexible_within_3_days",
        "flexible_within_7_days",
        "very_flexible",
    ],
}

# Multiple-selection Enum fields.
multiple_enum_fields = {
    "accommodation_preferences": [
        "hotel",
        "hostel",
        "resort",
        "apartment",
        "guesthouse",
        "homestay",
        "villa",
        "no_overnight_stay",
    ],
    "dietary_preferences": [
        "vegetarian",
        "vegan",
        "jain",
        "halal",
        "kosher",
        "gluten_free",
        "dairy_free",
        "no_preference",
    ],
    "transportation_preferences": [
        "flight",
        "train",
        "bus",
        "car_rental",
        "private_transfer",
        "public_transport",
        "taxi",
        "walking",
        "cycling",
    ],
    "travel_purpose": [
        "leisure",
        "business",
        "honeymoon",
        "family_vacation",
        "adventure",
        "cultural_exploration",
        "religious",
        "wellness",
        "solo_travel",
    ],
    "travel_companions": [
        "solo",
        "partner",
        "family",
        "friends",
        "colleagues",
        "group",
    ],
    "accessibility_requirements": [
        "wheelchair_access",
        "mobility_assistance",
        "step_free_access",
        "accessible_bathroom",
        "visual_assistance",
        "hearing_assistance",
    ],
}

# Store workflow execution IDs across Streamlit reruns.
if "trip_workflows" not in st.session_state:
    st.session_state.trip_workflows = {}


if st.button("Refresh Trips"):
    st.rerun()


try:
    trips = get_travel_requests()

    if not trips:
        st.info("You haven't created any travel requests yet.")

    else:
        st.success(f"Found {len(trips)} saved travel request(s).")

        for trip in trips:
            request_id = trip["id"]
            destinations = trip.get("destinations", [])

            destination_names = [
                f"{destination['country']}: "
                f"{', '.join(destination.get('locations', []))}"
                for destination in destinations
            ]

            with st.expander(
                f"Trip #{request_id} — "
                f"{', '.join(destination_names)}"
            ):

                # Trip overview
                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Duration",
                    f"{trip['trip_duration_days']} days",
                )

                col2.metric(
                    "Adults",
                    trip["number_of_adults"],
                )

                col3.metric(
                    "Children",
                    trip["number_of_children"],
                )

                # Travel dates
                st.write("**Travel dates**")
                st.write(
                    f"{trip.get('start_date')} to "
                    f"{trip.get('end_date')}"
                )

                # Destinations
                st.write("**Destinations**")

                for destination in destinations:
                    st.write(
                        f"- {destination['country']}: "
                        f"{', '.join(destination.get('locations', []))}"
                    )

                st.divider()

                # Travel preferences
                st.write("**Travel preferences**")

                col1, col2 = st.columns(2)

                with col1:
                    st.write(
                        f"**Budget:** "
                        f"{trip.get('total_budget') or 'Not specified'} "
                        f"{trip.get('currency') or ''}"
                    )

                    st.write(
                        f"**Budget preference:** "
                        f"{trip.get('budget_preference') or 'Not specified'}"
                    )

                    st.write(
                        f"**Travel pace:** "
                        f"{trip.get('travel_pace') or 'Not specified'}"
                    )

                    st.write(
                        f"**Travel purpose:** "
                        f"{', '.join(trip.get('travel_purpose') or []) or 'Not specified'}"
                    )

                with col2:
                    st.write(
                        f"**Interests:** "
                        f"{', '.join(trip.get('interests') or []) or 'Not specified'}"
                    )

                    st.write(
                        f"**Accommodation:** "
                        f"{', '.join(trip.get('accommodation_preferences') or []) or 'Not specified'}"
                    )

                    st.write(
                        f"**Dietary preferences:** "
                        f"{', '.join(trip.get('dietary_preferences') or []) or 'Not specified'}"
                    )

                    st.write(
                        f"**Transportation:** "
                        f"{', '.join(trip.get('transportation_preferences') or []) or 'Not specified'}"
                    )

                st.caption(
                    f"Created at: {trip.get('created_at')}"
                )

                st.divider()

                # Start AI workflow
                if st.button(
                    "Plan This Trip",
                    key=f"plan_trip_{request_id}",
                    type="primary",
                ):
                    try:
                        with st.spinner(
                            "VoyageAI agents are planning your trip..."
                        ):
                            workflow = start_workflow(request_id)

                        execution_id = workflow["id"]

                        st.session_state.trip_workflows[request_id] = (
                            execution_id
                        )

                        st.success("Travel planning workflow started!")

                        st.rerun()

                    except httpx.HTTPError as exc:
                        st.error(
                            "Unable to start the travel planning workflow."
                        )
                        st.caption(f"API error: {exc}")

                # Retrieve workflow execution history from the backend
                try:
                    executions = get_workflow_executions(request_id)

                    if executions:
                        # Executions are ordered newest first by the backend.
                        execution_id = executions[0]["id"]

                        # Keep the latest execution in session state as well.
                        st.session_state.trip_workflows[request_id] = execution_id
                    else:
                        execution_id = None

                except httpx.HTTPError as exc:
                    st.error("Unable to retrieve workflow execution history.")
                    st.caption(f"API error: {exc}")

                    execution_id = st.session_state.trip_workflows.get(request_id)

                if execution_id is not None:
                    st.divider()

                    st.subheader("Travel Planning Progress")

                    st.write(
                        f"Workflow Execution ID: {execution_id}"
                    )

                    # Retrieve the latest workflow state
                    try:
                        from api_client import get_workflow_result

                        result = get_workflow_result(
                            request_id,
                            execution_id,
                        )

                        workflow_status = result.get("workflow_status")

                        st.write(
                            f"Workflow Status: {workflow_status}"
                        )

                        if workflow_status == "awaiting_user":
                            
                            questions = result.get("clarification_questions", [])

                            st.warning(
                                "VoyageAI needs additional information "
                                "before continuing."
                            )

                            if not questions:
                                st.info("The Supervisor has not provided any clarification questions.")
                            else:
                                st.caption("Clarification requested by the Supervisor Agent:")

                                has_travel_requirement_questions = any(
                                    isinstance(item, dict)
                                    and item.get("field") != "requested_changes"
                                    for item in questions
                                )

                                field_labels = {
                                    "departure_location": "Departure location",
                                    "return_location": "Return location",
                                    "start_date": "Travel start date (YYYY-MM-DD)",
                                    "end_date": "Travel end date (YYYY-MM-DD)",
                                    "travel_purpose": "Travel purpose",
                                    "travel_pace": "Travel pace",
                                    "budget_preference": "Budget preference",
                                    "total_budget": "Total budget",
                                    "currency": "Currency (e.g. INR, USD, EUR)",
                                    "date_flexibility": "Date flexibility",
                                    "accommodation_budget": "Accommodation budget",
                                    "accommodation_preferences": "Accommodation preferences",
                                    "dietary_preferences": "Dietary preferences",
                                    "transportation_preferences": "Transportation preferences",
                                    "additional_preferences": "Additional preferences",
                                    "interests": "Travel interests",
                                    "travel_companions": "Travel companions",
                                    "accessibility_requirements": "Accessibility requirements",
                                    "requested_changes": "Requested changes",
                                }

                                with st.form(
                                    key=f"clarification_form_{request_id}_{execution_id}"
                                ):
                                    user_response = {}

                                    for index, item in enumerate(questions):
                                        # Support structured questions and older string questions.
                                        if isinstance(item, dict):
                                            field = item["field"]
                                            question_text = item["question"]
                                        else:
                                            field = f"clarification_{index}"
                                            question_text = item

                                        # Modification feedback must be submitted separately
                                        # from travel requirement updates.
                                        if (
                                            field == "requested_changes"
                                            and has_travel_requirement_questions
                                        ):
                                            continue

                                        label = field_labels.get(
                                            field,
                                            field.replace("_", " ").capitalize(),
                                        )

                                        st.write(f"**{question_text}**")

                                        if field == "requested_changes":
                                            answer = st.text_area(
                                                label,
                                                key=f"answer_{request_id}_{execution_id}_{index}_{field}",
                                            )

                                        elif field == "total_budget":
                                            answer = st.number_input(
                                                label,
                                                min_value=0.01,
                                                step=1000.0,
                                                key=f"answer_{request_id}_{execution_id}_{index}_{field}",
                                            )

                                        elif field in single_enum_fields:
                                            answer = st.selectbox(
                                                label,
                                                options=[""] + single_enum_fields[field],
                                                format_func=lambda value: (
                                                    "Select an option"
                                                    if not value
                                                    else value.replace("_", " ").title()
                                                ),
                                                key=f"answer_{request_id}_{execution_id}_{index}_{field}",
                                            )      

                                        elif field in multiple_enum_fields:
                                            answer = st.multiselect(
                                                label,
                                                options=multiple_enum_fields[field],
                                                format_func=lambda value: (
                                                    "No overnight accommodation required"
                                                    if value == "no_overnight_stay"
                                                    else value.replace("_", " ").title()
                                                ),
                                                key=f"answer_{request_id}_{execution_id}_{index}_{field}",
                                            )

                                        elif field in {
                                            "interests",
                                            "additional_preferences",
                                        }:
                                            answer = st.text_input(
                                                f"{label} (comma-separated)",
                                                key=f"answer_{request_id}_{execution_id}_{index}_{field}",
                                            )

                                        else:
                                            answer = st.text_input(
                                                label,
                                                key=f"answer_{request_id}_{execution_id}_{index}_{field}",
                                            )

                                        user_response[field] = answer

                                    submitted = st.form_submit_button(
                                        "Submit Answers & Continue Planning",
                                        type="primary",
                                    )


                                if submitted:
                                    accommodation_answer = user_response.get(
                                        "accommodation_preferences", []
                                    )

                                    if (
                                        "no_overnight_stay" in accommodation_answer
                                        and len(accommodation_answer) > 1
                                    ):
                                        st.error(
                                            "Select either 'No overnight accommodation required' "
                                            "or an accommodation type, not both."
                                        )

                                    else:
                                        empty_fields = [
                                            field
                                            for field, answer in user_response.items()
                                            if field not in multiple_enum_fields and not answer
                                        ]

                                        if empty_fields:
                                            st.error("Please answer all clarification questions.")

                                        else:
                                            # Convert comma-separated values into lists.
                                            list_fields = {
                                                "interests",
                                                "additional_preferences",
                                            }

                                            for field in list_fields:
                                                if field in user_response:
                                                    user_response[field] = [
                                                        value.strip()
                                                        for value in user_response[field].split(",")
                                                        if value.strip()
                                                    ]

                                            try:
                                                with st.spinner("Resuming VoyageAI agents..."):
                                                    user_response = {
                                                        field: answer
                                                        for field, answer in user_response.items()
                                                        if field not in multiple_enum_fields or answer
                                                    }

                                                    resumed_workflow = resume_workflow(
                                                        request_id=request_id,
                                                        execution_id=execution_id,
                                                        user_response=user_response,
                                                    )

                                                st.success("Your answers were submitted successfully!")

                                                st.write(
                                                    "Updated workflow status: "
                                                    f"{resumed_workflow['status']}"
                                                )

                                                st.rerun()

                                            except httpx.HTTPError as exc:
                                                st.error("Unable to resume the workflow.")
                                                st.caption(f"API error: {exc}")

                                                if isinstance(exc, httpx.HTTPStatusError):
                                                    st.code(exc.response.text)


                        elif workflow_status == "completed":
                            st.success(
                                "Travel planning workflow completed!"
                            )

                        elif workflow_status == "failed":
                            st.error(
                                "The travel planning workflow failed."
                            )

                        elif workflow_status == "awaiting_approval":
                            st.info(
                                "The workflow is waiting for your approval."
                            )

                        else:
                            st.info(
                                "Your travel planning workflow is in progress."
                            )

                    except httpx.HTTPError as exc:
                        st.error(
                            "Unable to retrieve workflow progress."
                        )
                        st.caption(f"API error: {exc}")


except httpx.HTTPError as exc:
    st.error("Unable to retrieve your saved trips.")
    st.caption(f"API error: {exc}")
