"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    def _normalize_vendor(vendor: str) -> str:
        """Normalize vendor name: strip, uppercase, collapse multiple spaces to one."""
        return " ".join(vendor.upper().split())

    # Build duplicate detection set once
    earlier_pairs = {(_normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}

    # Parse the expense date
    expense_date = date.fromisoformat(claim["expense_date"])

    # FIN-001: Check meal limit by grade
    grade = claim["grade"]
    limit = rules["meal_limit"].get(grade) if grade else None
    if limit is None:
        fin001_passed = False
        fin001_checked = f"grade '{grade}' has no known meal limit"
    else:
        fin001_passed = claim["amount"] <= limit
        fin001_checked = f"₹{claim['amount']:,.2f} against meal limit of ₹{limit:,.2f} for grade {grade}"

    fin001_check = {
        "rule_id": "FIN-001",
        "name": "Meal expense within grade limit",
        "checked": fin001_checked,
        "passed": fin001_passed
    }

    # FIN-003: Check 30-day deadline
    age_days = (today - expense_date).days
    max_age_days = rules["max_age_days"]
    fin003_passed = age_days <= max_age_days
    fin003_checked = f"{claim['expense_date']} is {age_days} days old (limit: {max_age_days} days)"

    fin003_check = {
        "rule_id": "FIN-003",
        "name": "Expense within deadline",
        "checked": fin003_checked,
        "passed": fin003_passed
    }

    # FIN-008: Check for duplicate
    normalized_vendor = _normalize_vendor(claim["vendor"])
    is_duplicate = (normalized_vendor, claim["expense_date"]) in earlier_pairs
    fin008_passed = not is_duplicate
    fin008_checked = f"{claim['vendor']} on {claim['expense_date']}"

    fin008_check = {
        "rule_id": "FIN-008",
        "name": "Not a duplicate",
        "checked": fin008_checked,
        "passed": fin008_passed
    }

    # Collect all checks
    checks = [fin001_check, fin003_check, fin008_check]

    # Determine decision and decided_by
    if fin001_passed and fin003_passed and fin008_passed:
        # All three rules pass
        decision = "approved"
        decided_by = "AUTO-001"
    elif not fin003_passed or not fin008_passed:
        # Refused: FIN-008 wins if it failed, otherwise FIN-003
        decision = "refused"
        decided_by = "FIN-008" if not fin008_passed else "FIN-003"
    else:
        # FIN-001 failed (over limit or no limit known)
        decision = "manager_review"
        decided_by = ""

    return {"decision": decision, "decided_by": decided_by, "checks": checks}
