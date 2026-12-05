"""Deterministic rule checks, each tied to a paragraph of the ingested RBI directions.

Every limit below was read from the paragraph named in its `source`. If RBI amends the
directions, update the numbers AND the source; tests/test_rules_sources.py fails when a cited
paragraph no longer contains the figures used here (it needs the PDFs in data/circulars/).

Amounts are in rupees. Scope matters: a rule only applies to the product it is written for
(e.g. the 50% household-outflow limit is a microfinance rule, not a general FOIR rule).
Not legal or compliance advice."""
from __future__ import annotations

LAKH = 100_000
CRORE = 10_000_000

HFC = "hfc_directions_2025"
CF = "nbfc_credit_facilities_2025"

# (upper bound of loan amount in rupees inclusive, max LTV percent)
HOUSING_LTV_TIERS = [(30 * LAKH, 90.0), (75 * LAKH, 80.0), (float("inf"), 75.0)]
GOLD_CONSUMPTION_LTV_TIERS = [(2.5 * LAKH, 85.0), (5 * LAKH, 80.0), (float("inf"), 75.0)]

SOURCES = {
    "housing_ltv": {"doc": HFC, "section": "para 58"},
    "gold_ltv": {"doc": CF, "section": "para 43"},
    "microfinance_outflow": {"doc": CF, "section": "para 55"},
    "microfinance_definition": {"doc": CF, "section": "para 51"},
    "shares_ltv": {"doc": CF, "section": "para 106"},
    "ipo_ceiling": {"doc": CF, "section": "para 104"},
}

PRODUCTS = {
    "housing_loan_individual_hfc": ["loan_amount", "property_value"],
    "gold_consumption_loan": ["loan_amount", "collateral_value"],
    "microfinance_loan": ["monthly_obligations", "monthly_household_income"],
    "loan_against_listed_shares": ["loan_amount", "shares_value", "nbfc_asset_size"],
    "ipo_financing": ["loan_amount"],
}


def _tier_limit(tiers, amount):
    return next(limit for bound, limit in tiers if amount <= bound)


def _need(case, fields):
    missing = [f for f in fields if f not in case]
    if missing:
        raise ValueError(f"missing required field(s) for this product: {', '.join(missing)}")
    for f in fields:
        if not isinstance(case[f], (int, float)) or isinstance(case[f], bool) or case[f] < 0:
            raise ValueError(f"'{f}' must be a non-negative number")


def _check(rule, ok, detail, limit, source):
    return {"rule": rule, "pass": bool(ok), "detail": detail, "limit": limit, "source": source}


def check_loan_case(case: dict) -> dict:
    product = case.get("product")
    if product not in PRODUCTS:
        raise ValueError(f"unknown product '{product}'; use one of: {', '.join(PRODUCTS)}")
    _need(case, PRODUCTS[product])
    checks, notes = [], []

    if product == "housing_loan_individual_hfc":
        if case["property_value"] <= 0:
            raise ValueError("property_value must be positive")
        ltv = 100.0 * case["loan_amount"] / case["property_value"]
        limit = _tier_limit(HOUSING_LTV_TIERS, case["loan_amount"])
        checks.append(_check("max_ltv", ltv <= limit,
                             f"LTV {ltv:.1f}% for a loan of Rs {case['loan_amount']:,.0f}",
                             f"{limit:g}% (tiered by loan size)", SOURCES["housing_ltv"]))
        notes.append("LTV is computed on total outstanding (principal + accrued interest + other charges, "
                     "no netting) over the realizable value of the mortgaged residential property. Stamp duty "
                     "and registration charges are excluded from cost, except where the dwelling costs up to "
                     "Rs 10 lakh (HFC para 58, notes).")
    elif product == "gold_consumption_loan":
        if case["collateral_value"] <= 0:
            raise ValueError("collateral_value must be positive")
        ltv = 100.0 * case["loan_amount"] / case["collateral_value"]
        limit = _tier_limit(GOLD_CONSUMPTION_LTV_TIERS, case["loan_amount"])
        checks.append(_check("max_ltv", ltv <= limit, f"LTV {ltv:.1f}% for a loan of Rs {case['loan_amount']:,.0f}",
                             f"{limit:g}% (tiered by loan size)", SOURCES["gold_ltv"]))
        notes.append("For bullet-repayment loans the LTV uses the total amount repayable at maturity "
                     "(Credit Facilities para 43, explanation).")
    elif product == "microfinance_loan":
        if case["monthly_household_income"] <= 0:
            raise ValueError("monthly_household_income must be positive")
        share = 100.0 * case["monthly_obligations"] / case["monthly_household_income"]
        checks.append(_check("max_household_outflow", share <= 50.0,
                             f"monthly repayment obligations are {share:.1f}% of monthly household income",
                             "50% of monthly household income", SOURCES["microfinance_outflow"]))
        notes.append("Expected future income from the financed activity must not be counted as household income "
                     "(Credit Facilities para 55, explanation).")
        annual = case.get("annual_household_income")
        if annual is not None and annual > 3 * LAKH:
            notes.append("Annual household income is above Rs 3,00,000, so this would not be a microfinance "
                         "loan under para 51 and this rule would not apply.")
    elif product == "loan_against_listed_shares":
        if case["shares_value"] <= 0:
            raise ValueError("shares_value must be positive")
        if case["nbfc_asset_size"] < 100 * CRORE:
            notes.append("Para 106 applies to NBFCs with asset size of Rs 100 crore and above; this NBFC is below "
                         "that, so the 50% LTV condition is not triggered by this paragraph.")
        else:
            ltv = 100.0 * case["loan_amount"] / case["shares_value"]
            checks.append(_check("max_ltv", ltv <= 50.0, f"LTV {ltv:.1f}%", "50%", SOURCES["shares_ltv"]))
            notes.append("A shortfall caused by share price movement must be made good within seven working days "
                         "(para 106).")
    elif product == "ipo_financing":
        checks.append(_check("max_ipo_loan_per_borrower", case["loan_amount"] <= 1 * CRORE,
                             f"loan of Rs {case['loan_amount']:,.0f}", "Rs 1 crore per borrower "
                             "(an NBFC may set a lower limit)", SOURCES["ipo_ceiling"]))

    return {"product": product, "all_pass": all(c["pass"] for c in checks) if checks else None,
            "checks": checks, "notes": notes,
            "disclaimer": "Checks only the rules listed, not full eligibility. Not legal or compliance advice."}
