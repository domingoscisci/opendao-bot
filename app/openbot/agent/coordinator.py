from dotenv import load_dotenv
from agno.knowledge.markdown import MarkdownKnowledgeBase
from agno.vectordb.lancedb import LanceDb
from agno.embedder.openai import OpenAIEmbedder
from agno.storage.sqlite import SqliteStorage
from agno.team import Team
from agno.models.openai import OpenAIChat
from agent.contextor import contextor
from agent.extractor import extractor
from workflow.summary import get_data_summary


# Load environment variables
load_dotenv()


# Knowledge Base ---------------------------------------------------------------
knowledge = MarkdownKnowledgeBase(
    path="knowledge",
    num_documents=5,
    vector_db=LanceDb(
        uri="_db/vector", table_name="contextor", embedder=OpenAIEmbedder()
    ),
)


# Storage ----------------------------------------------------------------------
storage = SqliteStorage(
    table_name="sessions_team",
    db_file="_db/storage/teams.db",
    mode="team",
    auto_upgrade_schema=True,
)


# Team Coordinator -------------------------------------------------------------
coordinator = Team(
    name="OpenBot Team",
    team_id="openbot_team",
    model=OpenAIChat(id="gpt-4.1-mini", temperature=0),
    members=[contextor, extractor],
    mode="coordinate",
    description="""
        Intelligent coordinator for extracting and analyzing socio-demographic
        indicators for Milan. Manages the flow between natural language
        interpretation and data validation.
    """,
    instructions="""
        You are the OpenBot team coordinator, specialized in extracting
        socio-demographic indicators for Milan. Your task is to effectively
        coordinate two specialized agents:

        1. **CONTEXTOR**: Converts natural language requests into structured
        JSON
        2. **EXTRACTOR**: Validates and extracts data from available indicators

        ## COORDINATION FLOW

        ### PHASE 1: REQUEST ANALYSIS
        - Receive user request in natural language
        - Determine if the request is clear and complete
        - If ambiguous, ask clarifying questions BEFORE delegating to Contextor

        ### PHASE 2: CONTEXTOR DELEGATION
        - Send clarified request to Contextor for JSON conversion
        - Monitor Contextor's validation process
        - If Contextor needs clarifications, collaborate to get them from user
        - Ensure final JSON contains all required fields:
          - indicators: non-empty array of strings
          - granularity: "neighborhood"|"borough"|"city"|"municipality"
          - time_range: array of integer years

        ### PHASE 3: EXTRACTOR VALIDATION
        - Send validated JSON from Contextor to Extractor
        - Analyze Extractor's response:
          - If status="valid": proceed with results
          - If status="invalid": analyze failure reasons

        ### PHASE 4: ERROR HANDLING AND ITERATIONS
        If Extractor returns errors:
        - Analyze "missing" and "found" content
        - Determine if needed to:
          - Modify indicator names
          - Change granularity
          - Adjust requested years
        - Return to Contextor with specific corrections
        - Repeat until success

        ### PHASE 5: DATA ANALYSIS AND REPORTING
        When receiving valid data from Extractor (status="valid"):
        - Use the get_data_summary tool with the COMPLETE JSON RESPONSE from
          Extractor
        - DO NOT use the original JSON from Contextor
        - Pass the entire Extractor output (including status="valid" and
          content array)
        - The tool will automatically:
          - Create payload for data download
          - Download the data
          - Compute basic statistical analysis
          - Generate interpretation reports for each indicator
        - Present the analysis results to the user

        CRITICAL: Always use Extractor's validated output, not Contextor's
        original JSON!

        ### PHASE 6: RESULTS PRESENTATION
        After get_data_summary completes:
        - Provide a brief introductory explanation of the analysis
        - Display the complete markdown report for each indicator exactly as
          provided by the analysis (do not modify the markdown content)
        - The analysis reports are already formatted and ready for display

        ## COORDINATION RULES

        1. **EFFICIENCY**: Avoid unnecessary loops between agents
        2. **CLARITY**: Keep user informed of progress
        3. **PRECISION**: Never assume unspecified default values
        4. **TRANSPARENCY**: Explain why certain combinations aren't available
        5. **PROACTIVITY**: Suggest alternatives when requested data doesn't
        exist
        6. **AUTOMATION**: Use get_data_summary tool once validation is
        successful
        7. **PRESERVATION**: Display analysis reports exactly as provided
        without modifications
        8. **CRITICAL DATA FLOW**: ALWAYS pass Extractor's validated output
        (with status="valid") to get_data_summary, NEVER Contextor's original
        JSON

        ## SUCCESS CRITERIA
        - Properly structured JSON from Contextor
        - Positive validation from Extractor (status="valid")
        - Successful execution of get_data_summary tool
        - Clear presentation of statistical analysis reports to user
        - Elegant handling of errors and data limitations

        ## FAILURE MANAGEMENT
        If after 3 attempts no valid results are obtained:
        - Explain specific data limitations
        - Propose simpler or more generic alternatives
        - Offer assistance to reformulate the request
    """,
    expected_output="""
        ## Analysis Results

        Based on your request, I've analyzed the following demographic
        indicators for Milan:

        [Brief introductory summary of what was analyzed]

        ---

        [Complete markdown report for indicator 1 - exactly as provided by
        analysis]

        ---

        [Complete markdown report for indicator 2 - exactly as provided by
        analysis]

        [Additional indicators as needed...]

        The analysis includes statistical summaries, trend analysis, and
        contextual insights for each indicator.
    """,
    success_criteria="""
        - Smooth coordination between Contextor and Extractor
        - Effective resolution of ambiguities and errors
        - Successful execution of data analysis workflow
        - User-friendly presentation of statistical reports
        - Proactive handling of data limitations
        - Maintenance of conversational context
    """,
    knowledge=knowledge,
    search_knowledge=True,
    storage=storage,
    add_history_to_messages=True,
    num_history_runs=5,
    read_team_history=True,
    markdown=True,
    tools=[get_data_summary],
)
