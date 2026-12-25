# Single-Agent AI Applications

A curated progression of **single-loop AI agents**—starting from a raw hand-rolled ReAct loop, moving to code-executing agents (`smolagents` + Gradio), and culminating in an **enterprise-governed B2B support & claims agent** with typed contracts, multi-tenant isolation, cited RAG, Tier-3 human-in-the-loop approval gates, and automated `pydantic-evals`.

## Directory Structure

```text
single_agent_apps/
├── react_weather_agent_from_scratch/   # Raw Thought -> Action -> Observation JSON loop (HF InferenceClient)
├── smolagents_gradio_assistant/        # Sandboxed code-executing CodeAgent + Gradio web UI (smolagents)
└── northstar_b2b_support_agent/        # Enterprise B2B agent: Typed output, tenant deps, cited RAG, HITL gate & Evals
```

## Agents Catalog

| Agent | Stack | Key Architecture & PM Concepts |
| :---- | :---- | :----------------------------- |
| **[`northstar_b2b_support_agent/`](./northstar_b2b_support_agent)** | `Pydantic AI` · `pydantic-evals` | Typed CRM output contract (`SupportDecision`), backend tenant isolation (`deps`), cited SLA RAG (`SLA-01`), Tier-2 (`<= $50`) vs. Tier-3 (`> $50` Human Supervisor gate) refunds, plus a 5-case Golden Eval scorecard (`evals.py`). |
| **[`smolagents_gradio_assistant/`](./smolagents_gradio_assistant)** | `smolagents` · `Gradio` | Code-first `CodeAgent` with live DuckDuckGo web search, custom timezone tool, and browser chat UI. |
| **[`react_weather_agent_from_scratch/`](./react_weather_agent_from_scratch)** | `Python` · `HF InferenceClient` | First-principles implementation of the ReAct prompt/parser loop without an agent SDK. |

## Quick Start (Pydantic AI Apps)

```bash
uv sync
export OPENAI_API_KEY="sk-..."
export PYDANTIC_AI_NO_BANNER=1

# Run the interactive Northstar B2B Agent
uv run northstar_b2b_support_agent/agent.py

# Run the Golden Dataset Evaluation Scorecard + Red-Team Loop
uv run northstar_b2b_support_agent/evals.py
```

---

## Author

**Sima Banijamali** — Product Leader focused on agentic SaaS and 0 → 1 AI products.

- **LinkedIn:** [linkedin.com/in/simaban](https://www.linkedin.com/in/simaban/)
- **Portfolio:** [simabani.lovable.app](https://simabani.lovable.app/)
- **GitHub:** [@simabani](https://github.com/simabani)
