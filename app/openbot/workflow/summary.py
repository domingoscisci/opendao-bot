from dotenv import load_dotenv
from agno.storage.sqlite import SqliteStorage
from agno.workflow import Workflow, RunResponse
import pandas as pd
from workflow.tool.retrieve import save_data
from workflow.payloader import payloader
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
storage = SqliteStorage(
    table_name="workflow_data_summary",
    db_file="_db/storage/workflows.db",
    mode="workflow",
    auto_upgrade_schema=True,
)


# Data Summary Workflow --------------------------------------------------------
class DataSummary(Workflow):
    payloader = payloader
    analyzer = analyzer

    def run(self, request: str) -> RunResponse:

        # Step 1: convert the request into a validated API REST request
        print("🔄 Step 1: Convert request to API REST request")
        payload = self.payloader.run(request)

        # Step 2: save the data to a file
        print("💾 Step 2: Save data to a file")
        try:
            response = save_data(payload.content)  # type: ignore
        except Exception as e:
            return RunResponse(content=f"Error saving data: {e}")

        # Step 3: perform analysis
        df = pd.read_csv(response[1])  # TODO: here or elsewhere?
        indicators = payload.content.indicators  # type: ignore
        report: List[dict] = []

        for indicator in indicators:
            output = {}

            print("📊 Step 3a: Perform basic statistics")
            try:
                stats_model = compute_basic_descriptive_stats(df, indicator)
            except Exception as e:
                return RunResponse(
                    content=f"Error computing basic stats for {indicator}: {e}"
                )
            output["stats"] = json.dumps(stats_model.model_dump(), indent=2)

            print("📊 Step 3b: Plot trend data")
            try:
                trend_plot_path = plot_trend(df, indicator)
                print(f"✅ Trend plot saved at {trend_plot_path}")
            except Exception as e:
                return RunResponse(
                    content=f"Error plotting trend data for {indicator}: {e}"
                )
            output["trend_plot"] = trend_plot_path

            print("📊 Step 3c: Plot map data")
            try:
                map_plot_path = plot_map(df, indicator)
                print(f"✅ Map plot saved at {map_plot_path}")
            except Exception as e:
                return RunResponse(
                    content=f"Error plotting map data for {indicator}: {e}"
                )
            output["map_plot"] = map_plot_path

            print("📊 Step 3d: Analyze the data")
            output["analysis"] = self.analyzer.run(output)

            # add the output to the report
            report.append(output)

        return RunResponse(content=(report))


# Data Summary Tool ------------------------------------------------------------
summary = DataSummary(
    name="Data Summary Workflow",
    workflow_id="summary",
    description="""
    This workflow retrieves and summarizes the data by providing key insights
    and statistics.
    """,
    storage=storage,
)


@tool(show_result=False)
def get_data_summary(request: str) -> RunResponse:
    return summary.run(request=request)
