#!/usr/bin/env python3
"""List GitHub repositories that could help AIdealAI, as a business assistant or in general.

    python3 research/business/screen_business.py            # business jobs; needs the gh command, signed in
    python3 research/business/screen_business.py wide       # everything else Aidal could use
    python3 research/business/screen_business.py product    # running Aidal as a product, and selling it

Writes github.json, github-wide.json or github-product.json (raw metadata, not committed) next to
this script; build_csv.py turns each into a screened*.csv. Records metadata only. No code is copied. Stars show popularity, not quality."""
import json, pathlib, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
LIST = sys.argv[1] if sys.argv[1:] else ""
if LIST not in ("", "wide", "product"):
    raise SystemExit("choose nothing, wide or product")
OUT = pathlib.Path(__file__).parent / (f"github-{LIST}.json" if LIST else "github.json")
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

# Areas that neither this list nor ../screen_sources.py searched. "small" means under 100 stars, so that
# good young projects are not hidden behind famous ones.
WIDE_QUERIES = [
    ("android", "topic:on-device-ai stars:>20"), ("android", "android local llm kotlin stars:>5"),
    ("android", "topic:mediapipe android stars:>30"), ("android", "topic:litert"), ("android", "topic:executorch"),
    ("android", "android offline voice assistant stars:>10"), ("android", "android ocr offline stars:>10"),
    ("android", "topic:onnxruntime android"), ("android", "android widget reminders open source stars:>30"),
    ("small-models", "small language model on-device stars:>50"), ("small-models", "topic:quantization llm stars:>50"),
    ("small-models", "topic:speculative-decoding stars:>20"), ("small-models", "topic:structured-output stars:>20"),
    ("small-models", "topic:knowledge-distillation llm stars:>50"), ("small-models", "constrained decoding grammar llm stars:>30"),
    ("hebrew", "topic:hebrew stars:>3"), ("hebrew", "hebrew speech recognition"), ("hebrew", "hebrew text to speech"),
    ("hebrew", "hebrew ocr"), ("hebrew", "hebrew llm"), ("hebrew", "hebrew embeddings"), ("hebrew", "hebrew dataset"),
    ("hebrew", "hebrew morphology"), ("hebrew", "hebrew spell checker"), ("hebrew", "hebrew calendar stars:>5"),
    ("hebrew", "topic:rtl stars:>20"), ("hebrew", "nikud"),
    ("israel-public", "org:hasadna"), ("israel-public", "israel open data"), ("israel-public", "israel government api"),
    ("israel-public", "knesset"), ("israel-public", "bituach leumi"), ("israel-public", "israel mcp"),
    ("israel-public", "israel address city streets"), ("israel-public", "israeli law"),
    ("poverty", "topic:microsimulation"), ("poverty", "tax benefit microsimulation stars:>5"), ("poverty", "poverty prediction"),
    ("poverty", "topic:poverty"), ("poverty", "universal basic income simulation"), ("poverty", "topic:inequality"),
    ("poverty", "topic:social-policy"), ("poverty", "benefits eligibility rules engine"), ("poverty", "topic:rules-as-code"),
    ("simulation", "topic:agent-based-simulation stars:>10"), ("simulation", "llm social simulation agents stars:>20"),
    ("simulation", "topic:economics simulation stars:>20"), ("simulation", "topic:causal-inference stars:>100"),
    ("simulation", "topic:system-dynamics stars:>5"), ("simulation", "generative agents village stars:>20"),
    ("learning", "topic:open-educational-resources stars:>10"), ("learning", "ai tutor stars:>50"),
    ("learning", "topic:spaced-repetition stars:>100"), ("learning", "topic:intelligent-tutoring-system"),
    ("learning", "topic:kiwix"), ("learning", "offline wikipedia stars:>20"), ("learning", "topic:quiz-generator stars:>5"),
    ("learning", "math word problem solver llm stars:>10"), ("learning", "topic:computer-algebra-system stars:>50"),
    ("search", "topic:reranking stars:>10"), ("search", "topic:hybrid-search stars:>30"), ("search", "sqlite vector search stars:>30"),
    ("search", "topic:semantic-search stars:>300"), ("search", "topic:citation llm stars:>10"), ("search", "topic:graphrag stars:>100"),
    ("search", "topic:transformers-js stars:>20"), ("search", "topic:web-search llm stars:>50"),
    ("memory", "topic:agent-memory stars:>50"), ("memory", "topic:long-term-memory stars:>20"), ("memory", "personal knowledge base ai stars:>100"),
    ("files", "topic:document-qa stars:>10"), ("files", "topic:chat-with-pdf stars:>20"), ("files", "topic:pdf-parser stars:>50"),
    ("files", "topic:table-extraction stars:>30"), ("files", "topic:docx stars:>100"),
    ("tools", "topic:agent-skills stars:>100"), ("tools", "topic:tool-calling stars:>50"), ("tools", "topic:function-calling stars:>100"),
    ("tools", "topic:mcp-client stars:>50"), ("tools", "topic:mcp-gateway stars:>20"), ("tools", "topic:sandbox ai agent stars:>50"),
    ("tools", "topic:a2a stars:>50"),
    ("approval", "agent approval gate stars:>5"), ("approval", "topic:agent-security stars:>20"), ("approval", "topic:ai-governance stars:>20"),
    ("approval", "topic:policy-as-code ai stars:>10"), ("approval", "agent audit log stars:>5"), ("approval", "mcp security scanner stars:>10"),
    ("evals", "topic:llm-eval stars:>30"), ("evals", "topic:red-teaming llm stars:>50"), ("evals", "agent benchmark stars:>100"),
    ("evals", "topic:hallucination-detection"), ("evals", "topic:llm-as-a-judge stars:>10"), ("evals", "multilingual benchmark llm stars:>30"),
    ("crisis", "topic:suicide-prevention"), ("crisis", "mental health chatbot safety"), ("crisis", "topic:mental-health llm stars:>5"),
    ("crisis", "crisis hotline directory"), ("crisis", "topic:content-moderation stars:>30"),
    ("voice", "topic:wake-word stars:>30"), ("voice", "topic:voice-activity-detection stars:>50"), ("voice", "topic:sherpa-onnx"),
    ("voice", "topic:voice-assistant offline stars:>30"), ("voice", "topic:speaker-diarization stars:>50"), ("voice", "topic:whisper-cpp stars:>20"),
    ("translation", "topic:machine-translation offline stars:>10"), ("translation", "on-device translation stars:>30"),
    ("private-sync", "topic:local-first stars:>200"), ("private-sync", "topic:crdt stars:>200"), ("private-sync", "topic:end-to-end-encryption sync stars:>100"),
    ("private-sync", "topic:sqlite encryption stars:>50"), ("private-sync", "topic:differential-privacy stars:>50"),
    ("interface", "topic:chat-ui stars:>100"), ("interface", "topic:generative-ui stars:>50"), ("interface", "topic:accessibility android stars:>30"),
    ("interface", "topic:markdown-editor stars:>1000"), ("interface", "topic:charts javascript stars:>500"),
    ("interface", "topic:tauri ai stars:>100"),
    ("reminders", "natural language date parser stars:>50"), ("reminders", "topic:reminders stars:>30"), ("reminders", "topic:rrule"),
    ("maintenance", "topic:sbom stars:>100"), ("maintenance", "topic:license-compliance stars:>50"), ("maintenance", "topic:f-droid ai"),
    ("business-small", "small business ai assistant stars:3..99"), ("business-small", "freelancer invoice stars:5..29"),
    ("business-small", "ai bookkeeping stars:3..99"), ("business-small", "quote generator proposal ai stars:3..99"),
    ("business-small", "payment reminder stars:2..99"), ("business-small", "ai receptionist stars:3..99"),
    ("business-small", "cash flow forecast stars:2..99"), ("business-small", "contract review llm stars:5..500"),
    ("business-small", "price monitoring stars:10..500"), ("business-small", "inventory ai stars:5..99"),
    ("business-small", "customer feedback analysis llm stars:3..500"), ("business-small", "meeting notes local stars:5..99"),
]

