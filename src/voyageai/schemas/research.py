from pydantic import BaseModel, ConfigDict, Field


class ResearchResult(BaseModel):
    """Represents an individual result returned by web research."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    title: str = Field(min_length=1)
    url: str = Field(min_length=1)
    content: str = Field(min_length=1)
    score: float = Field(ge=0.0, le=1.0)
