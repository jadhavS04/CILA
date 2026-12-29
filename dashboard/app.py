import streamlit as st
import requests

st.set_page_config(page_title="CILA Research Console", page_icon="🧠", layout="wide")
st.title("CILA · Research Console")
st.caption("Teacher observations are attributed. Training use requires policy eligibility and human review.")
with st.sidebar:
    api = st.text_input("API URL", "http://127.0.0.1:8000")
    api_key = st.text_input("API key (optional in local development)", type="password")
headers = {"X-API-Key": api_key} if api_key else {}

def request(method, path, **kwargs):
    return requests.request(method, api.rstrip("/") + path, headers=headers, timeout=180, **kwargs)

col1, col2 = st.columns(2)
with col1:
    if st.button("Check service"):
        try: st.success(request("GET", "/health/ready").json())
        except Exception as exc: st.error(str(exc))
with col2:
    if st.button("Load provider registry"):
        try: st.session_state.providers = request("GET", "/v1/providers").json()
        except Exception as exc: st.error(str(exc))
for provider in st.session_state.get("providers", []):
    st.write(f"**{provider['name']}** · `{provider['model']}` · policy `{provider['training_policy']}` · enabled={provider['enabled']}")

st.divider()
st.subheader("Create a teacher run")
question = st.text_area("Question", height=120, placeholder="Enter a research prompt. Do not submit private or sensitive data.")
if st.button("Query enabled teachers", type="primary", disabled=not question.strip()):
    try:
        response = request("POST", "/v1/learn", json={"question": question})
        if response.ok:
            data = response.json(); st.session_state.current_record = data["record_id"]
            st.success(f"Created pending record: {data['record_id']}")
            for item in data["outputs"]:
                with st.expander(f"{item['provider']} · {item['model']} · {item['policy']}"):
                    st.caption(f"Training eligible: {item['training_eligible']} · latency: {item['latency_ms']} ms")
                    st.write(item["text"] or f"Unavailable: {item['error']}")
        else: st.error(response.text)
    except Exception as exc: st.error(str(exc))

st.divider()
st.subheader("Review knowledge records")
if st.button("Refresh records"):
    try: st.session_state.records = request("GET", "/v1/records").json()
    except Exception as exc: st.error(str(exc))
for item in st.session_state.get("records", []):
    if item["status"] != "pending_review": continue
    with st.expander(f"Pending · {item['id']}"):
        try:
            detail = request("GET", f"/v1/records/{item['id']}").json()
            st.write(detail["question"])
            selectable = {o["id"]: o for o in detail["observations"] if o["training_eligible"] and o["text"]}
            st.write("Training-eligible observations:")
            selected = st.multiselect("Choose sources actually used in your curated answer", list(selectable),
                                      format_func=lambda oid: f"{selectable[oid]['provider']} · {selectable[oid]['model']}", key=f"src-{item['id']}")
            answer = st.text_area("Human-curated answer (do not paste restricted-source material)", key=f"ans-{item['id']}")
            reviewer = st.text_input("Reviewer", "maintainer", key=f"rev-{item['id']}")
            if st.button("Approve for training export", key=f"approve-{item['id']}", disabled=not selected or not answer.strip()):
                result = request("POST", f"/v1/records/{item['id']}/review", json={"decision":"approve", "curated_answer":answer,
                    "source_observation_ids":selected, "reviewer":reviewer})
                st.success(result.json()) if result.ok else st.error(result.text)
            if st.button("Reject", key=f"reject-{item['id']}"):
                result = request("POST", f"/v1/records/{item['id']}/review", json={"decision":"reject", "reviewer":reviewer})
                st.success(result.json()) if result.ok else st.error(result.text)
        except Exception as exc: st.error(str(exc))

st.divider()
st.subheader("Export approved dataset")
if st.button("Download approved JSONL"):
    try:
        response = request("GET", "/v1/datasets/export")
        if response.ok: st.download_button("Save approved dataset", response.content,
            file_name="cila-approved.jsonl", mime="application/x-ndjson")
        else: st.error(response.text)
    except Exception as exc: st.error(str(exc))
