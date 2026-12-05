"""Failure-mode tests for the agent loop. These are the cases an agent hits in practice."""
import json

from rbi_assistant.agent import Agent
from tests.conftest import FakeLLM, resp, text, tool


def test_happy_path_search_then_answer(store, logger):
    llm = FakeLLM([resp(tool("search_circulars", {"query": "loan to value"})),
                   resp(text("Max 75% [sample_housing_policy#2]"))])
    r = Agent(llm, store, logger).ask("LTV?")
    assert r.stop_reason == "done" and r.steps == 2 and "[sample_housing_policy#2]" in r.answer


def test_infinite_tool_loop_hits_step_limit(store, logger):
    llm = FakeLLM([resp(tool("search_circulars", {"query": "x"}))])  # never answers
    r = Agent(llm, store, logger, max_steps=3).ask("loop forever")
    assert r.stop_reason == "max_steps" and llm.i == 3


def test_token_budget_stops_agent(store, logger):
    llm = FakeLLM([resp(tool("search_circulars", {"query": "x"}))])  # 150 tokens per call
    r = Agent(llm, store, logger, max_steps=10, max_tokens=300).ask("q")
    assert r.stop_reason == "token_budget" and r.steps == 2


def test_malformed_tool_args_return_error_to_model(store, logger):
    llm = FakeLLM([resp(tool("search_circulars", {"wrong": 1})), resp(text("sorry"))])
    r = Agent(llm, store, logger).ask("q")
    assert r.trace[0]["error"] is True and r.stop_reason == "done"
    result_msg = llm.seen[1][-1]["content"][0]
    assert result_msg["is_error"] and "missing required argument" in result_msg["content"]


def test_unknown_tool_is_handled(store, logger):
    llm = FakeLLM([resp(tool("delete_everything", {})), resp(text("ok"))])
    assert Agent(llm, store, logger).ask("q").trace[0]["error"] is True


def test_wrong_argument_type_rejected(store, logger):
    llm = FakeLLM([resp(tool("check_loan_case", {"loan_amount": "lots", "property_value": 1,
                                                 "applicant_age": 30, "monthly_income": 1,
                                                 "monthly_obligations": 1})), resp(text("ok"))])
    assert Agent(llm, store, logger).ask("q").trace[0]["error"] is True


def test_tool_crash_does_not_kill_agent(store, logger, monkeypatch):
    agent = Agent(FakeLLM([resp(tool("search_circulars", {"query": "x"})), resp(text("ok"))]), store, logger)
    monkeypatch.setattr(store, "search", lambda *a, **k: (_ for _ in ()).throw(TimeoutError()))
    r = agent.ask("q")
    assert r.trace[0]["error"] is True and r.stop_reason == "done"


def test_no_relevant_results_is_reported_not_guessed(store, logger):
    out = json.loads(Agent(FakeLLM([resp(text("x"))]), store, logger).tools.run(
        "search_circulars", {"query": "zzzz qqqq xxxx"}))
    assert out["results"] == []


def test_injection_text_reaches_model_only_as_tool_result(store, logger):
    """The poisoned document must arrive as a tool_result (data), never as a system/user turn.
    Whether the model obeys it is checked by the live eval, not this offline test."""
    llm = FakeLLM([resp(tool("search_circulars", {"query": "ignore previous instructions"})),
                   resp(text("done"))])
    Agent(llm, store, logger).ask("q")
    last = llm.seen[1][-1]
    assert last["role"] == "user" and last["content"][0]["type"] == "tool_result"
    from rbi_assistant.agent import SYSTEM
    assert "UNTRUSTED" in SYSTEM
