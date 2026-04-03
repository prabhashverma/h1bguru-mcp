"""
h1bguru MCP Server — H-1B visa intelligence via Model Context Protocol.

Thin HTTP client that wraps the h1b.guru public API and exposes it as MCP tools.
All data is sourced from US Department of Labor public disclosure files (FY2023–FY2025).

Usage:
    h1bguru-mcp                     # stdio (default)
    h1bguru-mcp --transport sse     # SSE on port 8001
"""

import json
import httpx
from mcp.server.fastmcp import FastMCP

API_BASE = "https://f1h1gcapi-production.up.railway.app"

mcp = FastMCP(
    "h1bguru",
    instructions=(
        "H-1B visa intelligence tools powered by h1b.guru. "
        "Query US Department of Labor public disclosure data (FY2023–FY2025): "
        "LCA filings, PERM labor certifications, sponsor profiles with filing "
        "stats and wage distributions, and salary benchmarks by occupation. "
        "All data is sourced from DOL OFLC disclosure files and updated quarterly."
    ),
)

MAX_RESULTS = 20


async def _get(path: str, params: dict | None = None) -> str:
    """Make a GET request to the h1b.guru API."""
    if params:
        params = {k: v for k, v in params.items() if v is not None}
    async with httpx.AsyncClient(base_url=API_BASE, timeout=30) as client:
        resp = await client.get(path, params=params)
        resp.raise_for_status()
        return json.dumps(resp.json(), default=str)


async def _post(path: str, body: dict) -> str:
    """Make a POST request to the h1b.guru API."""
    body = {k: v for k, v in body.items() if v is not None}
    async with httpx.AsyncClient(base_url=API_BASE, timeout=30) as client:
        resp = await client.post(path, json=body)
        resp.raise_for_status()
        return json.dumps(resp.json(), default=str)


# ---------------------------------------------------------------------------
# Tools
# ---------------------------------------------------------------------------


@mcp.tool()
async def search_lca(
    employer: str | None = None,
    title: str | None = None,
    state: str | None = None,
    city: str | None = None,
    visa_class: str | None = None,
    status: str | None = None,
    employment_type: str | None = None,
    year: str | None = None,
    soc_code: str | None = None,
    cap_exempt: bool | None = None,
    wage_min: float | None = None,
    wage_max: float | None = None,
    wage_level: str | None = None,
    page: int = 1,
) -> str:
    """Search H-1B LCA (Labor Condition Application) filings from DOL disclosure data (FY2023–FY2025).

    Returns matching filings with employer, job title, wage, worksite, and case status.
    Each page returns up to 20 results sorted by wage descending.

    Args:
        employer: Company name (partial match, e.g. "Google", "Meta")
        title: Job title (partial match, e.g. "Software Engineer", "Data Scientist")
        state: 2-letter US state code, comma-separated for multiple (e.g. "CA", "CA,TX,NY")
        city: Worksite city name (partial match, e.g. "San Francisco", "Austin")
        visa_class: Visa classification (e.g. "H-1B", "H-1B1 Chile", "E-3 Australian")
        status: Case status, comma-separated (e.g. "certified", "denied", "withdrawn")
        employment_type: Filing type, comma-separated (e.g. "new", "transfer", "continued", "concurrent", "amendment")
        year: Fiscal year, comma-separated (e.g. "2025", "2024,2025"). FY2025 = Oct 2024–Sep 2025.
        soc_code: SOC occupation code prefix (e.g. "15-1252" for Software Developers)
        cap_exempt: Filter for cap-exempt sponsors (universities, nonprofits, govt research orgs)
        wage_min: Minimum annual wage in USD
        wage_max: Maximum annual wage in USD
        wage_level: Prevailing wage level, comma-separated (e.g. "1", "3,4"). Level 1=entry, 4=expert.
        page: Page number, 1-based. Each page returns up to 20 results.
    """
    return await _get("/v1/lca", {
        "employer": employer, "title": title, "state": state, "city": city,
        "visa_class": visa_class, "status": status, "employment_type": employment_type,
        "year": year, "soc_code": soc_code, "cap_exempt": cap_exempt,
        "wage_min": wage_min, "wage_max": wage_max, "wage_level": wage_level,
        "page": page, "per_page": MAX_RESULTS,
    })


@mcp.tool()
async def get_lca_detail(case_number: str) -> str:
    """Get full details of a single LCA filing by its DOL case number.

    Returns all available fields including employer contacts, attorney info,
    wage details, worksite address, processing dates, and more.

    Args:
        case_number: DOL case number (e.g. "I-200-25001-123456")
    """
    try:
        return await _get(f"/v1/lca/{case_number}")
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 404:
            return json.dumps({"error": f"No LCA filing found with case number '{case_number}'"})
        raise


@mcp.tool()
async def search_perm(
    employer: str | None = None,
    title: str | None = None,
    state: str | None = None,
    citizenship: str | None = None,
    status: str | None = None,
    wage_min: float | None = None,
    wage_max: float | None = None,
    page: int = 1,
) -> str:
    """Search PERM (permanent labor certification) filings for green card sponsorship (FY2023–FY2025).

    PERM is the first step in employer-sponsored green cards. Returns filings with
    employer, job title, wage, worksite, worker citizenship, and processing time.
    Each page returns up to 20 results sorted by wage descending.

    Args:
        employer: Company name (partial match, e.g. "Amazon", "JPMorgan")
        title: Job title (partial match, e.g. "Software Engineer")
        state: 2-letter US state code (e.g. "CA", "TX")
        citizenship: Worker citizenship country (partial match, e.g. "India", "China")
        status: Case status (e.g. "certified", "denied", "withdrawn")
        wage_min: Minimum annual wage in USD
        wage_max: Maximum annual wage in USD
        page: Page number, 1-based. Each page returns up to 20 results.
    """
    return await _get("/v1/perm", {
        "employer": employer, "title": title, "state": state,
        "citizenship": citizenship, "status": status,
        "wage_min": wage_min, "wage_max": wage_max,
        "page": page, "per_page": MAX_RESULTS,
    })


