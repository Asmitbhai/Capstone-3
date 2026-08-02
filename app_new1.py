import base64
import os
import uuid
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

from agent import build_agent

# --------------------------------------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------------------------------------
st.set_page_config(
    page_title="FinBuddy — Personal Finance AI Agent",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded",
)

ASSETS_DIR = Path(__file__).parent / "assets"
HERO_IMAGE = ASSETS_DIR / "hero_banner.jpg"


def img_to_b64(path: Path) -> str:
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()


def scroll_to_bottom():
    """Smooth-scroll the page down so a freshly generated answer is visible
    without the user having to manually scroll to find it."""
    components.html(
        """
        <script>
            function scrollToBottom() {
                const doc = window.parent.document;
                const main = doc.querySelector('section.main');
                if (main) { main.scrollTo({top: main.scrollHeight, behavior: 'smooth'}); }
                doc.body.scrollTo({top: doc.body.scrollHeight, behavior: 'smooth'});
                window.parent.scrollTo({top: doc.body.scrollHeight, behavior: 'smooth'});
            }
            scrollToBottom();
            setTimeout(scrollToBottom, 150);
            setTimeout(scrollToBottom, 400);
        </script>
        """,
        height=0,
    )


HERO_B64 = img_to_b64(HERO_IMAGE) if HERO_IMAGE.exists() else None

# Background: layered color gradients on top of the hero photo (or plain
# gradients if the image is missing), used as a full-page backdrop instead
# of a separate boxed banner.
if HERO_B64:
    APP_BACKGROUND = f"""
        radial-gradient(circle at 15% 0%, rgba(124, 108, 255, 0.30) 0%, transparent 42%),
        radial-gradient(circle at 85% 15%, rgba(255, 107, 157, 0.22) 0%, transparent 48%),
        radial-gradient(circle at 50% 100%, rgba(76, 230, 176, 0.18) 0%, transparent 55%),
        linear-gradient(160deg, rgba(14,14,26,0.93) 0%, rgba(20,30,52,0.90) 45%, rgba(10,15,30,0.95) 100%),
        url("data:image/jpeg;base64,{HERO_B64}")
    """
else:
    APP_BACKGROUND = """
        radial-gradient(circle at 15% 0%, rgba(124, 108, 255, 0.25) 0%, transparent 40%),
        radial-gradient(circle at 85% 15%, rgba(255, 107, 157, 0.18) 0%, transparent 45%),
        radial-gradient(circle at 50% 100%, rgba(76, 230, 176, 0.16) 0%, transparent 50%),
        linear-gradient(160deg, #10101e 0%, #16213a 45%, #0c1224 100%)
    """