# What it takes to run Aidal as a product: reach people, serve them well, get paid and stay within the law.
PRODUCT_QUERIES = [
    ("customers", "topic:landing-page stars:>100"), ("customers", "topic:waitlist stars:>5"), ("customers", "topic:referral stars:>5"),
    ("customers", "topic:growth-hacking stars:>10"), ("customers", "topic:product-launch"), ("customers", "startup marketing resources stars:>100"),
    ("customers", "topic:affiliate-marketing stars:>5"), ("customers", "topic:testimonials stars:>5"),
    ("pricing", "topic:pricing stars:>10"), ("pricing", "topic:subscription stars:>50"), ("pricing", "topic:license-key stars:>5"),
    ("pricing", "topic:software-licensing stars:>5"), ("pricing", "topic:usage-based-billing"), ("pricing", "topic:paywall stars:>10"),
    ("pricing", "topic:payment-gateway israel"), ("pricing", "israel payment api stars:>1"), ("pricing", "topic:open-source-funding"),
    ("feedback", "topic:user-feedback stars:>10"), ("feedback", "topic:survey stars:>50"), ("feedback", "topic:feature-request stars:>5"),
    ("feedback", "topic:roadmap product stars:>20"), ("feedback", "topic:user-research"), ("feedback", "topic:usability-testing"),
    ("feedback", "topic:changelog stars:>100"),
    ("measuring", "topic:privacy-friendly analytics"), ("measuring", "topic:web-analytics stars:>50"), ("measuring", "topic:product-analytics stars:>20"),
    ("measuring", "topic:ab-testing stars:>50"), ("measuring", "topic:feature-flags stars:>100"), ("measuring", "topic:crash-reporting stars:>30"),
    ("measuring", "topic:opt-in telemetry"),
    ("design", "topic:design-system stars:>500"), ("design", "topic:ui-components stars:>1000"), ("design", "topic:icons stars:>500"),
    ("design", "topic:onboarding stars:>50"), ("design", "topic:material-design-3 android stars:>50"), ("design", "topic:ux stars:>200"),
    ("design", "rtl css components stars:>10"), ("design", "hebrew font stars:>5"), ("design", "topic:illustrations stars:>50"),
    ("design", "topic:jetpack-compose chat stars:>50"), ("design", "topic:product-tour stars:>50"),
    ("access", "topic:a11y stars:>100"), ("access", "topic:wcag stars:>20"), ("access", "topic:screen-reader stars:>20"),
    ("access", "topic:accessibility-testing"), ("access", "topic:dyslexia"), ("access", "topic:color-contrast stars:>10"),
    ("access", "israel accessibility"), ("access", "topic:plain-language"), ("access", "topic:text-simplification"),
    ("access", "topic:aac communication stars:>5"),
    ("languages", "topic:internationalization stars:>200"), ("languages", "topic:localization stars:>200"),
    ("languages", "topic:translation-management stars:>10"), ("languages", "topic:arabic stars:>50"), ("languages", "topic:right-to-left"),
    ("privacy", "topic:gdpr stars:>30"), ("privacy", "topic:privacy-policy-generator"), ("privacy", "topic:consent-management stars:>10"),
    ("privacy", "topic:data-protection stars:>10"), ("privacy", "topic:data-deletion"), ("privacy", "topic:privacy-by-design"),
    ("privacy", "israel privacy law"), ("privacy", "topic:threat-modeling stars:>50"), ("privacy", "topic:incident-response stars:>100"),
    ("legal", "terms of service template stars:>10"), ("legal", "topic:legal-templates"), ("legal", "topic:legaltech stars:>30"),
    ("legal", "topic:contributor-license-agreement"), ("legal", "topic:eu-ai-act stars:>3"), ("legal", "topic:model-card"),
    ("legal", "topic:ai-transparency"), ("legal", "topic:responsible-ai stars:>30"),
    ("support", "topic:knowledge-base stars:>200"), ("support", "topic:status-page stars:>100"), ("support", "topic:documentation-generator stars:>300"),
    ("support", "topic:faq stars:>10"), ("support", "topic:customer-success"), ("support", "topic:screen-recording stars:>200"),
    ("release", "topic:fastlane stars:>50"), ("release", "topic:f-droid stars:>300"), ("release", "topic:google-play stars:>50"),
    ("release", "topic:app-store-optimization"), ("release", "topic:screenshots android stars:>20"), ("release", "topic:auto-update stars:>50"),
    ("release", "topic:code-signing stars:>30"), ("release", "topic:semantic-release stars:>100"), ("release", "topic:electron-builder stars:>50"),
    ("quality", "topic:e2e-testing stars:>200"), ("quality", "topic:visual-regression-testing stars:>50"), ("quality", "topic:android-testing stars:>100"),
    ("quality", "topic:load-testing stars:>200"), ("quality", "topic:secret-scanning stars:>50"), ("quality", "topic:backup stars:>500"),
    ("quality", "topic:performance-monitoring stars:>100"),
    ("office-tools", "topic:mcp-server google-workspace"), ("office-tools", "topic:mcp-server microsoft-365"), ("office-tools", "topic:mcp-server notion"),
    ("office-tools", "topic:mcp-server stripe"), ("office-tools", "topic:mcp-server excel"), ("office-tools", "topic:mcp-server shopify"),
    ("office-tools", "topic:mcp-server woocommerce"), ("office-tools", "topic:mcp-server slack"), ("office-tools", "topic:mcp-server telegram"),
    ("office-tools", "priority erp api"), ("office-tools", "monday.com api stars:>3"), ("office-tools", "topic:google-calendar-api stars:>20"),
    ("office-tools", "topic:imap stars:>50"), ("office-tools", "topic:vcard stars:>5"), ("office-tools", "topic:barcode-scanner stars:>100"),
    ("office-tools", "topic:qr-code stars:>300"), ("office-tools", "topic:iban"), ("office-tools", "topic:csv-import stars:>10"),
    ("trades", "topic:restaurant stars:>20"), ("trades", "topic:salon"), ("trades", "topic:property-management stars:>10"),
    ("trades", "topic:field-service"), ("trades", "topic:clinic-management"), ("trades", "topic:gym-management"), ("trades", "topic:repair-shop"),
    ("trades", "topic:construction stars:>10"), ("trades", "topic:logistics stars:>30"), ("trades", "topic:nonprofit stars:>10"),
    ("trades", "topic:freelance stars:>20"), ("trades", "topic:farm-management"),
    ("planning", "topic:business-plan"), ("planning", "topic:okr stars:>10"), ("planning", "topic:financial-modeling stars:>10"),
    ("planning", "topic:business-model-canvas"), ("planning", "topic:startup stars:>200"), ("planning", "topic:indie-hacker"),
    ("planning", "topic:unit-economics"), ("planning", "topic:grant"), ("planning", "topic:competitive-analysis"),
]
QUERIES = {"": QUERIES, "wide": WIDE_QUERIES, "product": PRODUCT_QUERIES}[LIST]

