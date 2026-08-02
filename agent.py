from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langgraph.checkpoint.memory import InMemorySaver
from tools import ALL_TOOLS

# LLM requirement: the agent can run on either OpenAI/GPT-4o-mini or the
# DeepSeek API — selectable at runtime via the `provider` argument below
# (wired to the Streamlit sidebar in app.py).

SYSTEM_PROMPT = """
You are a Personal Finance calculation assistant.

Use a tool for every numerical calculation. Do not calculate EMI, SIP, percentages,
savings goals, or budget allocations mentally.

Convert Indian Lakh to 100000 and Crore to 10000000.
Pass interest and return rates as percentages: 8 means 8%.

For SIP calculations, assume:
- contributions are made at the end of each month
- returns are compounded monthly

If a savings goal does not specify an expected return, use 0%.

Explain the assumptions and present the tool result clearly.
This is educational content and should not be considered financial advice.
Always consult a financial advisor for personalized guidance.
"""


# Models available per provider (shown in the Streamlit sidebar)
PROVIDER_MODELS = {
    "openai": "openai:gpt-4o-mini",
    "deepseek": "deepseek:deepseek-chat",
}


def build_agent(checkpointer=None, provider: str = "openai", api_key: str | None = None):
    """
    Builds and returns the LangChain personal-finance agent.

    Args:
        checkpointer: Optional LangGraph checkpointer for conversation memory.
        provider: Either "openai" or "deepseek". Determines which chat model
            backs the agent.
        api_key: The API key for the chosen provider. Passed directly to the
            chat model constructor (rather than only relying on an
            OPENAI_API_KEY / DEEPSEEK_API_KEY environment variable), so a
            freshly-entered key always takes effect immediately.
    """
    if checkpointer is None:
        checkpointer = InMemorySaver()

    model_id = PROVIDER_MODELS.get(provider, PROVIDER_MODELS["openai"])

    model_kwargs = {}
    if api_key:
        # init_chat_model forwards unknown kwargs to the underlying chat
        # model class, both ChatOpenAI and ChatDeepSeek accept `api_key`.
        model_kwargs["api_key"] = api_key.strip()

    chat_model = init_chat_model(model_id, **model_kwargs)

    return create_agent(
        model=chat_model,
        tools=ALL_TOOLS,
        system_prompt=SYSTEM_PROMPT,
        checkpointer=checkpointer,
    )