# --------------------------------------------------------------------------------
# STYLES
# --------------------------------------------------------------------------------
CSS = """
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&family=Inter:wght@400;500;600&display=swap');

html, body, [class*="css"]  {
    font-family: 'Inter', sans-serif;
    color: #f5f7fa;
}

/* Force Poppins on every Streamlit heading (h1-h6), not just our custom divs */
h1, h2, h3, h4, h5, h6,
.stMarkdown h1, .stMarkdown h2, .stMarkdown h3,
.stMarkdown h4, .stMarkdown h5, .stMarkdown h6 {
    font-family: 'Poppins', 'Inter', sans-serif !important;
    color: #ffffff !important;
    font-weight: 700 !important;
}

/* Bright, high-contrast text EVERYWHERE — universal, so nothing slips through
   with Streamlit's default light-theme colors on inner elements */
div[data-testid="stMarkdownContainer"],
div[data-testid="stMarkdownContainer"] * ,
.stChatMessage,
.stChatMessage *,
div[data-testid="stChatMessageContent"],
div[data-testid="stChatMessageContent"] *,
div[data-testid="stExpander"],
div[data-testid="stExpander"] *,
div[data-testid="stAlert"],
div[data-testid="stAlert"] * {
    color: #f5f7fa !important;
    background-color: transparent !important;
}

/* Chat bubble + expander containers themselves need an actual (dark) fill,
   not transparent, otherwise they inherit the page background oddly */
.stChatMessage {
    background: rgba(15, 18, 32, 0.6) !important;
}
div[data-testid="stExpander"] {
    background: rgba(255,255,255,0.06) !important;
    border-radius: 12px !important;
    border: 1px solid rgba(255,255,255,0.10) !important;
}
div[data-testid="stAlert"] {
    background: rgba(255,255,255,0.08) !important;
    border-radius: 12px !important;
}

/* Code / inline-code / blockquotes inside answers */
.stChatMessage code, div[data-testid="stMarkdownContainer"] code {
    background: rgba(0,0,0,0.4) !important;
    color: #7fd8ff !important;
}
.stChatMessage pre, div[data-testid="stMarkdownContainer"] pre {
    background: rgba(0,0,0,0.4) !important;
}
.stChatMessage a, div[data-testid="stMarkdownContainer"] a {
    color: #9ad4ff !important;
}

.stChatMessage strong, .stChatMessage b { color: #ffffff !important; }

/* Markdown tables (the agent often replies with a table) */
div[data-testid="stMarkdownContainer"] table {
    border-collapse: collapse;
    width: 100%;
    margin: 0.4rem 0;
}
div[data-testid="stMarkdownContainer"] th {
    background: rgba(124, 108, 255, 0.25) !important;
    color: #ffffff !important;
    font-weight: 700 !important;
    padding: 8px 12px !important;
    border: 1px solid rgba(255,255,255,0.12);
}
div[data-testid="stMarkdownContainer"] td {
    color: #f5f7fa !important;
    padding: 8px 12px !important;
    border: 1px solid rgba(255,255,255,0.10);
}

#MainMenu, footer {visibility: hidden;}

.stApp {
    background-image: __APP_BACKGROUND__;
    background-size: cover;
    background-position: center;
    background-attachment: fixed;
    background-repeat: no-repeat;
}

.block-container {
    padding-top: 1.5rem;
    max-width: 1150px;
    background: rgba(10, 12, 22, 0.55);
    backdrop-filter: blur(10px);
    border-radius: 24px;
    border: 1px solid rgba(255,255,255,0.06);
    padding-left: 2.2rem;
    padding-right: 2.2rem;
    padding-bottom: 2rem;
}

/* ---------------- PAGE HEADER (replaces the old boxed hero banner) ---------------- */
.page-header {
    padding: 1.6rem 0.2rem 1.2rem 0.2rem;
    margin-bottom: 0.6rem;
    border-bottom: 1px solid rgba(255,255,255,0.10);
}
.hero-badge {
    display: inline-block;
    width: fit-content;
    background: linear-gradient(90deg, rgba(124,108,255,0.35), rgba(255,107,157,0.3));
    color: #ffffff;
    border: 1px solid rgba(159, 140, 255, 0.6);
    padding: 4px 14px;
    border-radius: 999px;
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.04em;
    margin-bottom: 0.7rem;
    backdrop-filter: blur(4px);
}
.hero-title {
    font-family: 'Poppins', sans-serif !important;
    font-weight: 800 !important;
    font-size: 2.2rem;
    color: #ffffff !important;
    line-height: 1.15;
    margin: 0;
    text-shadow: 0 2px 12px rgba(0,0,0,0.5);
}
.hero-title span {
    color: #ff9ecf; /* fallback if gradient clip isn't supported */
    background: linear-gradient(90deg, #a89bff, #ff9ecf, #7fe8c4);
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
}
.hero-sub {
    color: #eef1f6;
    font-size: 0.96rem;
    margin-top: 0.5rem;
    max-width: 640px;
    text-shadow: 0 1px 8px rgba(0,0,0,0.5);
}

/* ---------------- CARDS ---------------- */
.concept-card {
    background: rgba(255,255,255,0.07);
    border: 1px solid rgba(255,255,255,0.09);
    border-left: 4px solid var(--accent, #7c6cff);
    border-radius: 14px;
    padding: 14px 16px;
    margin-bottom: 10px;
    transition: 0.15s ease;
}
.concept-card:hover {
    border-color: var(--accent, #7c6cff);
    border-left-color: var(--accent, #7c6cff);
    background: rgba(255,255,255,0.11);
}
.concept-title {
    font-weight: 700;
    color: #ffffff;
    font-size: 0.95rem;
    margin-bottom: 2px;
}
.concept-formula {
    font-family: 'JetBrains Mono', monospace;
    background: rgba(0,0,0,0.35);
    color: var(--accent, #7fd8ff);
    padding: 3px 8px;
    border-radius: 6px;
    font-size: 0.78rem;
    display: inline-block;
    margin: 4px 0 6px 0;
}
.concept-desc {
    color: #d7dee6;
    font-size: 0.82rem;
    line-height: 1.45;
}

/* ---------------- CHAT ---------------- */
.stChatMessage {
    background: rgba(15, 18, 32, 0.55) !important;
    border: 1px solid rgba(124, 108, 255, 0.25);
    border-radius: 14px !important;
}
.stChatMessage:has(div[data-testid="stChatMessageAvatarUser"]) {
    border-color: rgba(255, 107, 157, 0.3);
}

div[data-testid="stChatInput"] {
    background-color: transparent !important;
    border-radius: 14px !important;
    border: 1px solid rgba(124, 108, 255, 0.35) !important;
}
div[data-testid="stChatInput"] > div,
div[data-testid="stChatInput"] div[data-baseweb="textarea"],
div[data-testid="stChatInput"] div[data-baseweb="base-input"],
div[data-testid="stChatInput"] textarea,
div[data-testid="stChatInputTextArea"] {
    background-color: transparent !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    caret-color: #ffffff !important;
}
div[data-testid="stChatInput"] textarea::placeholder {
    color: #c9cdd6 !important;
    -webkit-text-fill-color: #c9cdd6 !important;
    opacity: 1 !important;
}

/* ---------------- TAB BLURB / CAPTION TEXT ---------------- */
div[data-testid="stCaptionContainer"],
div[data-testid="stCaptionContainer"] p {
    color: #f4c542 !important;
    opacity: 1 !important;
}

/* ---------------- BUTTONS (real Streamlit DOM target, not a wrapper div) ---------------- */
div[data-testid="stButton"] button {
    border-radius: 12px !important;
    border: 1px solid rgba(124, 108, 255, 0.45) !important;
    background: linear-gradient(135deg, rgba(124,108,255,0.35), rgba(255,107,157,0.28)) !important;
    color: #ffffff !important;
    font-weight: 600 !important;
    transition: 0.15s ease;
}
div[data-testid="stButton"] button p {
    color: #ffffff !important;
}
div[data-testid="stButton"] button:hover {
    border-color: #ff6b9d !important;
    background: linear-gradient(135deg, rgba(124,108,255,0.55), rgba(255,107,157,0.42)) !important;
    color: #ffffff !important;
}

.st-key-example-buttons div[data-testid="stButton"] button {
    height: 74px;
    font-size: 0.85rem !important;
    line-height: 1.35 !important;
    text-align: left !important;
    white-space: normal !important;
    padding: 10px 14px !important;
    display: flex !important;
    align-items: center !important;
    justify-content: flex-start !important;
}

section[data-testid="stSidebar"] {
    background: rgba(6, 10, 20, 0.92);
    border-right: 1px solid rgba(255,255,255,0.06);
}

/* ---------------- TABS ---------------- */
.stTabs [data-baseweb="tab-list"] {
    gap: 4px;
    background: rgba(255,255,255,0.05);
    padding: 6px;
    border-radius: 14px;
    border: 1px solid rgba(255,255,255,0.08);
}
.stTabs [data-baseweb="tab"] {
    height: auto;
    padding: 8px 16px;
    border-radius: 10px !important;
    color: #d7dee6 !important;
    font-weight: 600;
    background: transparent !important;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, rgba(124,108,255,0.45), rgba(255,107,157,0.35)) !important;
    color: #ffffff !important;
}
.stTabs [data-baseweb="tab-highlight"] { display: none; }
.stTabs [data-baseweb="tab-border"] { display: none; }
"""