TURN = threading.Lock()

def search(query):
    for wait in (0, 20, 65):
        time.sleep(wait)
        with TURN:
            time.sleep(2.1)  # GitHub allows 30 searches a minute
        r = subprocess.run(["gh", "api", "-X", "GET", "search/repositories", "-f", "q=" + query, "-f", "sort=stars",
                            "-F", "per_page=100"], capture_output=True, text=True)
        if r.returncode == 0:
            return json.loads(r.stdout)["items"]
    raise SystemExit(f"GitHub search failed for {query}: {r.stderr[:200]}")

records = {}
with ThreadPoolExecutor(4) as pool:
    results = pool.map(lambda jq: search(jq[1]), QUERIES)
    for (job, query), items in zip(QUERIES, results):
        print(f"{job:14}{len(items):4}  {query}", flush=True)
        for it in items:
            rec = records.setdefault(it["full_name"].lower(), {
                "name": it["full_name"], "url": it["html_url"], "description": it["description"] or "",
                "license": (it["license"] or {}).get("spdx_id"), "stars": it["stargazers_count"],
                "language": it["language"], "updated": it["pushed_at"][:10], "archived": it["archived"],
                "jobs": []})
            if job not in rec["jobs"]:
                rec["jobs"].append(job)
OUT.write_text(json.dumps(sorted(records.values(), key=lambda r: -r["stars"]), indent=1))
print("total", len(records), file=sys.stderr)
