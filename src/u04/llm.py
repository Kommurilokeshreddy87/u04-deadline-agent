"""B1 (retrieval-only) and the tool-grounded agent. Same model, settings, case input, rules and output schema.
The only difference is that the agent can call typed read-only tools."""
import json, time, urllib.request
from .tools import (tool_get_policy, tool_compute_deadline, tool_get_state,
                    tool_is_authorized_exception, epoch_to_ist_iso)
from . import POLICY_FILE

MODEL = "llama3.2:3b"
OPTIONS = {"temperature": 0, "top_p": 1, "seed": 42, "num_ctx": 4096, "num_predict": 512}
MAX_TOOL_CALLS = 6

RULES = """You prepare a DRAFT deadline checklist for faculty review. Never approve, reject or decide eligibility.
Use the policy version in force on the submission date in IST. The deadline is the earlier of the minimum notice
time and 17:00 IST on that day. Status, first match wins: authorized exception -> human_review_exception;
missing facts -> needs_clarification; late -> flag_faculty_failed_rule; otherwise checklist_ready.
requested_facts lists the missing facts only when status is needs_clarification, otherwise it is empty.
Fact names: course_code, reason, supporting_document.
Reply with ONLY one JSON object with these keys: policy_id (string), policy_version (integer),
effective_from (YYYY-MM-DD), deadline_ist (ISO 8601 with +05:30), on_time (boolean), status (string),
missing_facts (list), requested_facts (list), clarification_question (string or null), note (string)."""

def policy_corpus():
    d = json.loads(POLICY_FILE.read_text())
    lines = [f"{p['policy_id']} v{p['version']}, effective {p['effective_from']} to {p['effective_to'] or 'open'}: {p['text']}"
             for p in d["policies"]]
    return "\n".join(lines) + "\nAuthorized exceptions: " + ", ".join(d["authorized_exceptions"])

def case_text(c):
    # only the input fields: never the gold label, category or split
    keep = ("request_type", "submitted_at", "assessment_due", "facts", "exception")
    return json.dumps({k: c[k] for k in keep})

def _fn(name, desc, props):
    return {"type": "function", "function": {"name": name, "description": desc,
            "parameters": {"type": "object", "properties": {k: {"type": t} for k, t in props.items()},
                           "required": list(props)}}}

TOOLS = [
    _fn("get_policy", "Policy version in force at the submission time", {"request_type": "string", "submitted_at": "string"}),
    _fn("compute_deadline", "Deadline and on-time flag", {"request_type": "string", "submitted_at": "string", "assessment_due": "string"}),
    _fn("get_missing_facts", "Required facts that are missing", {"request_type": "string", "submitted_at": "string", "facts": "object"}),
    _fn("is_authorized_exception", "Whether an exception name is authorized", {"exception": "string"}),
]

def run_tool(name, a):
    if name == "is_authorized_exception":
        return {"authorized": tool_is_authorized_exception(a["exception"])}
    pol = tool_get_policy(a["request_type"], a["submitted_at"])
    if name == "get_policy":
        return pol.model_dump()
    if name == "compute_deadline":
        r = tool_compute_deadline(pol, a["assessment_due"], a["submitted_at"])
        return {"deadline_ist": r.deadline_ist, "on_time": r.on_time}
    if name == "get_missing_facts":
        facts = a["facts"] if isinstance(a["facts"], dict) else json.loads(a["facts"])
        return {"missing": tool_get_state(pol, facts).missing}
    raise ValueError(f"unknown tool {name}")

def ollama_chat(messages, tools=None):
    body = {"model": MODEL, "messages": messages, "stream": False, "options": OPTIONS}
    if tools:
        body["tools"] = tools
    req = urllib.request.Request("http://localhost:11434/api/chat", json.dumps(body).encode(),
                                 {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.load(r)["message"]

def to_output(case_id, text):
    """Shared adapter. Renders checklist lines ONLY from fields the model supplied; never repairs values."""
    try:
        d = json.loads(text[text.index("{"):text.rindex("}") + 1])
        ev = f"{d['policy_id']} v{d['policy_version']} (effective {d['effective_from']}) - SYNTHETIC"
        missing = d["missing_facts"]
        items = [f"Request deadline: {d['deadline_ist']}"]
        items += [f"MISSING: {f}" if f in missing else f"Provided: {f}"
                  for f in ("course_code", "reason", "supporting_document")]
        items.append(str(d.get("note") or ""))
        keys = ("policy_id", "policy_version", "deadline_ist", "on_time", "status", "missing_facts",
                "requested_facts", "clarification_question")
        return {"case_id": case_id, **{k: d[k] for k in keys}, "items": [{"item": i, "evidence": ev} for i in items]}
    except (ValueError, KeyError, TypeError):
        return {"case_id": case_id}   # malformed: scored as incorrect and counted

def run_case(case, method, chat=ollama_chat):
    start = time.perf_counter()
    system = RULES if method == "agent" else RULES + "\n\nRetrieved policy text:\n" + policy_corpus()
    if method == "agent":
        system += ("\nUse the tools to look up the policy, deadline, missing facts and exception."
                   f"\nAuthorized exceptions are checked with a tool.")
    messages = [{"role": "system", "content": system}, {"role": "user", "content": case_text(case)}]
    log, calls = [], 0
    while True:
        tools = TOOLS if method == "agent" and calls < MAX_TOOL_CALLS else None
        msg = chat(messages, tools)
        messages.append(msg)
        requested = msg.get("tool_calls") or []
        if not requested or tools is None:
            break
        for t in requested:
            calls += 1
            name, args = t["function"]["name"], t["function"]["arguments"]
            try:
                if calls > MAX_TOOL_CALLS:
                    raise ValueError("tool call limit reached")
                result, ok = run_tool(name, args), True
            except Exception as e:           # model-supplied arguments can be anything
                result, ok = {"error": f"{type(e).__name__}: {e}"}, False
            log.append({"tool": name, "args": args, "ok": ok, "result": result})
            messages.append({"role": "tool", "tool_name": name, "content": json.dumps(result)})
    raw = msg.get("content", "")
    return {"output": to_output(case["case_id"], raw), "raw": raw, "tool_calls": log,
            "seconds": round(time.perf_counter() - start, 3)}
