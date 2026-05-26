import anthropic
import streamlit as st
import json

# ── Page config ────────────────────────────────────────────────
st.set_page_config(
    page_title="Structured Extractor",
    page_icon="🔍",
    layout="wide"
)

st.title("🔍 Structured Data Extractor")
st.caption("Paste any messy text — get back clean, structured data powered by Claude")

# ── The extraction function ────────────────────────────────────
def extract_structured_data(text, extraction_type):
    client = anthropic.Anthropic()

    schemas = {
        "Job Posting": {
            "description": "Extract key details from a job posting",
            "fields": {
                "job_title": "The job title or role",
                "company": "Company name if mentioned",
                "location": "Where the job is based",
                "salary_min": "Minimum salary as a number, null if not mentioned",
                "salary_max": "Maximum salary as a number, null if not mentioned",
                "experience_years": "Required years of experience",
                "skills": "List of required skills or technologies",
                "contact_email": "Application email if mentioned",
                "deadline": "Application deadline if mentioned",
                "remote": "True if remote work is mentioned, false otherwise"
            }
        },
        "CV / Resume": {
            "description": "Extract key details from a CV or resume",
            "fields": {
                "full_name": "Candidate's full name",
                "email": "Email address",
                "phone": "Phone number",
                "location": "Current location or city",
                "current_role": "Current or most recent job title",
                "years_experience": "Total years of experience",
                "skills": "List of technical skills",
                "education": "Highest education qualification",
                "languages": "Programming or spoken languages"
            }
        },
        "News Article": {
            "description": "Extract key facts from a news article",
            "fields": {
                "headline": "Main headline or title",
                "date": "Publication date if mentioned",
                "people": "List of people mentioned",
                "organisations": "List of organisations mentioned",
                "locations": "List of locations mentioned",
                "key_facts": "List of 3-5 key facts from the article",
                "sentiment": "Overall tone: positive, negative, or neutral"
            }
        },
        "Email": {
            "description": "Extract key information from an email",
            "fields": {
                "sender_name": "Name of the sender",
                "subject": "Email subject or main topic",
                "urgency": "High, medium, or low urgency",
                "action_required": "True if action is needed, false otherwise",
                "action_items": "List of specific actions requested",
                "deadline": "Any deadline mentioned",
                "sentiment": "Tone of the email: positive, negative, neutral"
            }
        }
    }

    schema = schemas[extraction_type]

    # This is function calling — we tell Claude exactly what shape to return
    prompt = f"""Extract structured information from the following text.
Return ONLY a valid JSON object with exactly these fields:
{json.dumps(schema["fields"], indent=2)}

Rules:
- Use null for any field not found in the text
- For list fields, return an empty list [] if nothing found
- Return ONLY the JSON object, no other text

Text to extract from:
{text}"""

    response = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=1000,
        messages=[{"role": "user", "content": prompt}]
    )

    # Parse the JSON response
    raw = response.content[0].text.strip()
    # Remove markdown code fences if present
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    return json.loads(raw.strip())

# ── UI Layout ──────────────────────────────────────────────────
col1, col2 = st.columns(2)

with col1:
    st.subheader("Input")

    extraction_type = st.selectbox(
        "What type of text is this?",
        ["Job Posting", "CV / Resume", "News Article", "Email"]
    )

    # Sample texts for each type
    samples = {
        "Job Posting": """We're hiring a Senior Product Manager to join our fast-growing fintech startup in London! 

You'll need 5+ years of PM experience, ideally in financial services. Strong skills in SQL, Jira, and data analysis essential. Experience with agile teams a must.

Salary: £80,000 - £100,000 depending on experience, plus equity.

Remote-friendly (2 days in office per week). Apply by June 30th to careers@fintechco.com""",

        "CV / Resume": """Sarah Chen | sarah.chen@email.com | 07700 900123 | London, UK

Senior Software Engineer with 7 years experience building scalable web applications.

Current Role: Senior Engineer at TechCorp (2021-present)
Previously: Engineer at StartupXYZ (2018-2021)

Skills: Python, JavaScript, React, PostgreSQL, AWS, Docker, Kubernetes

Education: BSc Computer Science, University of Edinburgh (2017)

Languages: English (native), Mandarin (fluent)""",

        "News Article": """Bank of England raises interest rates to 5.25%

The Bank of England's Monetary Policy Committee voted yesterday to raise interest rates by 0.25 percentage points to 5.25%, the highest level in 15 years.

Governor Andrew Bailey said the decision was necessary to bring inflation back to the 2% target. UK inflation currently stands at 6.8%.

Markets reacted positively to the news, with the pound strengthening against the dollar. Mortgage holders will see increased monthly payments as a result.""",

        "Email": """From: James Wilson
Subject: URGENT - Client presentation rescheduled

Hi team,

Just heard from Acme Corp that they need to move our Thursday presentation to Wednesday at 2pm. This is a really important deal for us.

I need everyone to:
1. Confirm they can attend Wednesday
2. Send me updated slides by Tuesday noon
3. Review the updated proposal I'm sending separately

This is our biggest client of the quarter so please prioritise. Let me know ASAP if there are any issues.

James"""
    }

    # Load sample button
    if st.button("Load sample text"):
        st.session_state.sample_text = samples[extraction_type]

    text_input = st.text_area(
        "Paste your text here",
        value=st.session_state.get("sample_text", ""),
        height=300,
        placeholder="Paste any job posting, CV, article or email here..."
    )

    extract_btn = st.button("Extract structured data →", type="primary")

with col2:
    st.subheader("Extracted Data")

    if extract_btn and text_input:
        with st.spinner("Claude is extracting..."):
            try:
                result = extract_structured_data(text_input, extraction_type)

                # Show as formatted JSON
                st.code(json.dumps(result, indent=2), language="json")

                # Also show as a clean table
                st.divider()
                st.caption("Same data as a table:")
                for key, value in result.items():
                    if value is not None and value != [] and value != "":
                        col_a, col_b = st.columns([1, 2])
                        with col_a:
                            st.write(f"**{key.replace('_', ' ').title()}**")
                        with col_b:
                            if isinstance(value, list):
                                st.write(", ".join(str(v) for v in value))
                            else:
                                st.write(str(value))

            except Exception as e:
                st.error(f"Error: {e}")
                st.info("Make sure your ANTHROPIC_API_KEY is set correctly.")

    elif extract_btn and not text_input:
        st.warning("Please paste some text first.")
    else:
        st.info("← Paste text and click Extract to see results here")