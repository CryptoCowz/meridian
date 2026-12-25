# Security, access, sharing, sync, audit, and AI-risk evidence

<!-- guide-refresh-2026-12-24 -->

> **Current implementation guide — reviewed 24 December 2026.** Original research/source dates remain labeled; this refresh updates the prototype response, not the external evidence base. The refreshed AI & Firm Controls screen opens with firm-owned server-held keys, no tenant data leaving the synthetic workspace, and human sign-off for every legal delivery. Flight Deck supports local review/exception/export without transmitting legal materials to a model; Client Room shows signing/upload readiness before history; Evidence Library never modifies Atlas. These demonstrations do not implement live provider connection, tenant SSO, ethical walls, authenticated permissions, encryption verification, SOC 2 certification or production audit retention. The private harness's historical synthetic checks must remain distinct from current public audit/live checks. Original security and AI sources remain evidence at their original dates, not a new legal or security assessment.

## Current security/AI response — 24 December 2026

**Current product:** SPA **v12 is the current body**; **v13 is a staged amendment**, never the operative version before human approval. The source document has 42 pages; displayed numbered excerpts end at page 12 (7.1/7.2 p.7; 7.3/7.4 p.8; 9.1 p.10; 10.2 p.11; 11.1 p.12; Exhibit A p.12). The scenario snapshot is **Wednesday 9 December 2026, 09:42:18 ET**, in a 09:00–11:00 ET decision window. Closing is 18 December 2026; access runs 09–18 December, ending at 23:59 ET.

The six screens are **Command, Matter Control, Flight Deck, Client Room, Evidence Library, and AI & Firm Controls**. Command is partner-first, with detailed source health on demand. The contextual rail is compact by default and expands through the persistent trust strip's **Navigation** control. The single synthetic-workspace trust strip includes buyer entry to [the pilot brief](../../pilot.html). Flight Deck handles sign-off, exception routing and audit export—not a duplicate drafting document. Client Room puts signing readiness and outstanding uploads before its collapsed activity history. Evidence Library offers an explicit clause/precedent comparison workflow and does not modify Atlas. AI Controls opens with three boundaries: **firm-owned server-held keys; no tenant data leaves in the synthetic prototype; human sign-off for every legal delivery**.

Meridian remains synthetic and self-contained. This is not live-connector, real-legal-model, credential-storage, migration, SOC 2, pricing or production-release proof. A **Week 1 read-only discovery pilot is proposed**, not completed work.

**Research date:** 2026-12-24  
**Scope:** Publicly reported iManage user concerns; iManage security and AI safeguards; lawyer confidentiality policy; public hallucination case evidence.  
**Status:** Complete within the requested search/fetch budget. The evidence below is not a prevalence estimate and does not establish a systemic iManage defect or breach.

## Verified observations

### 1. Public user complaint: sharing limits, link/mobile friction

A Reddit thread in r/biglaw titled “Imanage SUCKS” asks what cloud document-sharing application firms use. In a comment displayed on the fetched page, user `u/NoMoreUSACFees` wrote: “I can’t stand iManage. The document sharing limitations are a pain in the ass, and UI is clunky and unnecessarily complicated.” Another commenter asked what the sharing limitations were, so the thread records a complaint but not a fully specified failure mode. The same page includes a later comment describing the Work 10 web version as “hinky,” saying it was “almost impossible to find anything,” and reporting crashes when saving a small email. A separate comment says the link is “glitchy and not mobile device friendly.” These are user observations in one public thread, not verified product defects or evidence of frequency. [1]

The thread also contains a positive observation about tracking: a commenter said, “I like how it shows when people opened your doc,” while another said the tracking feature “does nothing except fuel your anxiety” and that the link was glitchy. This is relevant to audit/engagement expectations, but it does not establish what audit trail iManage retains, how long it retains it, or whether the feature was iManage Work, iManage Share, or a firm-specific configuration. [1]

### 2. iManage’s documented permission and external-access model

The current iManage Work help page states that search results are filtered by a user’s access rights: “Even search results are filtered according to a user’s access rights.” It describes both role-based security and object-based access rights, with container permissions inherited by items in the container. The page also says an external user is “a special type of iManage Work user account” that an administrator must set up for people outside the organization. It lists document-level choices including “Full Access, Read Only, Read/Write, No Access, or Remove.” [2]

The same documentation says iManage uses an optimistic security model by default, under which the greater access privilege applies when privileges conflict, while noting that some systems can be configured for a pessimistic model. It also states that the author and operator “always have Full Access,” regardless of the default security level. These are documented control behaviors and configuration rules, not evidence that a particular customer misconfigured permissions or experienced unauthorized access. [2]

### 3. iManage’s current AI retrieval and governance claims

On its Ask iManage product page, iManage says the assistant can “search your entire repository” and provide “cited answers,” while keeping documents “inside of the trusted iManage platform.” The page describes the product as “permission-aware,” says it is “aligning with your permissions, security standards, and governance policies,” and claims it “draws only from real documents” rather than generating unsupported content. [3]

The same page says that AI-processed data “stays on the iManage platform” and “retains all of the security and governance protections delivered by iManage.” It also says third-party AI tools can be used while retaining iManage security and governance protections. These are vendor claims. The fetched page does not provide an independent benchmark of hallucination rates, a detailed retrieval-evaluation protocol, a complete audit-log specification, or customer-level evidence that permission filtering works in every deployment. [3]

### 4. iManage security datasheet: certifications, encryption, monitoring, and privileged access

