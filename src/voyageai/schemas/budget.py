from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, computed_field


class Budget(BaseModel):
    """Represents the estimated budget for a travel itinerary."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )
    currency: str = Field(
        min_length=3,
        max_length=3,
        pattern=r"^[A-Z]{3}$",
    )
    total_budget: Decimal = Field(gt=0)
    accommodation_cost: Decimal = Field(default=Decimal(0), ge=0)
    transportation_cost: Decimal = Field(default=Decimal(0), ge=0)
    food_cost: Decimal = Field(default=Decimal(0), ge=0)
    activity_cost: Decimal = Field(default=Decimal(0), ge=0)
    miscellaneous_cost: Decimal = Field(default=Decimal(0), ge=0)
    flight_cost: Decimal = Field(default=Decimal(0), ge=0)

    @computed_field
    @property
    def total_allocated_cost(self) -> Decimal:
        return (
            self.accommodation_cost
            + self.transportation_cost
            + self.food_cost
            + self.activity_cost
            + self.miscellaneous_cost
            + self.flight_cost
        )

    @computed_field
    @property
    def remaining_budget(self) -> Decimal:
        return self.total_budget - self.total_allocated_cost
