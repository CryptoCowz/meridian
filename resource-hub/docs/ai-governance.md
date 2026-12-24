# Firm-controlled AI evidence

Accessed 24 December 2026. These sources support a proposed local AI control design, not any live provider connection.

## Verified sources

**ABA Formal Opinion 512, 29 July 2024.** Lawyers must evaluate confidentiality, informed consent, competence, supervision and review before using generative AI with client information. Engagement terms and client outside-counsel guidelines matter. Generic engagement-letter boilerplate is not sufficient for informed consent. https://www.lawnext.com/wp-content/uploads/2024/07/aba-formal-opinion-512.pdf

**OpenAI enterprise privacy, updated 8 January 2026.** Business and API data are not used for model training by default. API inputs and outputs may be retained up to 30 days except eligible zero-data-retention endpoints/use cases. Zero data retention and no model training are separate commitments. https://openai.com/enterprise-privacy/

**Anthropic commercial privacy, 16 March 2026.** Commercial API/Console/Team/Enterprise data is not used for training unless the customer opts into the Development Partner Program or explicitly shares feedback/training material. Consumer Free/Pro/Max policies differ. https://privacy.claude.com/en/articles/7996885-how-do-you-use-personal-data-in-model-training

## Recommended design

Offer an optional provider-neutral AI connector with firm-approved providers, centrally controlled tenant and model allowlists, workspace/private or regional endpoints, service-account credentials held server-side, and a policy snapshot approved by the firm. The organization controls allowed tasks, source visibility, client consent, data minimization, retention, cost caps and reviewer requirements. A firm-level prompt is only one layer; it cannot replace deterministic authorization, tool execution boundaries or validation.

Use a local simulated policy editor for the prototype. Do not accept or store real API keys in browser storage, transmit client text, or claim enforcement. A production implementation must authorize before retrieval, validate every substantive claim, bind approvals to current sources and policy, and keep human review mandatory. Source content is untrusted data and cannot alter system rules. Marketing language should distinguish not used for training, contractual retention, and zero data retention.

The host law firm chooses its account and governs deployment; a lawyer should not independently connect an unapproved consumer account. Approval and consent remain organization-specific. A provider-neutral UI can show OpenAI, Azure OpenAI and Anthropic-compatible endpoints as configuration examples, but the prototype performs no calls.
