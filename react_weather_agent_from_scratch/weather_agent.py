import urllib.request
import urllib.parse
import json
import os
import re
from huggingface_hub import InferenceClient

SYSTEM_PROMPT = """Answer the following questions as best you can. You have access to the following tools:

get_weather: Get the current weather in a given location. Args: location (str).

The way you use the tools is by specifying a json blob.
Specifically, this json should have an `action` key (with the name of the tool to use) and an `action_input` key (with the input to the tool going here).

The only values that should be in the "action" field are:
get_weather: Get the current weather in a given location, args: {"location": {"type": "string"}}
example use :

```json
{
  "action": "get_weather",
  "action_input": {"location": "New York"}
}
```

ALWAYS use the following format:

Question: the input question you must answer
Thought: you should always think about one action to take. Only one action at a time in this format:
Action:
```json
$JSON_BLOB
```
Observation: the result of the action
... (this Thought/Action/Observation can repeat N times, you should take several steps when needed. The $JSON_BLOB must be formatted as JSON and only use a SINGLE action at a time.)

You must always end your output with the following format:

Thought: I now know the final answer
Final Answer: the final answer to the original input question

Now begin! Reminder to ALWAYS use the exact characters `Final Answer:` when you provide a definitive answer."""


def get_weather(location: str) -> str:
    city = urllib.parse.quote(location)
    url = f"https://wttr.in/{city}?format=3"
    with urllib.request.urlopen(url, timeout=10) as resp:
        return resp.read().decode("utf-8").strip() + "\n"

#def get_weather(location: str) -> str:
 ##   return f"the weather in {location} is sunny with low temperatures.\n"


TOOLS = {"get_weather": get_weather}


def extract_action(text: str) -> dict | None:
    match = re.search(r"```json\s*(\{.*?\})\s*```", text, re.DOTALL)
    if not match:
        return None
    return json.loads(match.group(1))


def run_agent(question: str, model: str = "meta-llama/Llama-3.2-3B-Instruct") -> str:
    token = os.environ.get("HF_TOKEN")
    if not token:
        raise RuntimeError("HF_TOKEN environment variable is not set.")

    client = InferenceClient(model=model, token=token)
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"Question: {question}"},
    ]

    response = client.chat_completion(
        messages=messages,
        max_tokens=300,
        stop=["Observation:"],
    )
    assistant_output = response.choices[0].message.content
    print("--- Step 1 (Model Output) ---")
    print(assistant_output)

    action_data = extract_action(assistant_output)
    if not action_data:
        return assistant_output

    tool_name = action_data.get("action")
    tool_input = action_data.get("action_input", {})
    tool_fn = TOOLS.get(tool_name)
    if not tool_fn:
        raise ValueError(f"Unknown tool: {tool_name}")

    observation = tool_fn(**tool_input)
    print(f"--- Tool Observation ---\n{observation}")

 #  messages.append(
  #      {"role": "user", "content": f"{assistant_output}\nObservation: {observation}"}
   # )

    messages.append(
         {"role": "user", "content": f"Observation: {observation}\nNow provide your Final Answer based on this observation."}
     )

    final_response = client.chat_completion(messages=messages, max_tokens=300)
    final_output = final_response.choices[0].message.content
    print("--- Step 2 (Final Output) ---")
    print(final_output)
    return final_output


if __name__ == "__main__":
    run_agent("What's the weather in London?")
