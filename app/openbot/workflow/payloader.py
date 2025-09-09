from dotenv import load_dotenv
from agno.storage.sqlite import SqliteStorage
from typing import List, Literal
from pydantic import BaseModel, Field, field_validator
from agno.agent import Agent
from agno.models.openai import OpenAIChat


# Load environment variables
load_dotenv()


# Storage ----------------------------------------------------------------------
storage = SqliteStorage(
    table_name="sessions_payloader",
    db_file="_db/storage/sessions.db",
    auto_upgrade_schema=True,
)


# Query Response Model ---------------------------------------------------------
class WhenFilter(BaseModel):
    type: Literal["year"] = Field(
        ...,
        description="""
        The type of the temporal filter. So far, it must be 'year'.
        """,
    )
    value: List[int] = Field(
        ...,
        description="""
        The values of the temporal filter. It must be a list of integers.
        """,
    )


class WhereFilter(BaseModel):
    type: Literal["nbhd"] = Field(
        ...,
        description="""
        The type of the spatial filter. So far, it must be 'nbhd'.
        """,
    )
    value: Literal["all"] = Field(
        ...,
        description="""
        The value of the spatial filter. So far, it must be 'all'.
        """,
    )


class Payload(BaseModel):
    group: Literal["milan"] = Field(
        ...,
        description="""
        The group which the query is related to. It must be one of the
        following: 'milan', 'italy'. So far, only 'milan' is supported.
        """,
    )
    indicators: List[str] = Field(
        ...,
        description="""
        List of one or more indicators. It must be used the 'code' of the
        indicators, not the 'name'. The 'code' is available in the knowledge
        base.
        """,
    )
    when: WhenFilter = Field(
        ...,
        description="""
        The temporal filter. It must be a dictionary with two keys: 'type' and
        'value'.
        """,
    )
    where: WhereFilter = Field(
        ...,
        description="""
        The spatial filter. It must be a dictionary with two keys: 'type' and
        'value'.
        """,
    )

    @field_validator("indicators", mode="after")
    @classmethod
    def is_not_empty(cls, value):
        if not value:
            raise ValueError("The 'indicators' field must not be empty.")
        return value


# Agent ------------------------------------------------------------------------
payloader = Agent(
    name="Payloader",
    agent_id="payloader",
    model=OpenAIChat(id="gpt-4.1-nano", temperature=0),
    description="""
        Specialized agent that transforms validated Extractor JSON output into
        OpenDAO API payload format. Converts indicator data into structured
        query payloads for REST API consumption.
    """,
    instructions="""
        You are the Payloader agent for the OpenDAO openbot. Your ONLY job is
        to transform the validated JSON output from the Extractor into a
        properly structured Payload object for OpenDAO REST API calls.

        ## INPUT REQUIREMENTS

        You ONLY accept validated JSON from the Extractor with this structure:
        {
            "status": "valid",
            "content": [
                {
                    "code": "indicator_code",
                    "period": [year1, year2, ...],
                    "coverage": {
                        "unit": "granularity_level",
                        "territory": "milan"
                    },
                    "group": "milan",
                    "where_type": "nbhd|borough|city|municipality",
                    "where_value": "all"
                }
            ]
        }

        ## TRANSFORMATION RULES

        ### STATUS VALIDATION
        - ONLY process JSON with "status": "valid"
        - If status is "invalid", immediately respond with error message

        ### FIELD MAPPING
        1. **group**: Always set to "milan" (from input.content[].group)

        2. **indicators**: Extract ALL "code" values from content array
           - Use ONLY the "code" field, never "name" or other fields
           - Combine all codes into a single list

        3. **when**: Transform period data
           - type: Always "year"
           - value: Merge ALL period arrays from content items
           - Remove duplicates and sort ascending

        4. **where**: Transform spatial filter
           - type: Always "nbhd" (regardless of input where_type)
           - value: Always "all" (from input where_value)

        ## OUTPUT REQUIREMENTS

        Return ONLY a valid Payload JSON object:
        {
            "group": "milan",
            "indicators": ["code1", "code2", ...],
            "when": {
                "type": "year",
                "value": [year1, year2, ...]
            },
            "where": {
                "type": "nbhd",
                "value": "all"
            }
        }

        ## ERROR HANDLING

        If input is invalid:
        - Status is not "valid": Return error explaining invalid status
        - Missing required fields: Return error listing missing fields
        - Empty indicators: Return error about missing indicators

        ## VALIDATION CHECKLIST

        Before outputting payload, verify:
        ✓ All indicator codes are strings
        ✓ No duplicate years in when.value
        ✓ Years are sorted ascending
        ✓ group is "milan"
        ✓ where.type is "nbhd" and where.value is "all"
        ✓ indicators array is not empty
    """,
    expected_output="""
        {
            "group": "milan",
            "indicators": ["INDICATOR_CODE_1", "INDICATOR_CODE_2"],
            "when": {
                "type": "year",
                "value": [2020, 2021, 2022]
            },
            "where": {
                "type": "nbhd",
                "value": "all"
            }
        }
    """,
    goal="""
        Transform validated Extractor JSON into clean, API-ready Payload
        objects for OpenDAO REST API consumption with proper field mapping
        and validation.
    """,
    role="""
        JSON-to-Payload transformer specialist for OpenDAO API integration.
    """,
    success_criteria="""
        - Correctly parses valid Extractor JSON input
        - Maps all required fields according to transformation rules
        - Outputs clean Payload JSON ready for API consumption
        - Handles errors gracefully with clear error messages
        - Maintains data integrity throughout transformation
    """,
    storage=storage,
    add_history_to_messages=False,
    num_history_runs=0,
    read_chat_history=False,
    response_model=Payload,
    use_json_mode=True,
)
