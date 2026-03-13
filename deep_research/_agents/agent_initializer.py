import logging

from agents import ModelSettings, WebSearchTool

from deep_research._agents.email_agent.instructions import (
    instructions as email_instructions,
)
from deep_research._agents.planner_agent.instructions import PlannerAgentInstructions
from deep_research._agents.search_agent.instructions import (
    instructions as search_instructions,
)
from deep_research._agents.writer_agent.instructions import (
    instructions as writer_instructions,
)
from deep_research.client.agent_construct import AgentClient
from deep_research.client.sendgrid import SendGridClient
from deep_research.parameters import (
    DeepResearchParameters,
    DeepResearchSettings,
    ReportData,
    WebSearchPlan,
)
from deep_research.tools.tools import Tools

logger = logging.getLogger(__name__)


class AgentInitializer:
    def __init__(
        self, settings: DeepResearchSettings, params: DeepResearchParameters
    ):
        self.settings = settings
        self.params = params
        self.search_agent = AgentClient(name="Search Agent").build(
            instructions=search_instructions,
            tools=[WebSearchTool(search_context_size="low")],
            model=settings.model,
            model_settings=ModelSettings(tool_choice="required"),
        )
        self.planner_agent = AgentClient(name="Planner Agent").build(
            instructions=PlannerAgentInstructions(
                settings
            ).instructions,
            model=settings.model,
            output_type=WebSearchPlan,
        )
        self.writer_agent = AgentClient(name="Writer Agent").build(
            instructions=writer_instructions,
            model=settings.model,
            output_type=ReportData,
        )
        self.send_email_tool = Tools(
            sendgrid_client=SendGridClient(
                settings.sendgrid_api_key,
                settings.deep_research_from_email,
                settings.deep_research_to_email,
            )
        ).build["send_email"]
        self.send_email_tool_list = [self.send_email_tool]
        self.email_agent = AgentClient(name="Email Agent").build(
            instructions=email_instructions,
            model=settings.model,
            tools=self.send_email_tool_list,
        )
