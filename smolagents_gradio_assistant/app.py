import datetime
import geography_qa
import wikipedia_searchge
import pytz
import yaml
from smolagents import (
    CodeAgent,
    DuckDuckGoSearchTool,
    FinalAnswerTool,
    GradioUI,
    InferenceClientModel,
    tool,
)

@tool
def get_current_time_in_timezone(timezone: str) -> str:
    """A tool that fetches the current local time in a specified timezone.

    Args:
        timezone: A string representing a valid timezone (e.g., 'America/New_York').
    """
    try:
        tz = pytz.timezone(timezone)
        local_time = datetime.datetime.now(tz).strftime("%Y-%m-%d %H:%M:%S")
        return f"The current local time in {timezone} is: {local_time}"
    except Exception as e:
        return f"Error fetching time for timezone '{timezone}': {str(e)}"

final_answer = FinalAnswerTool()
model = InferenceClientModel(
    max_tokens=2096,
    temperature=0.5,
    model_id="meta-llama/Llama-3.2-3B-Instruct",
)

agent = CodeAgent(
    model=model,
    tools=[final_answer, DuckDuckGoSearchTool(), get_current_time_in_timezone],
    max_steps=6,
    verbosity_level=1,
    name=None,
    description=None,
)

if __name__ == "__main__":
    GradioUI(agent).launch()
