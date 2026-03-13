from pathlib import Path

from pydantic import BaseModel, Field, field_validator
from pydantic_settings import BaseSettings


class DeepResearchSettings(BaseSettings):
    openai_api_key: str
    sendgrid_api_key: str
    model: str = "gpt-5.2"
    deep_research_from_email: str
    deep_research_to_email: str
    deep_research_count: int = 3

    model_config = {
        "env_file": Path(__file__).parent / ".env",
    }

    @field_validator("openai_api_key")
    @classmethod
    def validate_openai_key(cls, v):
        if not v.startswith("sk-"):
            raise ValueError("invalid openai api key")
        return v

    @field_validator("sendgrid_api_key")
    @classmethod
    def validate_sendgrid_key(cls, v):
        if not v.startswith("SG."):
            raise ValueError("invalid sendgrid api key")
        return v


class DeepResearchParameters(BaseModel):
    deep_research_input_message: str = "Send out a cold sales email addressed to Dear CEO from Head of Bussiness Development"


class WebSearchItem(BaseModel):
    reason: str = Field(
        description="Your reasoning for why this search is important to the query."
    )
    query: str = Field(description="The search term to use for the web search.")


class WebSearchPlan(BaseModel):
    searches: list[WebSearchItem] = Field(
        description="A list of web searches to perform to best answer the query."
    )


class ReportData(BaseModel):
    short_summary: str = Field(
        description="A short 2-3 sentence summary of the findings."
    )

    markdown_report: str = Field(description="The final report")

    follow_up_questions: list[str] = Field(
        description="Suggested topics to research further"
    )
