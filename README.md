# Automation, n8n & AI Agent Portfolio

Ready-to-deploy workflows, Python automation scripts, web research & structured Agent Fetching pipelines.

## Featured Samples

### 1. [White-Label Missed-Call & Form Lead Follow-Up + AI Qualification (`n8n`)](./workflows/lead-followup-ai-qualification.json)
- **Use case**: Service businesses (US / UK / AU / EU) automating inbound lead intake from forms or missed calls.
- **Pipeline (10 nodes)**: Webhook intake → field normalization → contact validation → OpenAI JSON-mode scoring/qualification → defensive parse fallback → Twilio instant SMS follow-up + Cal.com booking sync → Slack/Telegram owner alert.
- **Design**: Environment-variable credentials so a single workflow clones cleanly across white-label clients.
- **Turnaround**: 24–48h per customized client deployment.

### 2. [Multi-Source Public Web Agent Fetching Sample (`JSONL`)](./samples/agent-fetching-sample.jsonl)
- **Use case**: Structured trajectory datasets & competitive research pipelines with full tool I/O and explicit `成功 / 部分成功 / 失败` error logging.
- **Compliance**: 100% public read-only sources, desensitized, zero PII or secrets.

### 3. [AuraForge · Interactive Story UI Beautifier Agent Demo (`Live`)](https://osak111.github.io/automation-portfolio/demos/story-ui-beautifier/)
- **Source**: [`demos/story-ui-beautifier/index.html`](./demos/story-ui-beautifier/index.html)
- **Use case**: Single-file interactive prototype for AI story / Tavern-style narrative UI generation and iterative local refinement.
- **Capabilities demonstrated**:
  - JSON world-setting parsing with automatic theme & layout direction inference (sci-fi, xianxia, cyberpunk, archive)
  - 4 decoupled CSS-token visual themes with zero structural drift
  - Top vs. sidebar status-rail layout switching
  - Scoped natural-language local patches (`highlight-edit` target indicator + version log + multi-step undo)
  - Overflow-safe numeric bars (`99,999` stress test) and `390×844` mobile frame preview

### 4. [Messy Document → Structured JSON / CSV / SQLite ETL Pipeline (`Python`)](./pipelines/doc-to-structured-etl/)
- **Use case**: Productized `$150 / 1-day` pattern turning messy invoices, emails, or web snippets into clean, deduplicated datasets with zero silent data loss.
- **Highlights**: Zero external dependencies (Python 3.10+ stdlib), SHA-256 composite deduplication, explicit quarantine table (`records` + `quarantine`), simultaneous JSON/CSV/SQLite exports, and passing unit tests.

### 5. Capabilities
- **Workflow Automation**: n8n (self-hosted Docker), Dify, webhooks, REST APIs, CRM/Calendar/Slack/Telegram integrations
- **Python & Data**: Web scraping (public sites & APIs), CSV/Excel/JSON ETL & validation, FastAPI microservices, scheduled jobs
- **Bots & Alerts**: Telegram / Discord bots, monitoring & notification pipelines, Playwright automation

## Contact
- **Email**: `bycjl521@gmail.com`
- **Timezone**: UTC+8 (async overlap with APAC, EU morning, and US handoffs)
