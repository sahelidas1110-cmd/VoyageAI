from datetime import date
from decimal import Decimal

from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from voyageai.database.connection import Base
from voyageai.database.models import (
    TravelDestinationModel,
    TravelRequestModel,
)


def test_complete_travel_request_persistence():
    """Test persistence of a complete travel request and its destinations."""

    test_engine = create_engine("sqlite:///:memory:")

    Base.metadata.create_all(test_engine)

    TestSessionLocal = sessionmaker(
        bind=test_engine,
        autoflush=False,
        autocommit=False,
    )

    with TestSessionLocal() as session:
        request = TravelRequestModel(
            start_date=date(2027, 3, 1),
            end_date=date(2027, 3, 10),
            trip_duration_days=10,
            number_of_adults=2,
            number_of_children=1,
            number_of_infants=0,
            total_budget=Decimal("150000.75"),
            currency="INR",
            interests=["culture", "food"],
            travel_pace="moderate",
            budget_preference="moderate",
            accommodation_preferences=["hotel", "resort"],
            dietary_preferences=["vegetarian"],
            transportation_preferences=["flight", "train"],
            accommodation_budget="mid_range",
            travel_purpose=["leisure", "cultural_exploration"],
            date_flexibility="fixed",
            departure_location="Kolkata",
            return_location="Kolkata",
            travel_companions=["family"],
            accessibility_requirements=[],
            additional_preferences=["near public transport"],
            destinations=[
                TravelDestinationModel(
                    country="Japan",
                    locations=["Tokyo", "Kyoto"],
                )
            ],
        )

        session.add(request)
        session.commit()

        request_id = request.id
        session.close()

        with TestSessionLocal() as verification_session:
            saved_request = verification_session.scalar(
                select(TravelRequestModel).where(TravelRequestModel.id == request_id)
            )

            assert saved_request is not None
            assert saved_request.trip_duration_days == 10
            assert saved_request.total_budget == Decimal("150000.75")
            assert saved_request.currency == "INR"
            assert saved_request.interests == ["culture", "food"]
            assert saved_request.travel_pace == "moderate"
            assert saved_request.start_date == date(2027, 3, 1)

            assert len(saved_request.destinations) == 1

            destination = saved_request.destinations[0]

            assert destination.country == "Japan"
            assert destination.locations == ["Tokyo", "Kyoto"]

    test_engine.dispose()
