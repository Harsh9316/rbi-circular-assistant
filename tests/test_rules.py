import pytest

from rbi_assistant.rules import CRORE, LAKH, check_loan_case


def housing(loan, value):
    return check_loan_case({"product": "housing_loan_individual_hfc", "loan_amount": loan, "property_value": value})


def test_housing_tiers_and_boundaries():
    assert housing(30 * LAKH, 33.4 * LAKH)["all_pass"] is True      # ~89.8% <= 90% at exactly 30 lakh
    assert housing(30 * LAKH, 33 * LAKH)["all_pass"] is False       # 90.9% > 90%
    assert housing(30 * LAKH + 1, 37.6 * LAKH)["all_pass"] is True  # next tier: 80%
    assert housing(60 * LAKH, 70 * LAKH)["all_pass"] is False       # 85.7% > 80%
    assert housing(75 * LAKH, 93.75 * LAKH)["all_pass"] is True     # exactly 80%
    assert housing(75 * LAKH + 1, 100 * LAKH)["all_pass"] is False  # top tier 75%: 75.0% + a hair
    r = housing(80 * LAKH, 120 * LAKH)
    assert r["all_pass"] is True and r["checks"][0]["source"] == {"doc": "hfc_directions_2025", "section": "para 58"}


def test_gold_tiers():
    g = lambda loan, coll: check_loan_case({"product": "gold_consumption_loan", "loan_amount": loan,
                                            "collateral_value": coll})["all_pass"]
    assert g(2 * LAKH, 2.4 * LAKH) is True    # 83.3% <= 85%
    assert g(3 * LAKH, 3.6 * LAKH) is False   # 83.3% > 80%
    assert g(6 * LAKH, 8.1 * LAKH) is True    # 74.1% <= 75%


def test_microfinance_outflow_is_50_percent_and_scoped():
    c = {"product": "microfinance_loan", "monthly_obligations": 5000, "monthly_household_income": 10000}
    assert check_loan_case(c)["all_pass"] is True
    assert check_loan_case({**c, "monthly_obligations": 5001})["all_pass"] is False
    assert any("para 51" in n for n in check_loan_case({**c, "annual_household_income": 400_000})["notes"])


def test_shares_ltv_only_for_large_nbfcs():
    base = {"product": "loan_against_listed_shares", "loan_amount": 6 * LAKH, "shares_value": 10 * LAKH}
    small = check_loan_case({**base, "nbfc_asset_size": 50 * CRORE})
    assert small["checks"] == [] and small["all_pass"] is None
    assert check_loan_case({**base, "nbfc_asset_size": 100 * CRORE})["all_pass"] is False  # 60% > 50%


def test_ipo_ceiling():
    f = lambda amt: check_loan_case({"product": "ipo_financing", "loan_amount": amt})["all_pass"]
    assert f(1 * CRORE) is True and f(1 * CRORE + 1) is False


@pytest.mark.parametrize("case", [
    {"product": "car_loan"}, {}, {"product": "ipo_financing"},
    {"product": "housing_loan_individual_hfc", "loan_amount": 1, "property_value": 0},
    {"product": "microfinance_loan", "monthly_obligations": 1, "monthly_household_income": 0},
    {"product": "ipo_financing", "loan_amount": -5},
])
def test_bad_cases_raise(case):
    with pytest.raises(ValueError):
        check_loan_case(case)
