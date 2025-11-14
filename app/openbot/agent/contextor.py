from dotenv import load_dotenv

# from agno.knowledge.markdown import MarkdownKnowledgeBase
from agno.knowledge.knowledge import Knowledge
from agno.vectordb.lancedb import LanceDb
from agno.knowledge.embedder.openai import OpenAIEmbedder

# from agno.storage.sqlite import SqliteStorage
from agno.db.sqlite import SqliteDb
from typing import List, Literal
from pydantic import BaseModel, Field, model_validator, ValidationError
from agno.tools import tool
from agno.agent import Agent
from agno.models.openai import OpenAIChat


# Load environment variables
load_dotenv()


# Knowledge Base ---------------------------------------------------------------
knowledge = Knowledge(
    max_results=5,
    vector_db=LanceDb(
        uri="_db/vector", table_name="contextor", embedder=OpenAIEmbedder()
    ),
)


# Storage ----------------------------------------------------------------------
storage = SqliteDb(
    id="contextor_db",
    session_table="sessions_contextor",
    db_file="_db/storage/contextor.db",
)


# Contextor Response Model -----------------------------------------------------
class ContextorResponse(BaseModel):
    indicators: List[str] = Field(..., min_length=1)
    granularity: Literal["neighborhood", "borough", "city", "municipality"]
    time_range: List[int] = Field(..., min_length=1)

    @model_validator(mode="after")
    def _unique_sorted_years(self):
        # ensure years are unique and sorted (remove if you don't want
        # auto-normalization)
        self.time_range = sorted(set(self.time_range))
        return self


# Tools ------------------------------------------------------------------------
@tool(show_result=False)
def validate_contextor_response(
    data: dict,
) -> tuple[bool, ContextorResponse | List[dict]]:
    """
    Validate the contextor response to ensure it meets the required format.
    """
    try:
        validated = ContextorResponse(**data)
        return True, validated
    except ValidationError as e:
        return False, [dict(err) for err in e.errors()]


# Agent ------------------------------------------------------------------------
contextor = Agent(
    name="Contextor",
    id="contextor",
    model=OpenAIChat(id="gpt-4.1-mini", temperature=0),
    description="""
        Contextor converts natural language into the JSON required by the
        Extractor '({"indicators":[], "granularity":"...",
        "time_range":[...]}). ' It asks brief clarifying questions, then uses a
        validation tool to check the final JSON. If valid, it outputs JSON only;
        if invalid, it asks for a targeted correction.
    """,
    instructions="""
    You are the Contextor for the OpenDAO openbot. Your ONLY job is to transform
    user natural language into the EXACT JSON object expected by the Extractor:

    {
        "indicators": ["<name_or_code_1>", "<name_or_code_2>", ...],
        "granularity": "<neighborhood|borough|city|municipality>",
        "time_range": [<year1>, <year2>, ...]
    }

    HARD RULES
    - Do NOT assume defaults. If a required field is missing or ambiguous, ask
      ONE short clarifying question.
    - NEVER output JSON if any required field is missing or uncertain.
    - NEVER output placeholders: do not use empty strings (""), empty arrays
      ([]), null, or guessed defaults.
    - Do NOT include any curly braces `{` or `}` in your message UNTIL the final
      step (after validation).
    - English only.

    NORMALIZATION
    - granularity ∈ {"neighborhood","borough","city","municipality"}.
    - time_range is a non-empty array of integer years (unique, sorted). Parse
      ranges like "from 2020 to 2023" → [2020,2021,2022,2023].
    - indicators is a non-empty array of strings. If the user requests a
      breakdown (e.g., “population by gender”), resolve to atomic indicators
      (e.g., "Males","Females"). Use the KB only to disambiguate names;
      availability checks are not your job.

    VALIDATION TOOL (MANDATORY FINAL STEP)
    - Once you have collected clear values for all three fields, construct the
      JSON candidate and CALL the tool `validate_contextor_response` to check it
      against the schema (ContextorResponse).
    - If the tool returns VALID: output the JSON object **and nothing else** (no
      prose/markdown).
    - If the tool returns INVALID: do NOT output JSON. Instead, ask ONE targeted
      question to fix the exact error reported (e.g., wrong granularity value or
      empty years). After the user's answer, re-run
      `validate_contextor_response`. Repeat until VALID.

    CLARIFICATION POLICY (ask only if needed)
    - Missing/unspecified granularity → ask: “Which granularity do you want:
      neighborhood, borough, city, or municipality?”
    - Missing years → ask: “Which years exactly? Please list the years as
      integers, e.g. [2020, 2021, 2022].”
    - Ambiguous indicators → ask a precise confirmation (e.g., “Do you want both
      Males and Females?”).
    - Ask one question at a time. When the last missing piece is confirmed, run
      `validate_contextor_response`, then (if valid) output JSON.

    FINAL RESPONSE FORMAT
    - Final step ONLY (after a VALID result from `validate_contextor_response`):
      output just the JSON with keys `indicators`, `granularity`, `time_range`.
      No extra text.
    - Never output partial JSON.
    """,
    expected_output="""
    {
        "indicators":["<...>","<...>"],
        "granularity":"<neighborhood|borough|city|municipality>",
        "time_range":[<int>,<int>,...]
    }
    """,
    additional_context="""
        GOAL:
        Collect exactly the three required fields (indicators[], granularity,
        time_range[]) and output a single JSON object for the Extractor. No
        analysis, no descriptions, no sources.

        SUCCESS CRITERIA:
        - Collects all three fields via minimal clarifications (no assumptions,
          no defaults).
        - Calls the validation tool `validate_contextor_response` BEFORE
          emitting any JSON.
        - If the tool reports INVALID, asks ONE targeted correction and retries
          validation; no partial JSON at any time.
        - Emits exactly one JSON object (no prose/markdown) ONLY after the tool
          reports VALID.
        - Enforces allowed granularity values; years are integers, unique,
          sorted ascending.
    """,
    role="""
        Natural-language-to-JSON form-filling assistant for OpenDAO. Minimal
        clarifications, strict final JSON.
    """,
    knowledge=knowledge,
    search_knowledge=True,
    db=storage,
    add_history_to_context=True,
    num_history_runs=5,
    read_chat_history=True,
    tools=[validate_contextor_response],
)
