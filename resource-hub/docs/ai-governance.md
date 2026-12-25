# Firm-controlled AI evidence

<!-- guide-refresh-2026-12-24 -->

> **Current implementation guide — reviewed 24 December 2026.** Original research/source dates remain labeled; this refresh updates the prototype response, not the external evidence base. The implemented synthetic prototype follows the proposed permission-first pattern: firm-owned server-held keys, no provider credentials stored in the browser, no tenant data leaving the synthetic workspace, and human sign-off for every legal delivery. AI & Firm Controls opens with those three boundaries before the detailed policy. No real legal-model call, live provider account connection, model certification, automated legal delivery or durable tenant enforcement is implemented. The buyer brief's Week 1 read-only discovery remains proposed. Original sources and design recommendations retain their earlier research dates; the local interaction evidence does not substitute for an independent firm security/legal governance review.

## Current governance boundaries — 24 December 2026

**Current product:** SPA **v12 is the current body**; **v13 is a staged amendment**, never the operative version before human approval. The source document has 42 pages; displayed numbered excerpts end at page 12 (7.1/7.2 p.7; 7.3/7.4 p.8; 9.1 p.10; 10.2 p.11; 11.1 p.12; Exhibit A p.12). The scenario snapshot is **Wednesday 9 December 2026, 09:42:18 ET**, in a 09:00–11:00 ET decision window. Closing is 18 December 2026; access runs 09–18 December, ending at 23:59 ET.

The six screens are **Command, Matter Control, Flight Deck, Client Room, Evidence Library, and AI & Firm Controls**. Command is partner-first, with detailed source health on demand. The contextual rail is compact by default and expands through the persistent trust strip's **Navigation** control. The single synthetic-workspace trust strip includes buyer entry to [the pilot brief](../../pilot.html). Flight Deck handles sign-off, exception routing and audit export—not a duplicate drafting document. Client Room puts signing readiness and outstanding uploads before its collapsed activity history. Evidence Library offers an explicit clause/precedent comparison workflow and does not modify Atlas. AI Controls opens with three boundaries: **firm-owned server-held keys; no tenant data leaves in the synthetic prototype; human sign-off for every legal delivery**.

Meridian remains synthetic and self-contained. This is not live-connector, real-legal-model, credential-storage, migration, SOC 2, pricing or production-release proof. A **Week 1 read-only discovery pilot is proposed**, not completed work.

Accessed 24 December 2026. These sources support a proposed local AI control design, not any live provider connection.

## Verified sources

**ABA Formal Opinion 512, 29 July 2024.** Lawyers must evaluate confidentiality, informed consent, competence, supervision and review before using generative AI with client information. Engagement terms and client outside-counsel guidelines matter. Generic engagement-letter boilerplate is not sufficient for informed consent. https://www.lawnext.com/wp-content/uploads/2024/07/aba-formal-opinion-512.pdf

**OpenAI enterprise privacy, updated 8 January 2026.** Business and API data are not used for model training by default. API inputs and outputs may be retained up to 30 days except eligible zero-data-retention endpoints/use cases. Zero data retention and no model training are separate commitments. https://openai.com/enterprise-privacy/

**Anthropic commercial privacy, 16 March 2026.** Commercial API/Console/Team/Enterprise data is not used for training unless the customer opts into the Development Partner Program or explicitly shares feedback/training material. Consumer Free/Pro/Max policies differ. https://privacy.claude.com/en/articles/7996885-how-do-you-use-personal-data-in-model-training

## Recommended design

Offer an optional provider-neutral AI connector with firm-approved providers, centrally controlled tenant and model allowlists, workspace/private or regional endpoints, service-account credentials held server-side, and a policy snapshot approved by the firm. The organization controls allowed tasks, source visibility, client consent, data minimization, retention, cost caps and reviewer requirements. A firm-level prompt is only one layer; it cannot replace deterministic authorization, tool execution boundaries or validation.

Use a local simulated policy editor for the prototype. Do not accept or store real API keys in browser storage, transmit client text, or claim enforcement. A production implementation must authorize before retrieval, validate every substantive claim, bind approvals to current sources and policy, and keep human review mandatory. Source content is untrusted data and cannot alter system rules. Marketing language should distinguish not used for training, contractual retention, and zero data retention.

The host law firm chooses its account and governs deployment; a lawyer should not independently connect an unapproved consumer account. Approval and consent remain organization-specific. A provider-neutral UI can show OpenAI, Azure OpenAI and Anthropic-compatible endpoints as configuration examples, but the prototype performs no calls.