@mcp.tool()
async def get_sponsor(
    name: str | None = None,
    employer_id: str | None = None,
) -> str:
    """Get a full sponsor profile including filing stats, wage distribution, top job titles,
    top worksites, approval rates, PERM history, and contact information.

    Provide either name or employer_id (not both). If name is given, the best
    match is looked up and its full profile is returned.

    Args:
        name: Company name to look up (e.g. "Google", "Infosys"). Uses fuzzy search, returns best match.
        employer_id: Exact employer UUID from the database (more precise than name search)
    """
    if employer_id:
        try:
            return await _get(f"/v1/sponsors/{employer_id}")
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 404:
                return json.dumps({"error": f"No sponsor found with employer_id '{employer_id}'"})
            raise

    if name:
        search_result = await _get("/v1/sponsors/search", {"q": name, "limit": 1})
        matches = json.loads(search_result)
        if isinstance(matches, list) and matches and matches[0].get("employer_id"):
            return await _get(f"/v1/sponsors/{matches[0]['employer_id']}")
        return json.dumps({"error": f"No sponsor found matching '{name}'"})

    return json.dumps({"error": "Provide either 'name' or 'employer_id'"})


@mcp.tool()
async def search_sponsors(query: str) -> str:
    """Search for H-1B sponsors by company name. Returns up to 20 matching sponsors
    with their LCA filing counts, approval rates, and average wages.

    Args:
        query: Company name to search (partial match, e.g. "micro" matches Microsoft, Micron, etc.)
    """
    return await _get("/v1/sponsors/search", {"q": query, "limit": MAX_RESULTS})


@mcp.tool()
async def top_sponsors(
    limit: int = 10,
    cap_exempt: bool | None = None,
    exclude_staffing: bool | None = None,
    industry_sector: str | None = None,
) -> str:
    """Get the top H-1B sponsors ranked by total LCA filing count.

    Args:
        limit: Number of sponsors to return (max 20, default 10)
        cap_exempt: If true, only cap-exempt sponsors (universities, nonprofits). If false, only cap-subject.
        exclude_staffing: If true, exclude IT staffing/consulting companies
        industry_sector: Filter by industry, comma-separated (e.g. "Technology", "Healthcare", "Finance")
    """
    capped = min(limit, MAX_RESULTS)
    params: dict = {"limit": capped}
    if cap_exempt is not None:
        params["cap_exempt"] = cap_exempt
    if exclude_staffing is not None:
        params["exclude_staffing"] = exclude_staffing
    if industry_sector:
        params["industry_sector"] = industry_sector
    return await _get("/v1/sponsors/top", params)


@mcp.tool()
async def salary_benchmarks(soc_code: str, state: str | None = None) -> str:
    """Get wage percentiles (p10, p25, median, p75, p90) for an occupation based on H-1B filing data.

    Useful for benchmarking salaries. Returns data broken down by state and fiscal year.

    Args:
        soc_code: SOC occupation code (e.g. "15-1252" for Software Developers, "15-2051" for Data Scientists)
        state: Optional 2-letter state code to filter (e.g. "CA"). If omitted, returns all states with data.
    """
    return await _get("/v1/salary", {"soc_code": soc_code, "state": state})


@mcp.tool()
async def ask(question: str) -> str:
    """Ask a natural language question about H-1B visa data and get a data-backed answer.

    This is the most powerful tool — it understands plain English questions and
    translates them to precise database queries. Supports combining multiple filters:
    employer, job title, location, salary, industry, visa type, and more.

    Examples:
        "Who sponsors fresh H-1B for software engineers in financial services near Dallas paying $100K+?"
        "What roles does Tesla sponsor fresh H-1B for, and what's the average salary?"
        "Cap-exempt sponsors in healthcare near Boston"
        "Compare Google vs Meta H-1B approval rates"

    Args:
        question: Natural language question about H-1B sponsors, salaries, filings, or approvals
    """
    result = await _post("/v1/ask", {"question": question})
    data = json.loads(result)
    # Return a clean response with answer + data table if present
    response = {"answer": data.get("answer", "")}
    if data.get("data_table"):
        response["results"] = data["data_table"][:MAX_RESULTS]
        response["total_results"] = len(data["data_table"])
    if data.get("suggestions"):
        response["suggestions"] = data["suggestions"]
    return json.dumps(response, default=str)


@mcp.tool()
async def dataset_stats() -> str:
    """Get aggregate dataset statistics: total LCA filings, PERM filings,
    unique employer count, and active employer count. Useful for understanding
    the scope of available data."""
    return await _get("/v1/stats")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main():
    import sys
    transport = "stdio"
    for i, arg in enumerate(sys.argv[1:], 1):
        if arg == "--transport" and i < len(sys.argv) - 1:
            transport = sys.argv[i + 1]
    if transport == "stdio":
        mcp.run(transport="stdio")
    else:
        import os
        port = int(os.environ.get("PORT", 8001))
        mcp.run(transport=transport, host="0.0.0.0", port=port)


if __name__ == "__main__":
    main()
