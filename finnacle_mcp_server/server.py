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


class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims (empty: no inputs allowed)."""
    pass


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.

    Takes no input. Returns a JSON list of the asker's expense claims, newest first
    by submitted_on date. Each claim has these fields:
    - claim_id: string (e.g., "EXP-0033")
    - employee_id: string (e.g., "E017")
    - expense_date: string in YYYY-MM-DD format (the date of the expense)
    - vendor: string (the merchant or vendor name)
    - category: string (e.g., "meal", "local_conveyance", "client_entertainment")
    - amount: number (the amount in rupees, e.g., 650 or 4200)
    - status: string (e.g., "approved", "pending")
    - decided_by: string (who approved it, or empty string if pending)
    - submitted_on: string in YYYY-MM-DD format (when the claim was submitted)

    This tool shows only the asker's own claims. It cannot access other employees' claims.
    """
    # Step 3: Read and validate the asker
    asker_id = asker_id_from(ctx)
    if asker_id is None:
        raise ValueError("No asker_id in request meta: cannot return expense claims")

    # Step 4: Load and filter the CSV data
    claims_file = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    claims = []
    with open(claims_file, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["employee_id"] == asker_id:
                claims.append(row)

    # Step 5: Sort claims newest first
    claims = sorted(claims, key=lambda c: c["submitted_on"], reverse=True)

    # Step 6: Convert amount to integer
    for claim in claims:
        claim["amount"] = int(claim["amount"])

    # Step 7: Log the call
    logger.info("get_my_expense_claims called by %s, returned %d claims", asker_id, len(claims))

    # Step 8: Return JSON
    return json.dumps(claims, ensure_ascii=False)
