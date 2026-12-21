#!/usr/bin/env python3
"""List GitHub repositories that could help AIdealAI act as a business assistant.

    python3 research/business/screen_business.py            # needs the gh command, signed in

Writes github.json (raw metadata, not committed) next to this script; build_csv.py turns it into
screened.csv. Records metadata only. No code is copied. Stars show popularity, not quality."""
import json, pathlib, subprocess, sys, time
OUT = pathlib.Path(__file__).parent / "github.json"
# (business job, GitHub search). Up to 100 results each, most stars first.
QUERIES = [
    ("customers", "topic:crm stars:>20"), ("customers", "crm ai agent stars:>10"),
    ("customers", "topic:lead-generation stars:>20"), ("customers", "topic:sales stars:>50"),
    ("support", "topic:customer-support stars:>20"), ("support", "topic:helpdesk stars:>20"),
    ("support", "topic:live-chat stars:>30"), ("support", "topic:ticketing-system stars:>30"),
    ("whatsapp", "topic:whatsapp-api stars:>30"), ("whatsapp", "topic:whatsapp-business stars:>5"),
    ("whatsapp", "whatsapp ai agent stars:>30"),
    ("invoices", "topic:invoice stars:>30"), ("invoices", "topic:invoicing stars:>10"),
    ("invoices", "invoice extraction stars:>20"), ("invoices", "topic:e-invoicing stars:>5"),
    ("invoices", "topic:receipt-scanner stars:>2"), ("invoices", "topic:billing stars:>50"),
    ("money", "topic:accounting stars:>50"), ("money", "topic:bookkeeping stars:>10"),
    ("money", "topic:expense-tracker stars:>100"), ("money", "topic:double-entry-accounting stars:>10"),
    ("money", "topic:cash-flow stars:>3"), ("money", "israeli bank scraper"),
    ("israel", "israel invoice"), ("israel", "israel tax"), ("israel", "hebrew invoice"),
    ("israel", "topic:israel stars:>5"),
    ("email", "topic:email-client stars:>50"), ("email", "ai email assistant stars:>20"),
    ("email", "topic:gmail-api stars:>30"),
    ("calendar", "topic:scheduling stars:>100"), ("calendar", "topic:appointment-scheduling stars:>5"),
    ("calendar", "topic:booking stars:>50"), ("calendar", "topic:caldav stars:>30"),
    ("meetings", "topic:meeting-notes stars:>20"), ("meetings", "meeting transcription summary stars:>50"),
    ("documents", "topic:document-management stars:>100"), ("documents", "topic:pdf-generation stars:>100"),
    ("documents", "topic:contract-management stars:>3"), ("documents", "topic:electronic-signature stars:>10"),
    ("documents", "topic:invoice-ocr"), ("documents", "topic:ocr stars:>500"),
    ("marketing", "topic:marketing-automation stars:>20"), ("marketing", "topic:social-media-management stars:>10"),
    ("marketing", "topic:newsletter stars:>50"), ("marketing", "topic:seo stars:>300"),
    ("marketing", "ai marketing agent stars:>20"),
    ("projects", "topic:project-management stars:>200"), ("projects", "topic:time-tracking stars:>50"),
    ("projects", "topic:kanban stars:>200"),
    ("shop", "topic:ecommerce stars:>500"), ("shop", "topic:inventory-management stars:>30"),
    ("shop", "topic:point-of-sale stars:>30"),
    ("erp", "topic:erp stars:>50"), ("people", "topic:hrms stars:>20"), ("people", "topic:payroll stars:>10"),
    ("numbers", "topic:business-intelligence stars:>100"), ("numbers", "topic:text-to-sql stars:>30"),
    ("numbers", "topic:forecasting stars:>200"), ("numbers", "topic:spreadsheet stars:>200"),
    ("automation", "topic:workflow-automation stars:>100"), ("automation", "topic:browser-automation ai stars:>200"),
    ("automation", "topic:rpa stars:>50"), ("automation", "topic:computer-use stars:>50"),
    ("assistant", "topic:personal-assistant stars:>30"), ("assistant", "topic:ai-assistant stars:>300"),
    ("assistant", "business ai agent stars:>50"), ("assistant", "topic:multi-agent business stars:>10"),
    ("mcp", "topic:mcp-server crm"), ("mcp", "topic:mcp-server email"), ("mcp", "topic:mcp-server calendar"),
    ("mcp", "topic:mcp-server invoice"), ("mcp", "topic:mcp-server accounting"), ("mcp", "topic:mcp-server whatsapp"),
    ("safety", "topic:prompt-injection stars:>30"), ("safety", "topic:pii-detection stars:>5"),
    ("safety", "topic:human-in-the-loop stars:>30"),
]

def search(query):
    for wait in (0, 20, 65):
        time.sleep(wait)
        r = subprocess.run(["gh", "api", "-X", "GET", "search/repositories", "-f", "q=" + query, "-f", "sort=stars",
                            "-F", "per_page=100"], capture_output=True, text=True)
        if r.returncode == 0:
            return json.loads(r.stdout)["items"]
    raise SystemExit(f"GitHub search failed for {query}: {r.stderr[:200]}")

records = {}
for job, query in QUERIES:
    items = search(query)
    print(f"{job:12}{len(items):4}  {query}", flush=True)
    for it in items:
        rec = records.setdefault(it["full_name"].lower(), {
            "name": it["full_name"], "url": it["html_url"], "description": it["description"] or "",
            "license": (it["license"] or {}).get("spdx_id"), "stars": it["stargazers_count"],
            "language": it["language"], "updated": it["pushed_at"][:10], "archived": it["archived"],
            "jobs": []})
        if job not in rec["jobs"]:
            rec["jobs"].append(job)
    time.sleep(2.2)  # GitHub allows 30 searches a minute
OUT.write_text(json.dumps(sorted(records.values(), key=lambda r: -r["stars"]), indent=1))
print("total", len(records), file=sys.stderr)
