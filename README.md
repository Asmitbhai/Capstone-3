# FinBuddy — Personal Finance AI Agent

A LangChain tool-calling agent that answers EMI, SIP, savings-goal, and budgeting
questions — every number is computed by a dedicated Python tool, never guessed by
the LLM. Ships with a Streamlit UI.

## ✅ Technical requirements checklist

- **Use LangChain** — `agent.py` builds the agent with `langchain.agents.create_agent`.
- **Use an LLM (OpenAI / GPT-4o-mini / DeepSeek API)** — the sidebar lets you pick
  either provider at runtime:
  - OpenAI → `openai:gpt-4o-mini`
  - DeepSeek → `deepseek:deepseek-chat`

  Only one API key is required at a time, for whichever provider is selected.
- **At least 3 tools** — 5 tools are implemented: Calculator, EMI Calculator,
  SIP Calculator, Savings Goal, Budget Planner (`tools/`).
- **Agent automatically selects tools** — the system prompt instructs the LLM to
  always call a tool for numerical work; `app.py` surfaces which tool(s) were
  used under a "🔧 Tools used for this answer" expander for transparency.
- **Streamlit deployment + 5 demo queries** — `app.py` includes 5 one-click
  example queries matching the assignment brief.

## Project structure

```
personal-finance-agent/
├── app.py                 # Streamlit UI
├── agent.py                # Agent + system prompt + provider switch
├── requirements.txt
├── assets/
│   └── hero_banner.png
└── tools/
    ├── __init__.py          # ALL_TOOLS registry
    ├── calculator.py
    ├── emi.py
    ├── sip.py
    ├── savings_goal.py
    └── budget.py
```

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

Then open the sidebar, choose **OpenAI** or **DeepSeek** as the model provider,
paste the matching API key, and start chatting or click one of the example
queries.

## Getting API keys

- OpenAI: https://platform.openai.com/api-keys
- DeepSeek: https://platform.deepseek.com/api_keys

## Notes

- This is educational content, not financial advice.
- Conversation memory is per-session (`InMemorySaver`); clearing the chat or
  reloading the app starts a fresh thread.
