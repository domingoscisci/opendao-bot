from agno.os.config import (
    AgentOSConfig,
    ChatConfig,
)
from agno.os import AgentOS
from agent.contextor import contextor, knowledge as kb_contextor
from agent.extractor import extractor, knowledge as kb_extractor
from agent.coordinator import coordinator
from workflow.payloader import payloader
from workflow.analyzer import analyzer
from workflow.summary import dataSummaryWorkflow
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


# Playground -------------------------------------------------------------------
agent_config = AgentOSConfig(
    chat=ChatConfig(
        quick_prompts={
            "openbot_team": [
                "Which indicators are available for Milan?",
                "How to study the gender structure of Milan population?",
                "What are able to do?",
            ]
        }
    ),
)

agent_os = AgentOS(
    id="openbot_os",
    name="OpenBot AgentOS",
    description="AgentOS for OpenBot, coordinating agents for socio-demographic data analysis.",
    agents=[contextor, extractor, payloader, analyzer],
    teams=[coordinator],
    knowledge=[kb_contextor, kb_extractor],
    workflows=[dataSummaryWorkflow],
    config=agent_config,
)
app = agent_os.get_app()


# Run --------------------------------------------------------------------------
if __name__ == "__main__":
    agent_os.serve("agent_os:app", reload=True)
