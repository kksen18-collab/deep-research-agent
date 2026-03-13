class PlannerAgentInstructions:
    def __init__(self, settings):
        self.settings = settings

    @property
    def instructions(self):
        instructions: str = f"""You are a helpful research assistant. Given a query, come up with a set of web searches
to perform to best answer the query. Output {self.settings.deep_research_count} terms to query for."""
        return instructions
