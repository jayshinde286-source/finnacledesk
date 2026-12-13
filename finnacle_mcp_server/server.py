"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims. No fields: the tool takes no input."""
    pass


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.

    Input: None. This tool takes no input parameters.
    
    Returns: a JSON list of expense claims belonging to the asker, newest first (sorted by expense_date descending).
    Each claim has these fields:
    - claim_id: the claim's unique ID, for example "EXP-0033"
    - employee_id: the employee who filed the claim
    - expense_date: the date of the expense, as YYYY-MM-DD
    - vendor: where the expense was incurred
    - category: expense category (meal, local_conveyance, client_entertainment, etc.)
    - amount: expense amount in rupees, as a whole number with no currency symbol
    - status: claim status (pending, approved, rejected)
    - decided_by: who approved or rejected the claim (empty if pending)
    - submitted_on: the date the claim was submitted, as YYYY-MM-DD
    """
    # Step 3: Read and validate the asker ID
    asker_id = asker_id_from(ctx)
    if asker_id is None:
        raise ValueError("No asker ID provided in request metadata")
    
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    # Step 4: Read the expense claims CSV
    claims_file = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    with open(claims_file, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        all_claims = list(reader)
    
    # Step 5: Filter claims for the asker
    my_claims = [claim for claim in all_claims if claim["employee_id"] == asker_id]
    
    # Step 6: Sort claims by expense date descending
    my_claims.sort(key=lambda c: c["expense_date"], reverse=True)
    
    # Step 7: Format the output
    result = []
    for claim in my_claims:
        result.append({
            "claim_id": claim["claim_id"],
            "employee_id": claim["employee_id"],
            "expense_date": claim["expense_date"],
            "vendor": claim["vendor"],
            "category": claim["category"],
            "amount": int(claim["amount"]),
            "status": claim["status"],
            "decided_by": claim["decided_by"],
            "submitted_on": claim["submitted_on"],
        })
    
    logger.info("Returned %d claims for %s", len(result), asker_id)
    return json.dumps(result, ensure_ascii=False)

