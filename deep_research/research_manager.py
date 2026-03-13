import asyncio
import logging

from agents import Runner, gen_trace_id, trace

from deep_research._agents.agent_initializer import AgentInitializer
from deep_research.parameters import (
    DeepResearchParameters,
    DeepResearchSettings,
    ReportData,
    WebSearchItem,
    WebSearchPlan,
)

logger = logging.getLogger(__name__)


class ResearchManager:
    def __init__(self, settings: DeepResearchSettings, params: DeepResearchParameters):
        self.settings = settings
        self.parameters = params
        self.agent_initializer = AgentInitializer(self.settings, self.parameters)

    async def _plan_searches(self, query: str) -> WebSearchPlan:
        """Plan the searches to perform for the query"""
        print("Planning searches...")
        result = await Runner.run(
            self.agent_initializer.planner_agent,
            f"Query: {query}",
        )
        logger.info(f"Will perform {len(result.final_output.searches)} searches")
        return result.final_output_as(WebSearchPlan)

    async def _search(self, item: WebSearchItem) -> str | None:
        """Perform a search for the query"""
        input = f"Search term: {item.query}\nReason for searching: {item.reason}"
        try:
            result = await Runner.run(
                self.agent_initializer.search_agent,
                input,
            )
            return str(result.final_output)
        except Exception:
            logger.exception("Error occurred while performing search")
            return None

    async def _perform_searches(self, search_plan: WebSearchPlan) -> list[str]:
        """Perform the searches to perform for the query"""
        logger.info("Searching...")
        num_completed = 0
        tasks = [
            asyncio.create_task(self._search(item)) for item in search_plan.searches
        ]
        results = []
        for task in asyncio.as_completed(tasks):
            result = await task
            if result is not None:
                results.append(result)
            num_completed += 1
            logger.info(f"Searching... {num_completed}/{len(tasks)} completed")
        logger.info("Finished searching")
        return results

    async def _write_report(self, query: str, search_results: list[str]) -> ReportData:
        """Write the report for the query"""
        logger.info("Thinking about report...")
        input = f"Original query: {query}\nSummarized search results: {search_results}"
        result = await Runner.run(
            self.agent_initializer.writer_agent,
            input,
        )

        logger.info("Finished writing report")
        return result.final_output_as(ReportData)

    async def _send_email(self, report: ReportData) -> None:
        logger.info("Writing email...")
        result = await Runner.run(
            self.agent_initializer.email_agent,
            report.markdown_report,
        )
        logger.info("Email sent %s", result.final_output)
        return None

    async def run(self, query: str):
        """Run the deep research process, yielding the status updates and the final report"""
        trace_id = gen_trace_id()
        with trace("Research trace", trace_id=trace_id):
            logger.info(
                f"View trace: https://platform.openai.com/traces/trace?trace_id={trace_id}"
            )
            yield f"View trace: https://platform.openai.com/traces/trace?trace_id={trace_id}"
            logger.info("Starting research...")
            search_plan = await self._plan_searches(query)
            yield "Searches planned, starting to search..."
            search_results = await self._perform_searches(search_plan)
            yield "Searches complete, writing report..."
            report = await self._write_report(query, search_results)
            yield "Report written, sending email..."
            await self._send_email(report)
            yield "Email sent, research complete"
            yield report.markdown_report
