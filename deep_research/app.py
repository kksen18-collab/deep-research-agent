import os

import gradio as gr

from deep_research.logger import setup_logging
from deep_research.parameters import DeepResearchParameters, DeepResearchSettings
from deep_research.research_manager import ResearchManager

# Initialize outside of any async context
params = DeepResearchParameters()
settings = DeepResearchSettings()
os.environ["OPENAI_API_KEY"] = settings.openai_api_key
research_manager = ResearchManager(settings=settings, params=params)


async def run(query: str):
    async for chunk in research_manager.run(query):
        yield chunk


with gr.Blocks(theme=gr.themes.Default(primary_hue="sky")) as ui:  # type: ignore[reportPrivateImportUsage]
    gr.Markdown("# Deep Research")
    query_textbox = gr.Textbox(label="What topic would you like to research?")
    run_button = gr.Button("Run", variant="primary")
    report = gr.Markdown(label="Report")

    run_button.click(fn=run, inputs=query_textbox, outputs=report)
    query_textbox.submit(fn=run, inputs=query_textbox, outputs=report)

if __name__ == "__main__":
    setup_logging()
    ui.launch(inbrowser=True)
