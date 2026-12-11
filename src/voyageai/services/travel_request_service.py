from sqlalchemy.orm import Session

from voyageai.database.models import (
    TravelDestinationModel,
    TravelRequestModel,
)
from voyageai.database.repository import (
    create_travel_request as create_travel_request_record,
)
from voyageai.database.repository import (
    delete_travel_request,
    get_travel_request_by_id,
    update_travel_request,
)
from voyageai.schemas.travel import TravelRequest


def create_travel_request_service(
    db: Session,
    travel_request: TravelRequest,
) -> TravelRequestModel:
    """Create and persist a travel request with its destinations."""
    db_travel_request = TravelRequestModel(
        start_date=travel_request.start_date,
        end_date=travel_request.end_date,
        trip_duration_days=travel_request.trip_duration_days,
        number_of_adults=travel_request.number_of_adults,
        number_of_children=travel_request.number_of_children,
        number_of_infants=travel_request.number_of_infants,
        total_budget=travel_request.total_budget,
        currency=travel_request.currency,
        interests=travel_request.interests,
        departure_location=travel_request.departure_location,
        return_location=travel_request.return_location,
        additional_preferences=travel_request.additional_preferences,
        travel_pace=(
            travel_request.travel_pace.value if travel_request.travel_pace else None
        ),
        budget_preference=(
            travel_request.budget_preference.value
            if travel_request.budget_preference
            else None
        ),
        accommodation_budget=(
            travel_request.accommodation_budget.value
            if travel_request.accommodation_budget
            else None
        ),
        date_flexibility=travel_request.date_flexibility.value,
        accommodation_preferences=[
            item.value for item in travel_request.accommodation_preferences
        ],
        dietary_preferences=[item.value for item in travel_request.dietary_preferences],
        transportation_preferences=[
            item.value for item in travel_request.transportation_preferences
        ],
        travel_purpose=[item.value for item in travel_request.travel_purpose],
        travel_companions=[item.value for item in travel_request.travel_companions],
        accessibility_requirements=[
            item.value for item in travel_request.accessibility_requirements
        ],
        destinations=[
            TravelDestinationModel(
                country=destination.country,
                locations=destination.locations,
            )
            for destination in travel_request.destinations
        ],
    )
    return create_travel_request_record(db, db_travel_request)


def get_travel_request_service(
    db: Session,
    request_id: int,
) -> TravelRequestModel | None:
    """Retrieve a travel request by its ID."""
    return get_travel_request_by_id(db, request_id)


def update_travel_request_service(
    db: Session,
    request_id: int,
    update_data: dict[str, object],
) -> TravelRequestModel | None:
    """Update an existing travel request."""
    return update_travel_request(db, request_id, update_data)


def delete_travel_request_service(
    db: Session,
    request_id: int,
) -> bool:
    """Delete a travel request by its ID."""
    return delete_travel_request(db, request_id)
