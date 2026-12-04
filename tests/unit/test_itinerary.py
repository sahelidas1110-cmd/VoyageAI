from datetime import date, time
from decimal import Decimal

import pytest
from pydantic import ValidationError

from voyageai.schemas.itinerary import Activity, Itinerary, ItineraryDay


def test_itinerary_accepts_valid_basic_details():
    itinerary = Itinerary(
        destination="Japan",
        start_date=date(2027, 4, 10),
        end_date=date(2027, 4, 17),
        summary="A seven-day cultural trip across Japan.",
        currency="JPY",
    )

    assert itinerary.destination == "Japan"
    assert itinerary.start_date == date(2027, 4, 10)
    assert itinerary.end_date == date(2027, 4, 17)
    assert itinerary.currency == "JPY"
    assert itinerary.days == []
    assert itinerary.estimated_total_cost is None


def test_itinerary_rejects_end_date_before_start_date():
    with pytest.raises(
        ValidationError,
        match="End date must be later than start date",
    ):
        Itinerary(
            destination="Japan",
            start_date=date(2027, 4, 17),
            end_date=date(2027, 4, 10),
            summary="A cultural trip across Japan.",
            currency="JPY",
        )


def test_itinerary_rejects_same_start_and_end_date():
    with pytest.raises(
        ValidationError,
        match="End date must be later than start date",
    ):
        Itinerary(
            destination="Japan",
            start_date=date(2027, 4, 10),
            end_date=date(2027, 4, 10),
            summary="A Japan trip.",
            currency="JPY",
        )


def test_activity_rejects_end_time_before_start_time():
    with pytest.raises(
        ValidationError,
        match="Activity end time must be later than start time",
    ):
        Activity(
            name="Visit Senso-ji Temple",
            description="Explore the historic Buddhist temple.",
            start_time=time(14, 0),
            end_time=time(13, 0),
            location="Tokyo, Japan",
        )


def test_activity_accepts_valid_details():
    activity = Activity(
        name="Visit Senso-ji Temple",
        description="Explore the historic Buddhist temple.",
        start_time=time(9, 0),
        end_time=time(10, 30),
        location="Tokyo, Japan",
        estimated_cost=Decimal(500),
    )

    assert activity.name == "Visit Senso-ji Temple"
    assert activity.start_time == time(9, 0)
    assert activity.end_time == time(10, 30)
    assert activity.estimated_cost == Decimal(500)


def test_activity_rejects_negative_estimated_cost():
    with pytest.raises(ValidationError):
        Activity(
            name="Visit Senso-ji Temple",
            description="Explore the historic Buddhist temple.",
            start_time=time(9, 0),
            end_time=time(10, 30),
            location="Tokyo, Japan",
            estimated_cost=Decimal(-100),
        )


def test_itinerary_rejects_non_consecutive_day_numbers():
    day_1 = ItineraryDay(
        day_number=1,
        date=date(2027, 4, 10),
        title="Arrival in Tokyo",
        description="Arrive and explore Tokyo.",
    )

    day_3 = ItineraryDay(
        day_number=3,
        date=date(2027, 4, 12),
        title="Explore Kyoto",
        description="Discover Kyoto's cultural attractions.",
    )

    with pytest.raises(
        ValidationError,
        match="Itinerary days must be numbered consecutively",
    ):
        Itinerary(
            destination="Japan",
            start_date=date(2027, 4, 10),
            end_date=date(2027, 4, 17),
            summary="A cultural trip across Japan.",
            currency="JPY",
            days=[day_1, day_3],
        )


def test_itinerary_accepts_multiple_days_and_activities():
    activity = Activity(
        name="Visit Senso-ji Temple",
        description="Explore the historic Buddhist temple.",
        start_time=time(9, 0),
        end_time=time(10, 30),
        location="Tokyo, Japan",
        estimated_cost=Decimal(500),
    )

    day_1 = ItineraryDay(
        day_number=1,
        date=date(2027, 4, 10),
        title="Explore Tokyo",
        description="Discover traditional Tokyo.",
        activities=[activity],
    )

    day_2 = ItineraryDay(
        day_number=2,
        date=date(2027, 4, 11),
        title="Explore Kyoto",
        description="Discover Kyoto's cultural attractions.",
        activities=[],
    )

    itinerary = Itinerary(
        destination="Japan",
        start_date=date(2027, 4, 10),
        end_date=date(2027, 4, 17),
        summary="A cultural trip across Japan.",
        currency="JPY",
        estimated_total_cost=Decimal(150000),
        days=[day_1, day_2],
    )

    assert len(itinerary.days) == 2
    assert itinerary.days[0].activities[0].name == "Visit Senso-ji Temple"
    assert itinerary.days[1].activities == []
    assert itinerary.estimated_total_cost == Decimal(150000)
