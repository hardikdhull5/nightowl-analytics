from components.nightowl_ui import *
from src.ai_assistant import answer_question

setup("NIGHTOWL Assistant")
heading(
    "07",
    "DECISION SUPPORT",
    "Ask the NIGHTOWL analyst",
    "Answers are grounded in reproducible project reports; no external API key is required."
)

question = st.text_input(
    "Your question",
    placeholder="Is night delivery profitable? What should the CFO do?"
)

if st.button("Analyse", type="primary") and question.strip():
    answer = answer_question(question)
    st.markdown("---")
    st.markdown(answer)

st.caption(
    "This is a deterministic, report-grounded assistant—not a generative AI model. "
    "Unsupported questions are identified rather than answered with invented metrics."
)
