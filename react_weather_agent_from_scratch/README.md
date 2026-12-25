# ReAct Weather Agent from Scratch

A minimal, zero-framework **Thought → Action → Observation** loop built directly on `huggingface_hub.InferenceClient` to show what agent frameworks automate under the hood.

## What It Demonstrates
- Explicit JSON action parsing (`action` + `action_input`)
- Manual multi-step `Thought → Action → Observation → Final Answer` loop
- Live weather tool execution (`get_weather`)

## Quick Run
```bash
pip install -r requirements.txt
export HF_TOKEN="hf_..."
python weather_agent.py
```

---

## Author

**Sima Banijamali** — Product Leader focused on agentic SaaS and 0 → 1 AI products.

- **LinkedIn:** [linkedin.com/in/simaban](https://www.linkedin.com/in/simaban/)
- **Portfolio:** [simabani.lovable.app](https://simabani.lovable.app/)
- **GitHub:** [@simabani](https://github.com/simabani)
