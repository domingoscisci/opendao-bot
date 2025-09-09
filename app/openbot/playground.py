import os
from agno.playground import Playground
from agent.contextor import contextor
from agent.extractor import extractor
from agent.coordinator import coordinator
from workflow.payloader import payloader
from workflow.analyzer import analyzer
from workflow.summary import summary

# Set monitoring and debugging options
os.environ["AGNO_MONITOR"] = "True"
os.environ["AGNO_DEBUG"] = "True"

# Playground -------------------------------------------------------------------
playground_app = Playground(
    name="OpenDAO Playground",
    agents=[contextor, extractor, payloader, analyzer],
    teams=[coordinator],
    workflows=[summary],
)
app = playground_app.get_app()


# Run --------------------------------------------------------------------------
if __name__ == "__main__":
    playground_app.serve("playground:app", reload=True)