The iManage security datasheet lists ISO 27001 with ISO 27017, ISO 27018, and ISO 27701 controls; CSA STAR Level 2; ISO 22301; and an annual Type 2 SOC 2 report covering security, availability, confidentiality, integrity, and privacy. It states: “All data is encrypted using standards compliant systems” and that data in transit is encrypted via HTTPS/TLS. It also states that iManage uses a SIEM for anomalous-event monitoring, provides “24 x 7 monitoring and escalation of security events,” and limits the number of iManage employees with access to a dedicated customer environment, with customer-environment access requiring two-factor authentication. [4]

The datasheet is dated January 2021 in its filename and contains a “Privacy Shield” reference. Those details make it useful as a public description of controls, but not as a current assurance report. The page does not itself show a breach, a customer audit log, or the current contractual retention/notification terms. [4]

### 5. ABA Formal Opinion 512: confidentiality and independent verification

ABA Formal Opinion 512, dated July 29, 2024, says lawyers using generative AI must consider duties including competence, client-information protection, candor to the tribunal, and supervision. It states that generative AI can produce “ostensibly plausible responses that have no basis in fact or reality” and that reliance on output “without an appropriate degree of independent verification or review” could violate the duty of competent representation. [5]

On confidentiality, the opinion says lawyers must make “reasonable efforts to prevent the inadvertent or unauthorized disclosure of, or unauthorized access to, information relating to the representation of the client.” Before inputting client information into a GAI tool, lawyers must evaluate risks of disclosure or access by people outside the firm and by people inside the firm who may not protect the information. The opinion treats the assessment as fact-dependent on the client, matter, task, and tool. [5]

This is a primary professional-policy source, not an iManage-specific finding. It supplies the control expectations against which any legal-DMS AI feature could be assessed.

### 6. Mata v. Avianca: a court-record hallucination failure mode

In the June 22, 2023 sanctions opinion, the Southern District of New York wrote that lawyers “submitted non-existent judicial opinions with fake quotes and citations created by the artificial intelligence tool ChatGPT,” then “continued to stand by the fake opinions.” The court found that the filing caused harms including wasted opposing-party and court time and potential harm to the reputation of courts and parties. It later described multiple fabricated authorities and noted that the attorneys had failed to independently confirm the cases. [6]

Mata v. Avianca is a third-party incident involving ChatGPT and lawyers, not iManage. It illustrates why retrieval grounding, citations, human verification, and matter-level confidentiality controls matter. It does not show that iManage Assistant or Knowledge+ produced fabricated authorities, exposed client data, or caused sanctions.

## Interpretation: observations versus hypotheses

**Observed:** A public user complained about iManage sharing limitations and described link/mobile friction. Other public comments described search, saving, and cloud/web usability problems. The page also records a positive view of opened-document tracking. [1]

**Observed:** iManage publicly documents external-user accounts, object- and role-based access, permission-filtered search, configurable conflict resolution, and explicit access levels. [2]

**Observed:** iManage markets Ask iManage as cited, repository-grounded, permission-aware, and operating inside the iManage platform. [3]

**Observed:** iManage’s public security datasheet describes encryption, monitoring, certifications, limited privileged access, and two-factor authentication for customer-environment access. [4]

**Observed:** ABA Opinion 512 requires lawyers to evaluate confidentiality and unauthorized-access risks and to independently verify GAI output. Mata demonstrates a concrete legal filing failure when that verification failed. [5] [6]

**Hypotheses for product/UX validation, not reported facts:** Users may experience a gap between granular internal permissions and practical external sharing workflows. Link-based sharing and access tracking may create mobile usability and trust friction. Permission-aware retrieval could reduce unauthorized AI exposure only if matter/container permissions, group membership, external-user setup, and indexing remain synchronized. Cited retrieval can reduce hallucination risk, but citations alone do not prove factual correctness or complete retrieval.

**Unknown frequency:** The fetched public material does not establish how common sharing-limit complaints, mobile/link problems, sync errors, audit-trail gaps, hallucinations, or unauthorized-access events are among iManage customers. No fetched source reports an iManage breach or a confirmed iManage AI confidentiality incident. No fetched source verifies Knowledge+ behavior separately from Ask iManage.

## Gaps

The requested evidence budget was capped at eight searches and six page fetches; all six fetches were used. The fetched sources did not verify a concrete iManage sync failure, a detailed audit-log retention/export specification, a current independent assessment of Ask iManage hallucination rates, or a post-2023 sanctions case tied to iManage. G2/Capterra results were not used as evidence because the fetched public Reddit thread provided a more concrete, quotable complaint and the review pages did not expose a verified complaint in the returned text.

## References

[1]: https://www.reddit.com/r/biglaw/comments/ykqt25/imanage_sucks/ "Reddit r/biglaw: Imanage SUCKS"
[2]: https://docs.imanage.com/cloud/work-web-help/en-US/Managing_security.html "iManage Work help: Managing security"
[3]: https://imanage.com/imanage-products/the-imanage-platform/ai/ask-imanage/ "iManage: Ask iManage"
[4]: https://imanage.com/media/4xmfqvhm/security-cert-system-sec-datasheet-jan2021-web_v2.pdf "iManage: Security certification and system security datasheet"
[5]: https://www.lawnext.com/wp-content/uploads/2024/07/aba-formal-opinion-512.pdf "ABA Formal Opinion 512: Generative Artificial Intelligence Tools"
[6]: https://www.ctd.uscourts.gov/sites/default/files/Mata-v.-Avianca.pdf "U.S. District Court, S.D.N.Y.: Mata v. Avianca, Opinion and Order on Sanctions"
