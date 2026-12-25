# My Assistant Agent (`smolagents`)

A `CodeAgent` with a Gradio web interface built using Hugging Face's [`smolagents`](https://github.com/huggingface/smolagents) framework as part of Unit 1 of the Hugging Face AI Agents Course.

## What It Does
- Runs a **Gradio** chat UI (`GradioUI`) locally in your browser.
- Uses `InferenceClientModel` to reason and execute Python code in a sandboxed **Think → Act → Observe** loop.
- Equipped with:
  - `DuckDuckGoSearchTool`: Live web search.
  - `get_current_time_in_timezone`: Custom `@tool` to fetch the current local time in any timezone.
  - `FinalAnswerTool`: Returns the final response to the user.

## Setup & Run

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export HF_TOKEN="your_huggingface_token_here"
python app.py
```

## Contact
**Sima Banijamali**  
LinkedIn: [linkedin.com/in/simaban](https://www.linkedin.com/in/simaban/)
