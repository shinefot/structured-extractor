import anthropic
import streamlit as st
import json

# ── Page config ────────────────────────────────────────────────
st.set_page_config(
    page_title="Function Calling Extractor",
    page_icon="⚙️",
    layout="wide"
)

st.title("⚙️ Structured Extractor — True Function Calling")
st.caption("Same app as before — but now using Claude's tool use API with enforced schemas")

# ── Define the tools (this is the key difference from Project 2) ──
tools = [
    {
        "name": "extract_job_posting",
        "description": "Extract structured information from a job posting",
        "input_schema": {
            "type": "object",
            "properties": {
                "job_title":        {"type": "string",  "description": "The job title or role"},
                "company":          {"type": "string",  "description": "Company name"},
                "location":         {"type": "string",  "description": "Where the job is based"},
                "salary_min":       {"type": "integer", "description": "Minimum salary as a number"},
                "salary_max":       {"type": "integer", "description": "Maximum salary as a number"},
                "experience_years": {"type": "string",  "description": "Required years of experience"},
                "skills":           {"type": "array", "items": {"type": "string"}, "description": "Required skills"},
                "contact_email":    {"type": "string",  "description": "Application email"},
                "deadline":         {"type": "string",  "description": "Application deadline"},
                "remote":           {"type": "boolean", "description": "True if remote work is offered"}
            },
            "required": ["job_title", "location"]
        }
    },
    {
        "name": "extract_cv",
        "description": "Extract structured information from a CV or resume",
        "input_schema": {
            "type": "object",
            "properties": {
                "full_name":         {"type": "string", "description": "Candidate full name"},
                "email":             {"type": "string", "description": "Email address"},
                "phone":             {"type": "string", "description": "Phone number"},
                "location":          {"type": "string", "description": "Current location"},
                "current_role":      {"type": "string", "description": "Current or most recent job title"},
                "years_experience":  {"type": "integer","description": "Total years of experience"},
                "skills":            {"type": "array", "items": {"type": "string"}, "description": "Technical skills"},
                "education":         {"type": "string", "description": "Highest education qualification"},
                "languages":         {"type": "array", "items": {"type": "string"}, "description": "Languages spoken or programming languages"}
            },
            "required": ["full_name"]
        }
    },
    {
        "name": "extract_email",
        "description": "Extract structured information from an email",
        "input_schema": {
            "type": "object",
            "properties": {
                "sender_name":     {"type": "string",  "description": "Name of the sender"},
                "subject":         {"type": "string",  "description": "Email subject or main topic"},
                "urgency":         {"type": "string",  "enum": ["high", "medium", "low"], "description": "Urgency level"},
                "action_required": {"type": "boolean", "description": "True if action is needed"},
                "action_items":    {"type": "array", "items": {"type": "string"}, "description": "Specific actions requested"},
                "deadline":        {"type": "string",  "description": "Any deadline mentioned"},
                "sentiment":       {"type": "string",  "enum": ["positive", "negative", "neutral"], "description": "Tone of the email"}
            },
            "required": ["sender_name", "subject"]
        }
    }
]

# ── Tool name map ──────────────────────────────────────────────
tool_map = {
    "Job Posting": "extract_job_posting",
    "CV / Resume": "extract_cv",
    "Email":       "extract_email"
}

# ── The extraction function — TRUE function calling ────────────
def extract_with_function_calling(text, extraction_type):
    client = anthropic.Anthropic()

    # We pass the tools to Claude — it decides which one to call
    response = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=1000,
        tools=tools,
        # This forces Claude to use a tool — it CANNOT return plain text
        tool_choice={"type": "tool", "name": tool_map[extraction_type]},
        messages=[{
            "role": "user",
            "content": f"Extract all information from this {extraction_type}:\n\n{text}"
        }]
    )

    # Claude returns a tool_use block — not text
    # This is the fundamental difference from Project 2
    for block in response.content:
        if block.type == "tool_use":
            return block.name, block.input  # block.input is already a dict — not text!

    return None, {}

# ── Sample texts ───────────────────────────────────────────────
samples = {
    "Job Posting": """We're hiring a Senior Product Manager to join our fast-growing fintech startup in London!

You'll need 5+ years of PM experience, ideally in financial services. Strong skills in SQL, Jira, and data analysis essential. Experience with agile teams a must.

Salary: £80,000 - £100,000 depending on experience, plus equity.

Remote-friendly (2 days in office per week). Apply by June 30th to careers@fintechco.com""",

    "CV / Resume": """Sarah Chen | sarah.chen@email.com | 07700 900123 | London, UK

Senior Software Engineer with 7 years experience building scalable web applications.

Current Role: Senior Engineer at TechCorp (2021-present)

Skills: Python, JavaScript, React, PostgreSQL, AWS, Docker, Kubernetes

Education: BSc Computer Science, University of Edinburgh (2017)

Languages: English (native), Mandarin (fluent)""",

    "Email": """From: James Wilson
Subject: URGENT - Client presentation rescheduled

Hi team,

Just heard from Acme Corp that they need to move our Thursday presentation to Wednesday at 2pm.

I need everyone to:
1. Confirm they can attend Wednesday
2. Send me updated slides by Tuesday noon
3. Review the updated proposal I'm sending separately

This is our biggest client of the quarter so please prioritise.

James"""
}

# ── UI ─────────────────────────────────────────────────────────
col1, col2 = st.columns(2)

with col1:
    st.subheader("Input")

    extraction_type = st.selectbox(
        "What type of text is this?",
        ["Job Posting", "CV / Resume", "Email"]
    )

    if st.button("Load sample text"):
        st.session_state.sample_text_2b = samples[extraction_type]

    text_input = st.text_area(
        "Paste your text here",
        value=st.session_state.get("sample_text_2b", ""),
        height=300
    )

    extract_btn = st.button("Extract →", type="primary")

with col2:
    st.subheader("Extracted Data")

    if extract_btn and text_input:
        with st.spinner("Claude is calling the tool..."):
            tool_name, result = extract_with_function_calling(text_input, extraction_type)

        if tool_name:
            # Show which tool Claude called
            st.caption(f"✓ Claude called: `{tool_name}()`")
            st.divider()

            # Show the raw typed data — these are real Python types, not text
            st.subheader("Raw tool output")
            st.code(json.dumps(result, indent=2), language="json")

            # Show type information — this is the key difference
            st.divider()
            st.subheader("Data types — guaranteed by the schema")
            for key, value in result.items():
                col_a, col_b, col_c = st.columns([1, 1, 1])
                with col_a:
                    st.write(f"**{key}**")
                with col_b:
                    st.write(str(value))
                with col_c:
                    # Show the actual Python type
                    python_type = type(value).__name__
                    if python_type == "str":
                        st.caption("📝 string")
                    elif python_type == "int":
                        st.caption("🔢 integer")
                    elif python_type == "bool":
                        st.caption("✅ boolean")
                    elif python_type == "list":
                        st.caption("📋 list")
    elif extract_btn:
        st.warning("Paste some text first.")
    else:
        st.info("← Paste text and click Extract")