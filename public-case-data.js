/* Verified public opinions, accessed 2026-12-24. No private client records.
   Summaries and proposed evidence practices are research aids, not legal advice. */
window.MeridianPublicCases = {
  version: '2026-12-24-public-v1',
  accessed: '2026-12-24',
  disclaimer: 'Public court records; summaries and synthetic snapshots are illustrative research, not legal advice or live client matters.',
  cases: [
    {
      id: 'akorn-fresenius',
      name: 'Akorn v. Fresenius Kabi',
      court: 'Delaware Court of Chancery',
      docket: 'C.A. No. 2018-0300-JTL',
      decided: '2018-10-01',
      jurisdiction: 'Delaware',
      type: 'Contract close',
      tags: ['Merger agreement', 'Material adverse effect', 'Outside date'],
      summary: 'The Court denied specific performance after finding that the buyer validly refused to close and was entitled to terminate the merger agreement.',
      finding: 'A material adverse effect and covenant breaches prevented closing conditions from being satisfied. The decision required interpreting interconnected contract provisions and factual evidence, not a single isolated clause.',
      excerpt: 'Fresenius could not exercise this termination right, however, if Fresenius was in material breach of its own obligations under the Merger Agreement.',
      locator: 'Memorandum Opinion, introductory contract overview, printed page 2',
      url: 'https://courts.delaware.gov/Opinions/Download.aspx?id=279250',
      source_title: 'Delaware Supreme Court: Akorn opinion PDF',
      practice: 'Show a closing-condition map with source, owner, dependency and evidence freshness. Separate negotiated obligations from a generated summary.',
      workspace_lesson: 'A status chip alone cannot answer “can we close?” Missing or conflicting conditions require human review.'
    },
    {
      id: 'ab-stable',
      name: 'AB Stable VIII v. Maps Hotels & Resorts',
      court: 'Delaware Court of Chancery',
      docket: 'C.A. No. 2020-0310-JTL',
      decided: '2020-11-30',
      jurisdiction: 'Delaware',
      type: 'Contract close',
      tags: ['COVID-19', 'Ordinary course', 'Natural disaster exception'],
      summary: 'The Court found that the COVID-19 pandemic fell within an MAE definition exception, but extensive pandemic-related business changes breached the ordinary-course covenant.',
      finding: 'The pandemic was not a MAE as defined because of a natural-disaster/calamity exception. Independent ordinary-course covenant changes nonetheless failed the closing condition. Separate inquiries matter.',
      excerpt: 'Consequently, the business of Strategic and its subsidiaries did not suffer a Material Adverse Effect as defined in the Sale Agreement.',
      locator: 'Memorandum Opinion, summary of COVID issues, opening analysis',
      url: 'https://courts.delaware.gov/Opinions/Download.aspx?id=313600',
      source_title: 'Delaware Chancery: AB Stable memorandum opinion',
      practice: 'Keep separate source-backed cards for each condition. Explain why an exception does or does not apply. Do not merge “MAE” and “ordinary course” into one generic readiness gate.',
      workspace_lesson: 'The same event can have different legal consequences under different provisions.'
    },
    {
      id: 'mata-avianca',
      name: 'Mata v. Avianca',
      court: 'U.S. District Court, S.D. New York',
      docket: '22-cv-1461 (PKC)',
      decided: '2023-06-22',
      jurisdiction: 'New York',
      type: 'AI verification',
      tags: ['Fabricated citations', 'Human review', 'Court sanctions'],
      summary: 'The Court sanctioned counsel for submitting a filing with fabricated case citations after receiving six purported judicial decisions that did not exist.',
      finding: 'The incident demonstrates the failure of unsupported citation verification. A model’s confident prose and a lawyer’s claim of review are not evidence that a legal authority exists or supports a proposition.',
      excerpt: 'Respondents abandoned their responsibilities when they submitted non-existent judicial opinions with fake quotes and citations created by the artificial intelligence tool ChatGPT, then continued to stand by the fake opinions after judicial orders called their existence into question.',
      locator: 'Opinion and Order on Sanctions, printed page 1, ECF No. 54',
      url: 'https://docs.justia.com/cases/federal/district-courts/new-york/nysdce/1:2022cv01461/575368/54/0.pdf',
      source_title: 'Mata v. Avianca: sanctions opinion, public court copy',
      practice: 'Require a real authority record with a canonical source locator and supporting passage before release. Withhold missing authority and preserve a human approval gate.',
      workspace_lesson: 'A citation drawer showing unrelated material is not proof that a legal proposition is supported.'
    },
    {
      id: 'lola-skadden',
      name: 'Lola v. Skadden & Tower Legal Staffing',
      court: 'U.S. Court of Appeals, Second Circuit',
      docket: '14-3845-cv',
      decided: '2015-07-23',
      jurisdiction: 'New York',
      type: 'Review evidence',
      tags: ['Document review', 'Professional responsibility', 'Work allocation'],
      summary: 'The Second Circuit vacated dismissal and remanded an FLSA overtime dispute about whether document-review work was the practice of law under North Carolina law.',
      finding: 'The reviewed opinion concerns overtime and whether review involved legal judgment. It does not establish a data-access rule. It is included as a review-work scenario, not a public-access or AI incident.',
      excerpt: 'We find that accepting the allegations as pleaded, Lola adequately alleged in his complaint that his document review was devoid of legal judgment such that he was not engaged in the practice of law, and remand for further proceedings.',
      locator: 'Opinion, opening holding, printed page 3',
      url: 'https://law.justia.com/cases/federal/appellate-courts/ca2/14-3845/14-3845-2015-07-23.html',
      source_title: 'Second Circuit: Lola opinion, Justia public opinion copy',
      practice: 'Make review responsibility and jurisdiction visible. Preserve the distinction between clerical review, supervised legal work and a lawyer’s own legal judgment.',
      workspace_lesson: 'Do not label a human as “lawyer review complete” if they only screened a queue for responsiveness.'
    }
  ],
  guides: [
    {id:'aba512',title:'ABA Formal Opinion 512',date:'2024-07-29',url:'https://www.lawnext.com/wp-content/uploads/2024/07/aba-formal-opinion-512.pdf',note:'Confidentiality, informed consent, supervision and review of generative AI outputs.'},
    {id:'openai-privacy',title:'OpenAI enterprise privacy',date:'2026-01-08',url:'https://openai.com/enterprise-privacy/',note:'Business data is not used for training by default; API retention differs from zero data retention.'},
    {id:'anthropic-commercial',title:'Anthropic commercial privacy',date:'2026-03-16',url:'https://privacy.claude.com/en/articles/7996885-how-do-you-use-personal-data-in-model-training',note:'Commercial accounts differ from consumer accounts; training opt-ins and processing terms must be checked.'}
  ]
};
