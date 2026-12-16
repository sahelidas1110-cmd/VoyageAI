
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator
import pycountry


class AirportDetails(BaseModel):
    """Represent an airport and its departure or arrival time."""

    name: str
    airport_code: str
    time: datetime


class FlightSegment(BaseModel):
    """Represent one segment of a flight journey."""

    departure_airport: AirportDetails
    arrival_airport: AirportDetails
    airline: str
    flight_number: str
    airplane: str | None = None
    duration_minutes: int = Field(ge=0)
    travel_class: str | None = None


class Layover(BaseModel):
    """Represent a stop between connecting flights."""

    airport_name: str
    airport_code: str
    duration_minutes: int = Field(ge=0)


class FlightOption(BaseModel):
    """Represent one complete flight option."""

    model_config = ConfigDict(str_strip_whitespace=True)

    segments: list[FlightSegment] = Field(min_length=1)
    layovers: list[Layover] = Field(default_factory=list)
    total_duration_minutes: int = Field(ge=0)
    total_price: Decimal = Field(gt=0)
    currency: str = Field(pattern=r"^[A-Z]{3}$")
    departure_token: str | None = None

    @field_validator("currency")
    @classmethod
    def validate_currency(cls, value: str) -> str:
        """Validate ISO 4217 currency code."""

        if pycountry.currencies.get(alpha_3=value) is None:
            raise ValueError("Currency must be a valid ISO 4217 currency code.")

        return value


class RoundTripFlightSelection(BaseModel):
    """Represent the selected outbound and return flight options."""

    outbound_flight: FlightOption
    return_flight: FlightOption

    total_flight_cost: Decimal = Field(gt=0)
    currency: str = Field(pattern=r"^[A-Z]{3}$")

    @field_validator("currency")
    @classmethod
    def validate_currency(cls, value: str) -> str:
        """Validate ISO 4217 currency code."""

        if pycountry.currencies.get(alpha_3=value) is None:
            raise ValueError("Currency must be a valid ISO 4217 currency code.")

        return value