st.markdown(
    f"<style>{CSS.replace('__APP_BACKGROUND__', APP_BACKGROUND)}</style>",
    unsafe_allow_html=True,
)

# --------------------------------------------------------------------------------
# PAGE HEADER (slim header instead of a boxed hero banner — the photo is now
# the full-page background set above)
# --------------------------------------------------------------------------------
st.markdown(
    """
    <div class="page-header">
        <div class="hero-badge">🤖 LANGCHAIN · TOOL-CALLING AGENT</div>
        <p class="hero-title">Fin<span>Buddy</span> — Your Personal Finance AI Agent</p>
        <p class="hero-sub">
            Ask about EMIs, SIP returns, savings goals, or a monthly budget —
            every number is computed by a dedicated tool, never guessed by the LLM.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# --------------------------------------------------------------------------------
# TAB DEFINITIONS — one tab per tool, each with its own examples + chat thread
# --------------------------------------------------------------------------------
TABS = [
    {
        "key": "calculator",
        "label": "🧮 Calculator",
        "blurb": "Plain arithmetic — %, ₹, commas handled automatically.",
        "examples": [
            "What is 20% of ₹85,000?",
            "What is (12500 + 3400) × 3?",
        ],
        "placeholder": "Ask a quick calculation...",
    },
    {
        "key": "emi",
        "label": "🏦 EMI Calculator",
        "blurb": "Monthly loan installment, total payment & total interest.",
        "examples": [
            "Calculate EMI for a ₹10 lakh loan at 8% interest for 20 years",
            "What's the EMI for a ₹5 lakh car loan at 9.5% for 5 years?",
        ],
        "placeholder": "Ask about a loan EMI...",
    },
    {
        "key": "sip",
        "label": "📈 SIP Calculator",
        "blurb": "Future value of a monthly SIP investment.",
        "examples": [
            "If I invest ₹7000 monthly for 15 years at 10% return, what's the future value?",
            "How much will I get if I invest ₹3000 per month for 5 years at 8% return?",
        ],
        "placeholder": "Ask about a SIP investment...",
    },
    {
        "key": "savings_goal",
        "label": "🎯 Savings Goal",
        "blurb": "Monthly deposit needed to hit a target corpus.",
        "examples": [
            "How much should I invest monthly to reach ₹50 lakhs in 10 years at 10% return?",
            "I want ₹20 lakh in 8 years with no growth assumed — how much per month?",
        ],
        "placeholder": "Ask about a savings goal...",
    },
    {
        "key": "budget",
        "label": "📊 Budget Planner",
        "blurb": "50-30-20 split of your monthly income.",
        "examples": [
            "Create a budget plan for a monthly income of ₹90,000",
            "Split a ₹1,20,000 monthly income into needs, wants, and savings",
        ],
        "placeholder": "Ask about a monthly budget...",
    },
]

# Per-tab session state: independent chat history + memory thread for each tool
if "tab_state" not in st.session_state:
    st.session_state.tab_state = {
        t["key"]: {"messages": [], "thread_id": str(uuid.uuid4())} for t in TABS
    }

# --------------------------------------------------------------------------------
# SIDEBAR — SETTINGS + "HOW IT WORKS"
# --------------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### ⚙️ Settings")

    provider_label = st.selectbox(
        "Model provider",
        options=["OpenAI (gpt-4o-mini)", "DeepSeek (deepseek-chat)"],
        help="Pick which LLM powers the agent's tool-selection reasoning.",
    )
    provider = "openai" if provider_label.startswith("OpenAI") else "deepseek"

    if provider == "openai":
        api_key_input = st.text_input(
            "OpenAI API Key",
            type="password",
            placeholder="sk-...",
            value=os.environ.get("OPENAI_API_KEY", ""),
            help="Needed because the agent calls gpt-4o-mini to decide which tool to use.",
        ).strip()
        if api_key_input:
            os.environ["OPENAI_API_KEY"] = api_key_input
        active_key = api_key_input
    else:
        api_key_input = st.text_input(
            "DeepSeek API Key",
            type="password",
            placeholder="sk-...",
            value=os.environ.get("DEEPSEEK_API_KEY", ""),
            help="Needed because the agent calls deepseek-chat to decide which tool to use.",
        ).strip()
        if api_key_input:
            os.environ["DEEPSEEK_API_KEY"] = api_key_input
        active_key = api_key_input

    if st.button("🗑️ Clear all conversations", use_container_width=True):
        st.session_state.tab_state = {
            t["key"]: {"messages": [], "thread_id": str(uuid.uuid4())} for t in TABS
        }
        st.rerun()

    st.markdown("---")
    st.markdown("### 🧠 How each tool works")

    concepts = [
        {
            "title": "🧮 Calculator",
            "formula": "( ) + − × ÷ **",
            "accent": "#7c6cff",
            "desc": "A safe Python-AST expression evaluator (no eval()). Handles ₹ symbols, commas, and % signs "
                    "directly, so 'What is 20% of ₹85,000' resolves to (20/100)*85000 without the LLM doing the arithmetic.",
        },
        {
            "title": "🏦 EMI Calculator",
            "formula": "EMI = P·r·(1+r)ⁿ / ((1+r)ⁿ − 1)",
            "accent": "#ff6b9d",
            "desc": "P = loan principal, r = monthly interest rate (annual%/12/100), n = tenure in months. "
                    "Also returns total payment and total interest over the loan.",
        },
        {
            "title": "📈 SIP Calculator",
            "formula": "FV = P·((1+r)ⁿ − 1) / r",
            "accent": "#4ce6b0",
            "desc": "P = monthly investment, r = monthly return rate, n = number of months. Assumes contributions "
                    "at month-end and monthly compounding, as instructed in the agent's system prompt.",
        },
        {
            "title": "🎯 Savings Goal",
            "formula": "M = Target·r / ((1+r)ⁿ − 1)",
            "accent": "#ffb84c",
            "desc": "Inverts the SIP formula to solve for the monthly deposit (M) needed to reach a target corpus. "
                    "If no return rate is given, the agent assumes 0% (simple division).",
        },
        {
            "title": "📊 Budget Planner (50-30-20)",
            "formula": "Needs 50% · Wants 30% · Savings 20%",
            "accent": "#7fd8ff",
            "desc": "Splits monthly income using the classic 50-30-20 rule — Needs, Wants, and Savings — "
                    "and formats each bucket in Indian Rupees.",
        },
    ]

    for c in concepts:
        st.markdown(
            f"""
            <div class="concept-card" style="--accent: {c['accent']};">
                <div class="concept-title">{c['title']}</div>
                <div class="concept-formula">{c['formula']}</div>
                <div class="concept-desc">{c['desc']}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("---")
    st.caption("⚠️ Educational demo only — not financial advice. Always consult a licensed advisor.")

@st.cache_resource(show_spinner=False)
def get_agent(_provider: str, _api_key: str):
    """Cached so the agent graph is only rebuilt when the provider or key changes."""
    return build_agent(provider=_provider, api_key=_api_key)


def render_tab(tab: dict):
    key = tab["key"]
    state = st.session_state.tab_state[key]

    st.caption(tab["blurb"])

    example_clicked = None
    cols = st.columns(len(tab["examples"]), gap="medium")
    for i, ex in enumerate(tab["examples"]):
        with cols[i]:
            if st.button(ex, key=f"ex_{key}_{i}", use_container_width=True):
                example_clicked = ex

    st.markdown("<br/>", unsafe_allow_html=True)

    # Chat history for this tab only
    for msg in state["messages"]:
        avatar = "🧑‍💼" if msg["role"] == "user" else "🤖"
        with st.chat_message(msg["role"], avatar=avatar):
            st.markdown(msg["content"])

    user_query = st.chat_input(tab["placeholder"], key=f"chat_input_{key}")
    if example_clicked:
        user_query = example_clicked

    if user_query:
        if not active_key:
            provider_name = "OpenAI" if provider == "openai" else "DeepSeek"
            st.error(f"Please add your {provider_name} API key in the sidebar before chatting.")
            return

        state["messages"].append({"role": "user", "content": user_query})
        with st.chat_message("user", avatar="🧑‍💼"):
            st.markdown(user_query)

        with st.chat_message("assistant", avatar="🤖"):
            placeholder = st.empty()
            placeholder.markdown("_Thinking, picking the right tool..._")
            scroll_to_bottom()  # jump down immediately so the "Thinking..." state is visible
            try:
                agent = get_agent(provider, active_key)
                config = {"configurable": {"thread_id": state["thread_id"]}}
                result = agent.invoke(
                    {"messages": [{"role": "user", "content": user_query}]},
                    config=config,
                )
                final_message = result["messages"][-1]
                answer = getattr(final_message, "content", None) or final_message.get("content", "")

                # Surface which tools were used, for transparency
                tool_calls_used = []
                for m in result["messages"]:
                    calls = getattr(m, "tool_calls", None)
                    if calls:
                        tool_calls_used.extend([c["name"] for c in calls])

                placeholder.markdown(answer)
                if tool_calls_used:
                    with st.expander("🔧 Tools used for this answer"):
                        st.write(", ".join(sorted(set(tool_calls_used))))

                state["messages"].append({"role": "assistant", "content": answer})
            except Exception as e:
                error_text = str(e)
                if "401" in error_text or "authentication" in error_text.lower() or "invalid" in error_text.lower():
                    get_agent.clear()  # drop the bad cached agent so a corrected key rebuilds it
                    provider_name = "OpenAI" if provider == "openai" else "DeepSeek"
                    placeholder.error(
                        f"❌ {provider_name} rejected this API key. Double-check that you copied the "
                        f"full key (no extra spaces/newline) from your {provider_name} account, and that "
                        f"the '{provider_name}' provider is selected to match the key you pasted."
                    )
                else:
                    placeholder.error(f"Something went wrong: {e}")

            # Scroll again now that the final answer/error has replaced the placeholder
            scroll_to_bottom()


# --------------------------------------------------------------------------------
# TABBED UI — each tool gets its own tab with examples + its own chat
# --------------------------------------------------------------------------------
tab_objects = st.tabs([t["label"] for t in TABS])
for tab_obj, tab_def in zip(tab_objects, TABS):
    with tab_obj:
        render_tab(tab_def)