from __future__ import annotations
import json

from . import config
from .rules import check_loan_case

TOOL_SPECS = [
    {
        "name": "search_circulars",
        "description": "Semantic search over ingested RBI circulars. Returns top passages with doc_id, section and score.",
        "input_schema": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]},
    },
    {
        "name": "get_circular_section",
        "description": "Fetch the full text of one section of a circular by doc_id and section.",
        "input_schema": {"type": "object",
                         "properties": {"doc_id": {"type": "string"}, "section": {"type": "string"}},
                         "required": ["doc_id", "section"]},
    },
    {
        "name": "check_loan_case",
        "description": ("Deterministic check of a loan case against specific RBI limits, each with a paragraph "
                        "citation. product is one of: housing_loan_individual_hfc (needs loan_amount, property_value), "
                        "gold_consumption_loan (loan_amount, collateral_value), microfinance_loan "
                        "(monthly_obligations, monthly_household_income), loan_against_listed_shares "
                        "(loan_amount, shares_value, nbfc_asset_size), ipo_financing (loan_amount). Amounts in rupees."),
        "input_schema": {"type": "object",
                         "properties": {"product": {"type": "string"}, "loan_amount": {"type": "number"},
                                        "property_value": {"type": "number"}, "collateral_value": {"type": "number"},
                                        "shares_value": {"type": "number"}, "nbfc_asset_size": {"type": "number"},
                                        "monthly_obligations": {"type": "number"},
                                        "monthly_household_income": {"type": "number"},
                                        "annual_household_income": {"type": "number"}},
                         "required": ["product"]},
    },
]


class ToolError(Exception):
    """Raised for bad tool name/arguments. The agent turns these into tool_result errors
    so the model can retry, instead of crashing the loop."""


def validate_args(name: str, args) -> None:
    spec = next((t for t in TOOL_SPECS if t["name"] == name), None)
    if spec is None:
        raise ToolError(f"unknown tool '{name}'")
    if not isinstance(args, dict):
        raise ToolError("arguments must be a JSON object")
    schema = spec["input_schema"]
    for key in schema["required"]:
        if key not in args:
            raise ToolError(f"missing required argument '{key}'")
    types = {"string": str, "number": (int, float), "integer": int}
    for key, val in args.items():
        prop = schema["properties"].get(key)
        if prop is None:
            raise ToolError(f"unexpected argument '{key}'")
        if isinstance(val, bool) or not isinstance(val, types[prop["type"]]):
            raise ToolError(f"argument '{key}' must be {prop['type']}")


class Toolbox:
    def __init__(self, store):
        self.store = store

    def run(self, name: str, args: dict) -> str:
        validate_args(name, args)
        if name == "search_circulars":
            hits = [h for h in self.store.search(args["query"], config.TOP_K) if h.score >= config.MIN_SCORE]
            if not hits:
                return json.dumps({"results": [], "note": "no relevant passages found"})
            return json.dumps({"results": [
                {"doc_id": h.doc_id, "section": h.section, "score": h.score, "text": h.text} for h in hits]})
        if name == "get_circular_section":
            text = self.store.get_section(args["doc_id"], args["section"])
            if text is None:
                raise ToolError("section not found")
            return json.dumps({"doc_id": args["doc_id"], "section": args["section"], "text": text})
        if name == "check_loan_case":
            try:
                return json.dumps(check_loan_case(args))
            except ValueError as e:
                raise ToolError(str(e))
        raise ToolError(f"unknown tool '{name}'")
