# h1bguru-mcp

MCP server for H-1B visa intelligence powered by [h1b.guru](https://h1b.guru).

Search US Department of Labor public disclosure data (FY2020–FY2025): LCA filings, PERM labor certifications, sponsor profiles with filing stats and wage distributions, and salary benchmarks by occupation.

## Quick Start

### Claude Desktop

Add to your `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "h1bguru": {
      "command": "uvx",
      "args": ["h1bguru-mcp"]
    }
  }
}
```

### Claude Code

```bash
claude mcp add h1bguru -- uvx h1bguru-mcp
```

### Cursor / Windsurf

Add to your MCP settings:

```json
{
  "mcpServers": {
    "h1bguru": {
      "command": "uvx",
      "args": ["h1bguru-mcp"]
    }
  }
}
```

## Tools

| Tool | Description |
|---|---|
| `search_lca` | Search H-1B LCA filings by employer, title, state, city, wage, SOC code, and more |
| `get_lca_detail` | Get full details of a single LCA filing by case number |
| `search_perm` | Search PERM (green card) filings by employer, title, state, citizenship |
| `get_sponsor` | Get a full sponsor profile — filing stats, wages, top titles, worksites, contacts |
| `search_sponsors` | Search for H-1B sponsors by company name |
| `top_sponsors` | Get the top H-1B sponsors by filing volume, with industry/cap-exempt filters |
| `salary_benchmarks` | Get wage percentiles (p10–p90) for an occupation by SOC code and state |
| `dataset_stats` | Get aggregate dataset stats (total filings, employer counts) |

## Examples

Once connected, you can ask your AI assistant things like:

- "Search for software engineer H-1B filings at Google paying over $200K"
- "Show me the top 10 H-1B sponsors excluding staffing companies"
- "Get the sponsor profile for Meta"
- "What are the salary benchmarks for data scientists in California?"
- "Search for PERM filings for machine learning engineers"

## Data Source

All data comes from the US Department of Labor's Office of Foreign Labor Certification (OFLC) public disclosure files. Updated quarterly.

## License

MIT
