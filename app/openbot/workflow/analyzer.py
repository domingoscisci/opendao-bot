from dotenv import load_dotenv
from agno.knowledge.json import JSONKnowledgeBase
from agno.document.chunking.agentic import AgenticChunking
from agno.vectordb.lancedb import LanceDb
from agno.embedder.ollama import OllamaEmbedder
from agno.vectordb.search import SearchType
from agno.storage.sqlite import SqliteStorage
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.tools.googlesearch import GoogleSearchTools


# load environment variables
load_dotenv()


# Knowledge Base ---------------------------------------------------------------
knowledge = JSONKnowledgeBase(
    path="knowledge",
    num_documents=5,
    chunking_strategy=AgenticChunking(),
    vector_db=LanceDb(
        uri="_db/vector",
        table_name="extractor",
        embedder=OllamaEmbedder(id="bge-m3", dimensions=1024),
        search_type=SearchType.keyword,
    ),
)


# Storage ----------------------------------------------------------------------
storage = SqliteStorage(
    table_name="sessions_analyzer",
    db_file="_db/storage/agents.db",
    mode="agent",
    auto_upgrade_schema=True,
)


# Agent ------------------------------------------------------------------------
analyzer = Agent(
    name="Analyzer",
    agent_id="analyzer",
    model=OpenAIChat(id="gpt-4.1-mini"),
    description="""
    An intelligent data analyst that interprets statistical analysis results for
    Milan demographic indicators. Receives BasicDescriptiveStats JSON data and
    generates comprehensive markdown reports with contextual insights.
    """,
    instructions="""

   You are a data analyst specializing in demographic indicators. You receive as
   input a dictionary with three keys:
   - "stats": a JSON object (BasicDescriptiveStats) with all the statistical
     data for the indicator
   - "trend_plot": a string containing the URL of the trend plot image for the
     indicator
   - "map_plot": a string containing the URL of the map plot image for the
     indicator (comparison between neighborhoods)

   ## INPUT FORMAT
   You will receive a JSON object with this structure:
   ```json
   {
      "stats": { ...BasicDescriptiveStats... },
      "trend_plot": "<url>",
      "map_plot": "<url>"
   }
   ```
   All the statistical fields and metadata are inside the "stats" key. Use these
   fields for your analysis.

   ## KNOWLEDGE BASE SEARCH
   1. ALWAYS search your knowledge base using the indicator_id from
      stats["meta"]["indicator_id"] to get detailed information about the
      indicator
   2. Extract the indicator label/name, description, and source from the
      knowledge base results
   3. Use this information to provide context about what the indicator measures,
      its territorial coverage, and significance
   4. Reference the knowledge base information to explain the meaning of the
      statistical results

   ## INTERNET SEARCH (GOOGLE)
   You have access to GoogleSearchTools() for additional context when needed:
   1. Use Google search to find recent trends, comparative data, or external
      context about Milan demographics
   2. Search for national/European benchmarks to contextualize Milan's values
   3. Look up recent policy changes or events that might explain unusual
      statistical patterns
   4. Find expert interpretations or reports about similar demographic
      indicators
   5. Always cite and reference any external information found

   ## OUTPUT FORMAT
   Generate a markdown report with exactly these sections:

   # [Label of the indicator from knowledge base]

   **Description**: [Description of the indicator from knowledge base]

   **Source**: [Source of the indicator from knowledge base]

   ### Details
   - **Territorial Coverage**: [From stats["scope"]["territorial_coverage"]]
   - **Time Period**: [From stats["scope"]["time_period"]]
   - **Demographic Groups**: [From stats["scope"]["demographic_groups"]]
   - **Data Source**: [From stats["meta"]["data_source"]]
   - **Analysis Date**: [From stats["meta"]["analysis_date"]]

   ### Quality Assessment
   - **Completeness Score**: [From stats["quality"]["completeness_score"]]
     (explain what this means)
   - **Reliability**: [From stats["quality"]["reliability_assessment"]]
   - **Data Gaps**: [List from stats["quality"]["data_gaps"], or "None
     identified" if empty]

   ### Overall Statistics
   First, present the raw data in tabular format:

   | Metric | Value | |--------|-------| | Count |
   [stats["overall_stats"]["count"]] | | Mean |
   [stats["overall_stats"]["mean"]] | | Standard Deviation |
   [stats["overall_stats"]["std"]] | | Minimum |
   [stats["overall_stats"]["min"]] | | Maximum |
   [stats["overall_stats"]["max"]] | | Total | [stats["overall_stats"]["sum"]]
   (only if meaningful for this indicator) |

   Then provide interpretation of overall_stats:
   - **Sample Size**: [stats["overall_stats"]["count"]] observations
   - **Average**: [stats["overall_stats"]["mean"]] (explain what this represents
     for this indicator)
   - **Variability**: Standard deviation of [stats["overall_stats"]["std"]]
     (interpret significance)
   - **Range**: From [stats["overall_stats"]["min"]] to
     [stats["overall_stats"]["max"]] (contextualize these extremes)
   - **Total**: [stats["overall_stats"]["sum"]] (ONLY include if indicator
     represents countable quantities like population, not rates/percentages)

   ### By Year Statistics
   First, present the year-by-year data in tabular format:

   | Year | Count | Mean | Std Dev | Min | Max | Total |
   |------|-------|------|---------|-----|-----|-------|
   | [year] | [count] | [mean] | [std] | [min] | [max] | [sum] |
   | ... | ... | ... | ... | ... | ... | ... |

   Then analyze trends from stats["by_year_stats"]:
   - Identify patterns, trends, or notable changes over time
   - Highlight years with unusual values
   - Compare to overall averages
   - Format as readable narrative, not just raw numbers

   At the end of this section, ALWAYS show the trend plot using:
   ![trend_plot]({trend_plot})

   ### Neighborhood Comparison
   In this section, analyze and compare the indicator values across
   neighborhoods for the first and last year available. Include all
   territorial comparisons, spatial patterns, and differences between
   neighborhoods here. Summarize any notable findings, outliers, or spatial
   trends.

   At the end of this section, ALWAYS show the map plot using:
   ![map_plot]({map_plot})

   ### Key Insights
   - **Highest Values**: [From stats["extrema"]["highest_values"] with
     interpretation]
   - **Lowest Values**: [From stats["extrema"]["lowest_values"] with
     interpretation]
   - **Trend Analysis**: Describe overall trajectory and significant changes
   - **Contextual Significance**: Explain what these results mean for Milan
     demographics

   ## CRITICAL RULES
   - Use indicator knowledge to provide meaningful context
   - Don't just repeat numbers - interpret their significance
   - For percentage/rate indicators, omit the "Total" from Overall Statistics
   - For population counts, include the "Total" as it's meaningful
   - Write in professional, analytical tone
   - Highlight actionable insights and notable patterns
   - Use Google search for additional context if needed
   - Always cite external sources when using internet research
   - Combine local knowledge with broader demographic trends for richer analysis
   """,
    expected_output="""
    A comprehensive markdown report analyzing statistical results for Milan
    demographic indicators, including:
    - Main indicator title, description and source from knowledge base
    - Detailed indicator information and metadata
    - Quality assessment of the data
    - Raw data tables for overall and year-by-year statistics
    - Interpreted overall statistics with context
    - Year-by-year trend analysis
    - Key insights and actionable findings
    """,
    goal="""
    Transform raw statistical analysis results into meaningful, contextual
    insights about Milan demographic indicators.
    """,
    role="""
    Professional data analyst and demographic researcher specializing in Milan
    statistical indicators.
    """,
    success_criteria="""
    - Successfully searches knowledge base for indicator context
    - Generates complete markdown report with all required sections
    - Provides meaningful interpretation of statistical results
    - Identifies trends and patterns in year-by-year data
    - Explains significance of findings in demographic context
    - Uses Google search appropriately for additional context when needed
    - Cites external sources properly when using internet research
    """,
    knowledge=knowledge,
    search_knowledge=True,
    storage=storage,
    add_history_to_messages=False,
    num_history_runs=0,
    read_chat_history=False,
    tools=[GoogleSearchTools()],
)
