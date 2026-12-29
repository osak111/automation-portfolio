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

### 3. Capabilities
- **Workflow Automation**: n8n (self-hosted Docker), Dify, webhooks, REST APIs, CRM/Calendar/Slack/Telegram integrations
- **Python & Data**: Web scraping (public sites & APIs), CSV/Excel/JSON ETL & validation, FastAPI microservices, scheduled jobs
- **Bots & Alerts**: Telegram / Discord bots, monitoring & notification pipelines, Playwright automation

## Contact
- **Email**: `bycjl521@gmail.com`
- **Timezone**: UTC+8 (async overlap with APAC, EU morning, and US handoffs)
