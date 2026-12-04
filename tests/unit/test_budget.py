from decimal import Decimal

import pytest
from pydantic import ValidationError

from voyageai.schemas.budget import Budget


def test_budget_uses_default_expense_values():
    budget = Budget(
        currency="INR",
        total_budget=Decimal(150000),
    )

    assert budget.accommodation_cost == Decimal(0)
    assert budget.transportation_cost == Decimal(0)
    assert budget.food_cost == Decimal(0)
    assert budget.activity_cost == Decimal(0)
    assert budget.miscellaneous_cost == Decimal(0)
    assert budget.flight_cost == Decimal(0)


def test_budget_calculates_total_allocated_cost():
    budget = Budget(
        currency="INR",
        total_budget=Decimal(150000),
        accommodation_cost=Decimal(25000),
        transportation_cost=Decimal(10000),
        food_cost=Decimal(15000),
        activity_cost=Decimal(8000),
        miscellaneous_cost=Decimal(2000),
        flight_cost=Decimal(40000),
    )

    assert budget.total_allocated_cost == Decimal(100000)


def test_budget_calculates_remaining_budget():
    budget = Budget(
        currency="INR",
        total_budget=Decimal(150000),
        accommodation_cost=Decimal(25000),
        transportation_cost=Decimal(10000),
        food_cost=Decimal(15000),
        activity_cost=Decimal(8000),
        miscellaneous_cost=Decimal(2000),
        flight_cost=Decimal(40000),
    )

    assert budget.remaining_budget == Decimal(50000)


def test_budget_allows_negative_remaining_budget():
    budget = Budget(
        currency="INR",
        total_budget=Decimal(100000),
        accommodation_cost=Decimal(30000),
        transportation_cost=Decimal(15000),
        food_cost=Decimal(20000),
        activity_cost=Decimal(10000),
        miscellaneous_cost=Decimal(5000),
        flight_cost=Decimal(40000),
    )

    assert budget.total_allocated_cost == Decimal(120000)
    assert budget.remaining_budget == Decimal(-20000)


def test_budget_rejects_invalid_currency():
    with pytest.raises(ValidationError):
        Budget(
            currency="IN",
            total_budget=Decimal(150000),
        )


def test_budget_rejects_negative_expense():
    with pytest.raises(ValidationError):
        Budget(
            currency="INR",
            total_budget=Decimal(150000),
            accommodation_cost=Decimal(-5000),
        )


def test_budget_accepts_zero_expense():
    budget = Budget(
        currency="INR",
        total_budget=Decimal(100000),
        accommodation_cost=Decimal(0),
    )

    assert budget.accommodation_cost == Decimal(0)
