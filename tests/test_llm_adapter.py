import json

from rbi_assistant.llm import from_openai_response, to_openai_messages, to_openai_tools
from rbi_assistant.tools import TOOL_SPECS


def test_message_conversion_round_trip_shape():
    msgs = [
        {"role": "user", "content": "q"},
        {"role": "assistant", "content": [{"type": "text", "text": "looking"},
                                          {"type": "tool_use", "id": "c1", "name": "search_circulars",
                                           "input": {"query": "ltv"}}]},
        {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "c1", "content": "{}",
                                      "is_error": False}]},
    ]
    out = to_openai_messages("SYS", msgs)
    assert out[0] == {"role": "system", "content": "SYS"}
    assert out[2]["tool_calls"][0]["function"]["arguments"] == json.dumps({"query": "ltv"})
    assert out[3] == {"role": "tool", "tool_call_id": "c1", "content": "{}"}


def test_tools_conversion_uses_parameters():
    t = to_openai_tools(TOOL_SPECS)
    assert t[0]["function"]["name"] == "search_circulars" and "properties" in t[0]["function"]["parameters"]


def test_response_parsing_with_tool_call_and_usage():
    data = {"choices": [{"message": {"content": None, "tool_calls": [
        {"id": "x", "function": {"name": "search_circulars", "arguments": '{"query": "a"}'}}]}}],
        "usage": {"prompt_tokens": 10, "completion_tokens": 5}}
    r = from_openai_response(data)
    assert r.content[0].type == "tool_use" and r.content[0].input == {"query": "a"}
    assert (r.usage.input_tokens, r.usage.output_tokens) == (10, 5)


def test_malformed_tool_arguments_become_a_rejectable_error_not_a_crash(store, logger):
    from rbi_assistant.agent import Agent
    bad = {"choices": [{"message": {"content": None, "tool_calls": [
        {"id": "x", "function": {"name": "search_circulars", "arguments": '{"query": '}}]}}], "usage": {}}
    good = {"choices": [{"message": {"content": "done"}}], "usage": {}}
    seq = iter([from_openai_response(bad), from_openai_response(good)])

    class Fake:
        def create(self, *a):
            return next(seq)

    r = Agent(Fake(), store, logger).ask("q")
    assert r.trace[0]["error"] is True and r.stop_reason == "done"


def test_http_error_keeps_provider_message(monkeypatch):
    import httpx
    import pytest
    from rbi_assistant.llm import OpenAICompatClient

    monkeypatch.setenv("FAKE_KEY", "x")
    monkeypatch.setattr(httpx, "post", lambda *a, **k: type("R", (), {"status_code": 404,
                        "text": '{"error":{"message":"model not found"}}'})())
    with pytest.raises(RuntimeError, match="model not found"):
        OpenAICompatClient("http://x/v1", "no-such-model", "FAKE_KEY").create("s", [{"role": "user", "content": "q"}], [])


def test_rate_limit_is_retried_then_succeeds(monkeypatch):
    import httpx
    from rbi_assistant import llm
    from rbi_assistant.llm import OpenAICompatClient

    monkeypatch.setenv("FAKE_KEY", "x")
    monkeypatch.setattr(llm.time, "sleep", lambda s: None)
    calls = {"n": 0}

    def fake_post(*a, **k):
        calls["n"] += 1
        if calls["n"] < 3:
            return type("R", (), {"status_code": 429, "text": "Please try again in 3.2s."})()
        return type("R", (), {"status_code": 200, "json": lambda self: {
            "choices": [{"message": {"content": "ok"}}], "usage": {}}})()

    monkeypatch.setattr(httpx, "post", fake_post)
    r = OpenAICompatClient("http://x/v1", "m", "FAKE_KEY").create("s", [{"role": "user", "content": "q"}], [])
    assert r.content[0].text == "ok" and calls["n"] == 3


def test_citation_parser_handles_narrow_spaces_and_brackets():
    from scripts.live_check import cited
    assert ("hfc_directions_2025", "para 16") in cited("see 【hfc_directions_2025#para\u202f16】")
