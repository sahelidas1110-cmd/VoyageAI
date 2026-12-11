from collections.abc import Mapping

from sqlalchemy.orm import Session

from voyageai.database.models import TravelRequestModel

UPDATABLE_TRAVEL_REQUEST_FIELDS = frozenset(
    {
        "start_date",
        "end_date",
        "trip_duration_days",
        "number_of_adults",
        "number_of_children",
        "number_of_infants",
        "total_budget",
        "currency",
        "interests",
        "travel_pace",
        "budget_preference",
        "accommodation_preferences",
        "dietary_preferences",
        "transportation_preferences",
        "accommodation_budget",
        "travel_purpose",
        "date_flexibility",
        "departure_location",
        "return_location",
        "travel_companions",
        "accessibility_requirements",
        "additional_preferences",
    }
)


def create_travel_request(
    db: Session,
    travel_request: TravelRequestModel,
) -> TravelRequestModel:
    """Create and persist a travel request."""

    db.add(travel_request)
    db.commit()
    db.refresh(travel_request)

    return travel_request


def get_travel_request_by_id(
    db: Session,
    request_id: int,
) -> TravelRequestModel | None:
    """Retrieve a travel request by its database ID."""

    return db.get(TravelRequestModel, request_id)


def get_all_travel_requests(
    db: Session,
    skip: int = 0,
    limit: int = 100,
) -> list[TravelRequestModel]:
    """Retrieve travel requests with pagination."""

    return (
        db.query(TravelRequestModel)
        .order_by(TravelRequestModel.id)
        .offset(skip)
        .limit(limit)
        .all()
    )


def delete_travel_request(
    db: Session,
    request_id: int,
) -> bool:
    """Delete a travel request by its database ID."""

    travel_request = db.get(TravelRequestModel, request_id)

    if travel_request is None:
        return False

    db.delete(travel_request)
    db.commit()

    return True


def update_travel_request(
    db: Session,
    request_id: int,
    update_data: Mapping[str, object],
) -> TravelRequestModel | None:
    """Update an existing travel request."""

    travel_request = db.get(TravelRequestModel, request_id)

    if travel_request is None:
        return None

    invalid_fields = set(update_data) - UPDATABLE_TRAVEL_REQUEST_FIELDS

    if invalid_fields:
        raise ValueError(
            f"Fields cannot be updated: {', '.join(sorted(invalid_fields))}"
        )

    for field, value in update_data.items():
        setattr(travel_request, field, value)

    db.commit()
    db.refresh(travel_request)

    return travel_request
