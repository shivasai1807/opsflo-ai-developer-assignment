"""Web app for both tasks: the maintenance agent and the document assistant."""

import logging
import os
import threading

import streamlit as st
from dotenv import load_dotenv

from task_loader import PROJECT_DIR, TASK_1_DIR, TASK_4_DIR, load_task

logger = logging.getLogger(__name__)

MAX_INPUT_LENGTH = 2000
GEMINI_ERROR = (
    "Gemini could not answer right now. The free tier has per-minute and daily "
    "limits, so wait a minute and try again. If it keeps failing, check the API key."
)


def has_api_key():
    """Find the key in the environment, the local .env file or Streamlit secrets."""
    load_dotenv(PROJECT_DIR / ".env")
    if not os.environ.get("GEMINI_API_KEY"):
        try:
            os.environ["GEMINI_API_KEY"] = st.secrets["GEMINI_API_KEY"]
        except (FileNotFoundError, KeyError):
            return False
    return bool(os.environ["GEMINI_API_KEY"].strip())


@st.cache_resource(show_spinner="Starting the maintenance agent...")
def load_agent():
    return load_task(TASK_1_DIR, ["classifier", "database"])


@st.cache_resource(show_spinner="Preparing the documents. The first start takes longer...")
def load_assistant():
    """Load Task 4 and rebuild its vector database once per server start."""
    modules = load_task(TASK_4_DIR, ["main", "ingest"])
    modules["ingest"].ingest()
    return modules["main"]


@st.cache_resource
def query_lock():
    """Visitors share one log file, so questions are answered one at a time."""
    return threading.Lock()


def show_agent():
    st.subheader("Classify a maintenance complaint")
    st.caption("Example: Motor wiring is damaged and sparking")

    with st.form("complaint_form"):
        complaint = st.text_area("Complaint", max_chars=MAX_INPUT_LENGTH).strip()
        submitted = st.form_submit_button("Classify", type="primary")

    if submitted:
        st.session_state.pop("agent_result", None)
        if not complaint:
            st.warning("Type a complaint first.")
            return
        try:
            agent = load_agent()
            with st.spinner("Classifying..."):
                result = agent["classifier"].classify_complaint(complaint)
            record_id = agent["database"].save_complaint(complaint, result)
        except Exception as error:
            if type(error).__name__ == "ClassificationError":
                logger.error("Classification failed: %s", error)
                st.error(f"{GEMINI_ERROR} Nothing was saved.")
            else:
                logger.exception("Task 1 failed")
                st.error("Something went wrong and the complaint may not be saved.")
            return
        st.session_state["agent_result"] = {
            "id": record_id,
            "output": {"complaint": complaint, **result.model_dump()},
        }

    saved = st.session_state.get("agent_result")
    if saved:
        output = saved["output"]
        category, priority = st.columns(2)
        category.metric("Category", output["category"])
        priority.metric("Priority", output["priority"])
        st.markdown("**Reason**")
        st.text(output["reason"])
        st.markdown("**JSON result**")
        st.json(output)
        st.success(f"Saved to SQLite with ID {saved['id']}.")


def show_assistant():
    st.subheader("Ask the maintenance documents")
    st.caption(
        "Covers conveyor belts, electric motors, hydraulic pumps, sensors and safety. "
        "Example: How often should motor bearings be greased?"
    )

    with st.form("question_form"):
        question = st.text_input("Question", max_chars=MAX_INPUT_LENGTH).strip()
        submitted = st.form_submit_button("Ask", type="primary")

    if submitted:
        st.session_state.pop("assistant_result", None)
        if not question:
            st.warning("Type a question first.")
            return
        try:
            assistant = load_assistant()
        except Exception:
            logger.exception("Could not prepare the documents")
            st.error("The documents could not be prepared. Try again in a minute.")
            return
        try:
            with st.spinner("Searching the documents..."), query_lock():
                result = assistant.answer_question(question)
        except Exception:
            logger.exception("Task 4 failed")
            st.error(GEMINI_ERROR)
            return
        st.session_state["assistant_result"] = result

    result = st.session_state.get("assistant_result")
    if result:
        st.markdown("**Answer**")
        if result["refused"]:
            st.info(result["answer"])
        else:
            st.markdown(result["answer"])

        st.markdown("**Retrieved chunks**")
        if not result["chunks"]:
            st.write("No chunk was close enough to the question, so Gemini was not called.")
        else:
            st.caption("A lower distance is a closer match.")
        for number, chunk in enumerate(result["chunks"], 1):
            label = f"{number}. {chunk['source']} (distance {chunk['distance']:.3f})"
            with st.expander(label, expanded=number == 1):
                st.text(chunk["text"])


st.set_page_config(page_title="OpsFlo Maintenance Assistant", page_icon="🛠️")
st.title("OpsFlo Maintenance Assistant")

if not has_api_key():
    st.error("GEMINI_API_KEY is not set. Add it to the app's secrets or to your .env file.")
    st.stop()

agent_tab, assistant_tab = st.tabs(["Maintenance agent", "Document assistant"])
with agent_tab:
    show_agent()
with assistant_tab:
    show_assistant()
