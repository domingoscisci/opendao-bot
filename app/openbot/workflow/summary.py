from dotenv import load_dotenv
from agno.workflow.types import StepInput, StepOutput
from agno.db.sqlite import SqliteDb
from agno.workflow import Workflow, Step
from agno.run.workflow import WorkflowRunOutput
import pandas as pd
from workflow.tool.retrieve import save_data
from workflow.payloader import payloader, Payload
from workflow.analyzer import analyzer
from typing import List
from workflow.tool.analysis.basic import compute_basic_descriptive_stats
import json
from workflow.tool.plot.trend import plot_trend
from workflow.tool.plot.map import plot_map
from agno.tools import tool

# Load environment variables
load_dotenv()


# Storage ----------------------------------------------------------------------
storage = SqliteDb(
    id="summary_db",
    session_table="sessions_summary",
    db_file="_db/storage/workflows.db",
)


# Data Summary Workflow --------------------------------------------------------
def save_data_to_file(step_input: StepInput) -> StepOutput:
    # Step 2: save the data to a file
    print("💾 Step 2: Save data to a file")
    try:
        payload = Payload.model_validate(
            step_input.get_step_content("payloader") or ""
        )
        response = save_data(payload)
        output = {
            "indicators": response[0],
            "path": response[1],
        }
        return StepOutput(content=output)
    except Exception as e:
        return StepOutput(content=f"Error saving data: {e}")


def perform_analysis(step_input: StepInput) -> StepOutput:
    # Step 3: perform analysis
    save_data_content = step_input.get_step_content("save_data_to_file")

    if not isinstance(save_data_content, dict):
        return StepOutput(
            content="Error: Invalid content from save_data_to_file"
        )
    indicators = save_data_content["indicators"]
    path = save_data_content["path"]

    df = pd.read_csv(path)
    report: List[dict] = []

    for indicator in indicators:
        print(f"🔍 Analyzing indicator: {indicator} ---------------------")
        output = {}

        print("📊 Step 3a: Perform basic statistics")
        try:
            stats_model = compute_basic_descriptive_stats(df, indicator)
        except Exception as e:
            return StepOutput(
                content=f"Error computing basic stats for {indicator}: {e}"
            )
        output["stats"] = json.dumps(stats_model.model_dump(), indent=2)

        print("📊 Step 3b: Plot trend data")
        try:
            trend_plot_path = plot_trend(df, indicator)
            print(f"✅ Trend plot saved at {trend_plot_path}")
        except Exception as e:
            return StepOutput(
                content=f"Error plotting trend data for {indicator}: {e}"
            )
        output["trend_plot"] = trend_plot_path

        print("📊 Step 3c: Plot map data")
        try:
            map_plot_path = plot_map(df, indicator)
            print(f"✅ Map plot saved at {map_plot_path}")
        except Exception as e:
            return StepOutput(
                content=f"Error plotting map data for {indicator}: {e}"
            )
        output["map_plot"] = map_plot_path

        print("📊 Step 3d: Analyze the data")
        output["analysis"] = analyzer.run(input=output)

        # add the output to the report
        report.append(output)

    return StepOutput(content=report)


dataSummaryWorkflow = Workflow(
    name="Data Summary Workflow",
    id="summary",
    description="""
    This workflow retrieves and summarizes the data by providing key insights
    and statistics.
    """,
    db=storage,
    steps=[
        Step(name="payloader", agent=payloader),
        Step(name="save_data_to_file", executor=save_data_to_file),
        Step(name="perform_analysis", executor=perform_analysis),
    ],
)


@tool(show_result=False)
def get_data_summary(request: str) -> WorkflowRunOutput:
    return dataSummaryWorkflow.run(input=request)
