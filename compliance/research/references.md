# Reference facts for the NITDA DSGF compliance pack

Project: NITDA Social Media Trends Analytics Platform (AI) Development, Phase II (contractor: BeeSoft).
Researched: 2026-11-22. These are research notes for drafting, not legal advice.

**Tags**
- `[confirmed]`: confirmed, read on the page. The primary or official source was opened on 2026-11-22.
- `[secondary]`: secondary source, such as a law firm, the press, a third-party summary or a search-result snippet. Check it before you quote it as authoritative.
- `[not found]`: searched for and not found publicly. Do not assert it.

**How the sources were read.** NITDA, NDPC and NIST PDFs were downloaded, converted to text with pdftotext, and the relevant sections were read in full. Web pages were read with a fetch tool. A dagger (†) marks a figure that was checked again against the raw page HTML, Markdown or JSON. Prices are in USD unless stated, as read on 2026-11-22. Source IDs such as [S1-1] are listed at the end of each section.

---

## 0. Key flags (facts that change what the documents can claim)

| # | Fact | Tag |
|---|---|---|
| F1 | No public NITDA document mentions "DSGF", "DSGF v4", "Annex III", "ATSC", "Central Software Registry", "DS Clearance Certificate", "Deployment Approval (Go-Live Gate)", "ITSA&G" or the 15 and 10 working-day ITD SLAs. The checklist is the only source for these, so request the DSGF text from NITDA ITD. | [not found] |
| F2 | The public NITDA instruments that cover the same ground date from 2026: the IT Project Clearance Guidelines 2026 (signed April 2026), the Compliance Assurance Firm (CAF) licensing guideline 2026, and the three guidelines of the "National Software Quality Assurance Framework" (Software Development, Software Testing, and Testing Organisations Licensing; all signed 14 July 2026). | [confirmed] |
| F3 | The NITDA Testing Guideline sets OWASP ASVS L3, L2 or L1 for software Class A, B or C. It requires SAST and SCA for all software, DAST and secrets scanning for Class B and above, and IAST, API fuzzing and penetration testing for Class A. A NITDA-licensed testing organisation (LSTO) must test and certify the software before deployment. | [confirmed] |
| F4 | `gemini-2.5-flash` is deprecated and shuts down on **1 Dec 2026**, after which API calls auto-route to `gemini-3.5-flash-lite` and are billed at its rates. The code default is `gemini-2.5-flash` (`integrations/ai/gemini.py:47`). | [confirmed†] |
| F5 | Apify's public API returns "Actor with this name was not found" for the actor `apidojo/twitter-scraper`, which the code uses as `TWITTER_THREAD_ACTOR` (`integrations/scraping/apify.py:36`). The other three actors in the code resolve. | [confirmed†] |
| F6 | Under the X Developer Agreement, X content may be made available to a "Government End User" only on an Enterprise plan. Surveillance, intelligence gathering, monitoring of protests and profiling by political or religious affiliation are prohibited without X's written approval. The X Terms of Service prohibit scraping and set liquidated damages of US$15,000 per 1,000,000 posts accessed in any 24-hour period. | [confirmed] |
| F7 | Under GAID 2025 Art. 28(3), a DPIA must be done and filed with the NDPC for (among other cases) profiling, systematic monitoring, sensitive data, innovative technology and cross-border transfer. It must be done before processing starts and signed by an NDPC-accredited DPO. Political opinions count as sensitive personal data (NDPA s.65). | [confirmed] |
| F8 | On residency, the National Cloud Computing Guideline 2026 (mandatory, effective 1 Jan 2027) requires sovereign data at Level 2 and above to be hosted in Nigeria by default. Level 2 cross-border hosting needs prior NITDA authorisation, and Level 4 data may not leave Nigeria. By contrast, the Gemini Developer API makes no residency commitment, and Resend stores all account data in the US. | [confirmed] |

---

## 1. NITDA DSGF, the IT Project Clearance regime and the software QA framework

### 1.1 The DSGF itself: what is and is not public

| Item | Finding | Tag | Src |
|---|---|---|---|
| Meaning of "DSGF", its version 4, phases, per-stage artefacts, Annex III, appeals and SLAs | No public text. The DSGF is absent from the NITDA regulations page (38 instruments listed on 2026-11-22) and does not turn up in web searches under the expansions "Digital Services/Solutions/Systems Governance Framework". | [not found] | S1-0 |
| "ATSC" (approved technology standards catalogue?) | Not found under any expansion. | [not found] | S1-0 |
| "Central Software Registry (CSR)" | Not found. The nearest public equivalent: NITDA "shall maintain a register of licensed testing organisations and certified software systems … certification status, validity period, and compliance standing" (Testing Guideline s.19), plus a public register of LSTOs (Licensing Guideline s.16). | [not found] / equivalent [confirmed] | S1-5, S1-6 |
| ITSA&G division of the IT Department | Not found on NITDA's department pages. | [not found] | — |
| "DS Clearance Certificate" | Not found. Public equivalents: the "approval and clearance certificate" (Clearance Guidelines 2026 s.8.2(e)); the QA certificate on project completion (s.8.4 and s.8.5); and software certification issued by an LSTO and recognised by NITDA (Testing Guideline s.18). | equivalents [confirmed] | S1-1, S1-5 |
| "Go-Live Gate" | Not found. Public equivalent: "No software system shall be deployed for operational use unless it has undergone testing by a licensed Software Testing Organisation and has been certified". NITDA may approve emergency deployment if the software is tested and certified within 30 days (Testing Guideline s.12). | [confirmed] | S1-5 |
| ITD SLAs (architecture review 15 working days, deployment approval 10 working days) | Not found. The public SLAs are: NITDA evaluates a clearance request within **10 working days**, and the FPI supplies any additional information within **3–5 working days** or the project may be rejected (Clearance Guidelines 2026 s.8.3); the CAF files the QA closure report within **7 days** of completion (s.8.4). NITDA's FAQ still says "within 21 working days", which is older text. | public SLAs [confirmed] | S1-1, S1-3 |

### 1.2 Guidelines for Clearance of IT Projects by Federal Public Institutions 2026 (signed by the DG, April 2026)

| Fact | Tag | Src |
|---|---|---|
| Co-regulatory instrument issued with BPP and the Office of the Auditor-General. Covers all IT projects of Federal Public Institutions (FPIs): development, implementation, enhancement or retirement of systems, applications, infrastructure and services (s.7). | [confirmed] | S1-1 |
| Approval follows an assessment by a NITDA-licensed Compliance Assurance Firm (CAF) and ratification by NITDA (s.8). Submission goes through the ITPC portal (s.8.1(b)). The implementer may not also be the QA firm (s.8.1(d)). | [confirmed] | S1-1 |
| The CAF assesses: justification and deliverables; system integration and interoperability; preference for indigenous content; security and environment suitability; risk mitigation strategy; and adherence to regulations (s.8.1(a)). | [confirmed] | S1-1 |
| NITDA's review covers: organisational mandates; minimisation of project duplication; integration and interoperability; local after-sales capacity; indigenous content; and adherence to regulations. NITDA then issues the "approval and clearance certificate" (s.8.2). | [confirmed] | S1-1 |
| Projects of ₦100m or more need QA by a CAF with NITDA across the whole life cycle, and a certificate is issued on satisfactory completion. Below ₦100m, NITDA does the QA with the FPI (s.8.4). | [confirmed] | S1-1 |
| Thresholds (s.8.6): Tier 1 (₦100m and above) needs clearance, with QA the FPI's responsibility; Tier 2 (₦10m–₦99.99m) needs clearance, with QA NITDA's responsibility; Tier 3 (below ₦10m) needs no clearance and no QA. The scanned table is partly illegible. The FAQ's "no minimum estimated amount" is out of date. | [confirmed] | S1-1, S1-3 |
| Instruments to follow "when conceptualizing" (s.11). **NITDA instruments:** NITDA Act 2007; Clearance Guidelines 2026; CAF Licensing Guidelines 2026; **NGEA**; **Ne-GIF 2019**; NITDA Cybersecurity Framework; National Cloud Computing Policy; NITDA Software Testing and Certification Framework; Guidelines for Nigerian Content Development in ICT 2019. **National laws:** BPP Act 2007; **NDPA 2023**; Fiscal Responsibility Act; FOI Act; **NDEPS**; National Cybersecurity Policy; Nigeria First Policy; Executive Orders 003 and 005. **Standards (where applicable):** ISO/IEC 27001, ISO/IEC 20000, ISO 22301, ISO/IEC 38500, ISO 9001:2015 (printed as "ISO/IEC 900:2015"), COBIT, ITIL, NIST CSF. | [confirmed] | S1-1 |
| The 2026 clearance guidelines contain no appeal mechanism. | [confirmed] (absent from text) | S1-1 |
| Projects must be submitted at the "Conceptualization stage". A Conditional Clearance cannot be used to implement the project. | [confirmed] | S1-3 |
| The IT Project Clearance (ITPC) service is free of charge (Service Charter 2026, s.3). | [confirmed] | S1-4 |

### 1.3 Guidelines for Licensing IT Projects Clearance Compliance Assurance Firms 2026: public artefact list

| Fact | Tag | Src |
|---|---|---|
| For each project design, the CAF submits "Verifiable Regulatory Records (artefacts)" through the ITPC portal (s.9(d)): (i) **Regulatory Compliance Matrix**; (ii) **Risk and Non-Conformance Register**; (iii) **Standards Conformance Report**; (iv) **Indigenous Content and Local Capacity Report**; (v) **Cybersecurity and Data Protection Compliance Report**. | [confirmed] | S1-2 |
| A QA firm must check the project against the clearance conditions and report on the entire project life cycle (s.9). | [confirmed] | S1-2 |
| Appeals apply only to sanctions against a CAF: a written appeal within **2 weeks** to an independent body or redress panel appointed by NITDA (s.17(d)). | [confirmed] | S1-2 |

### 1.4 National Software Quality Assurance Framework (three guidelines signed 14 July 2026; each takes effect "on a date issued by NITDA")

**Software Development Guideline** [S1-7]

| Fact | Tag |
|---|---|
| "Software" includes any "artificial intelligence system, algorithmic decision-making tool … or data processing pipeline" (s.8). The guideline applies to third-party vendors and international contractors, and to private software that interfaces with government systems or processes government data (s.5). | [confirmed] |
| Requirements are risk-based on Class A, B or C (s.9). A structured SDLC is required; Agile is allowed if all phases are documented (s.11). Software must be validated before deployment (s.12). | [confirmed] |
| Required documentation (s.13): an SRS per ISO/IEC/IEEE 29148:2018; architecture (overview, component diagrams, DFDs, design decisions, technology stack); API docs (endpoints, authentication and authorisation, error handling, rate limiting); user docs; developer docs (including dependency management); configuration docs (including environment variables); release notes and changelog; security docs (architecture, policies, vulnerability management, **penetration testing reports**, user access control); operational docs (deployment, monitoring and alerts, backup and recovery, **DR plan**, maintenance); licensing docs (including **third-party licenses**). | [confirmed] |
| Security (s.14): mitigate the OWASP Top 10, and "Compliance with the OWASP Application Security Verification Standard (ASVS) is also required"; keep detailed audit trails with **tamper-evident (cryptographic) logs**. AI and emerging technology need "additional safeguards, transparency measures, and governance controls". | [confirmed] |
| WCAG 2.1 AA is the minimum for citizen-facing systems (s.15). Interoperability requires standardised data formats and API compatibility with government systems (s.16). | [confirmed] |
| Compliance "shall form part of the requirements for IT Project Clearance for all government software systems" (s.18). SBOM, SPDX and CycloneDX are **not named**. | [confirmed] |

**Software Testing Guideline** [S1-5]

| Fact | Tag |
|---|---|
| The LSTO submits test documentation to NITDA (s.14): requirement analysis, test plan, test design (including the traceability matrix), test environment, execution, defect management, reporting and closure. The acceptance criteria require the software to be "free of any critical or high-risk defects". Test data should be anonymised, pseudonymised or synthetic where practicable. | [confirmed] |
| Security verification is against **OWASP ASVS Level 3 (Class A), Level 2 (Class B), or Level 1 (Class C)** (s.15). Methods (s.16): **SAST and SCA for all systems**; **DAST and secrets scanning for Class B and above**; **IAST, API fuzzing, and structured penetration testing for Class A**. The guideline also lists "vulnerability assessments and penetration testing" and testing requirements for AI. | [confirmed] |
| Certification must be renewed after "significant changes", which include changes to architecture, integrations, **hosting environment**, security architecture, **data classification** and functionality (s.8, s.18). | [confirmed] |

**Software Testing Organisations Licensing Guideline** [S1-6]

| Fact | Tag |
|---|---|
| Software is scored 1–5 on each of 5 dimensions: Safety & Criticality; Regulatory & Compliance; Architecture & Integration; Data Sensitivity & Scale; Performance & Availability. **Class A** = 18–25 points or any dimension at 5; **Class B** = 11–17 points with no dimension at 5; **Class C** = 5–10 points with no dimension above 3. | [confirmed] |
| Software is automatically Class A if it is safety-critical, CNII (including "election systems"), large-scale financial, a national security system ("Military, intelligence, law enforcement critical systems"), or a mass public service serving more than 5m citizens. | [confirmed] |
| Data Sensitivity scores: 3 = PII for 10,000–100,000 users; 4 = more than 100,000 user profiles; 5 = biometric data, health data or "classified government data". Regulatory scores: 3 = NDPA; 4 = NDPA plus GDPR plus industry standards. | [confirmed] |
| The software owner declares a presumptive class, which NITDA may change. There is a **30-day appeal window** on classification, and the class is reviewed annually (s.12). | [confirmed] |

### 1.5 AI governance: public reference points (DSGF Annex III itself is not public)

| Fact | Tag | Src |
|---|---|---|
| The contents of DSGF Annex III (model documentation, training and evaluation data, bias and fairness, explainability, human oversight). | [not found] | — |
| The National AI Strategy (FMCIDE, September 2025) has 5 pillars: (1) Building Foundational AI Infrastructure; (2) Building and Sustaining a World-class AI Ecosystem; (3) Accelerating AI Adoption and Sector Transformation; (4) Ensuring Responsible and Ethical AI Development; (5) Developing a Robust AI Governance Framework. Objective 4.1 calls for ethical principles "addressing fairness, transparency, accountability, privacy, and human well-being" and "a standardised assessment tool". | [confirmed] | S1-8 |
| Whether the National Assembly has formally adopted the strategy: reports conflict. | [secondary] | S1-9 |
| GAID Art. 43 (emerging technologies, including AI) requires the controller to document its technical and organisational parameters and file them with the compliance audit return (CAR). These must cover the right not to be subject to solely automated decisions, the right to be forgotten, sensitive data, children and vulnerable groups, cross-border flows, and privacy by design. The DPIA must assess "disparate outcomes" and the Data Subject Vulnerability Indexes (Schedule 6). The controller should test in low-risk environments, then retool and retest, and then monitor continuously. Under Art. 44 the controller may benchmark against the UN resolution on AI. | [confirmed] | S3-2 |

**Sources §1.**
- S1-0: https://nitda.gov.ng/regulations/
- S1-1: https://nitda.gov.ng/wp-content/uploads/2026/05/Guidelines_for_Clearance_of_Information_Technology_Projects_by_FPIs_2026_signed.pdf. The 2025 version, v6e, has the same 10-day SLA and tiers: https://nitda.gov.ng/wp-content/uploads/2025/02/Guidelines-for-Clearance-of-IT-Projects-for-Federal-Public-Institutions_Version_6e-1.pdf
- S1-2: https://nitda.gov.ng/wp-content/uploads/2026/05/Guideline-for-Licensing-IT-Projects-Clearance-Compliance-Assurance-Firms_Signed.pdf
- S1-3: https://nitda.gov.ng/faq/ and https://nitda.gov.ng/it-project-clearance/
- S1-4: https://nitda.gov.ng/wp-content/uploads/2026/06/NITDA-SERVICE-CHARTER-FINAL-2026.pdf
- S1-5: https://nitda.gov.ng/wp-content/uploads/2026/08/National-Software-Testing-Guideline-Signed.pdf
- S1-6: https://nitda.gov.ng/wp-content/uploads/2026/08/Software-Testing-Organisations-Licensing-Guideline-Signed.pdf
- S1-7: https://nitda.gov.ng/wp-content/uploads/2026/08/National-Software-Development-Guideline-Signed.pdf
- S1-8: https://ncair.nitda.gov.ng/wp-content/uploads/2025/09/National-Artificial-Intelligence-Strategy-19092025.pdf
- S1-9: https://oecd.ai/en/dashboards/policy-initiatives/national-artificial-intelligence-strategy-nais and https://thesun.ng/nigeria-finalises-ai-strategy-eyes-large-language-model-leadership/

---

## 2. Ne-GIF and the Nigerian Government Enterprise Architecture (NGEA)

| Fact | Tag | Src |
|---|---|---|
| **Ne-GIF** is Version 1.2 of August 2019 (v1.0 May 2018, v1.1 August 2018), document identifier NIG-NITDA.10. Its enforcement category is "**Recommended**". The audience includes ICT product and service providers to public institutions. | [confirmed] | S2-1 |
| Ne-GIF has 3 core principles: IT Standardization; Process Integration; Efficient Public Service Delivery. It has 10 sub-principles (Appendix A.10): Openness, Portability, Transparency, Flexibility, Accessibility, Reusability, Security, Privacy, Scalability, Heterogeneity. The text says: "There is need to subject all e-Government/IT systems of MDAs to these principles." | [confirmed] | S2-1 |
| Ne-GIF defines three levels of interoperability: organisational, semantic and technical. | [confirmed] | S2-1 |
| Ne-GIF recommends: open standards; web resources in XML/JSON; open-standard APIs for every MDA; REST for web services; XML for service messages; Data Interoperability Standards 2016, Parts 3–6 (syntactic); NITDA's Standards & Guidelines for Government Websites; and W3C's Open Web Platform and Web Applications on Mobile. | [confirmed] | S2-1 |
| The Ne-GIF security layer requires open security protocols, security designed in with interoperability in mind, the National Information Systems and Network Security Standards & Guidelines, NITDA's data protection guidelines and international PKI standards. Governance is through a Ne-GIF Governing Committee. | [confirmed] | S2-1 |
| **NGEA** is Version 1.0 of March 2019, document identifier NIG-NITDA.11. Its enforcement category is "**Recommended**". | [confirmed] | S2-2 |
| NGEA has 8 principles: Partnership & Collaboration; Interoperability & Data Exchange; Simplicity; Efficiency; Capability; Local Content & Context; Alignment; Sustainability. | [confirmed] | S2-2 |
| NGEA's structure is an Operating Model (Whole-of-Government, "OneGov"), an EA framework and an IT Engagement Model (NITEM). Its reference models, derived from FEAF, are Business (BRM), Service (SRM), Data (DRM), Application (ARM), Infrastructure (IRM), Security (SecRM) and Performance (PRM). It is implemented through an NGEA Governing Committee, an EA Unit and an EA Team. | [confirmed] | S2-2 |
| The Clearance Guidelines 2026 (s.11.1) and the CAF guideline (s.18) list both Ne-GIF and NGEA. The NCCP 2019 (s.11) requires cloud interoperability per Ne-GIF and ISO/IEC 17203:2011. | [confirmed] | S1-1, S1-2, S4-2 |

**Sources §2.**
- S2-1: https://nitda.gov.ng/wp-content/uploads/2020/11/Ne-GIFFinal1.pdf
- S2-2: https://nitda.gov.ng/wp-content/uploads/2021/04/Nigerian-Government-Enterprise-Architecture.pdf
- Related, listed on the regulations page but not read: Standards for Data Interoperability (https://nitda.gov.ng/wp-content/uploads/2020/11/DATA-INTEROPERABILITY-STANDARDS11.pdf) and Standards & Guidelines for Government Websites V3 (https://nitda.gov.ng/wp-content/uploads/2021/06/StandardsGuidelinesforGovtWebsitesV321.pdf).

---

## 3. NDPA 2023 and the NDPC General Application and Implementation Directive (GAID) 2025

**Status.** The NDPA was signed in June 2023 (12 June per most sources) as Act No. 37, Official Gazette No. 119, Vol. 110 (1 July 2023) [secondary, S3-3]. The GAID, reference NDPC/NDP ACT-GAID/01/2025, was signed by the National Commissioner on 20 March 2025 [confirmed, S3-2]. It took effect on 19 September 2025 after a six-month transition, and the NDPR is "no longer in effect" [secondary, S3-4].

| Topic | Rule (NDPA section / GAID article) | Tag |
|---|---|---|
| Principles | s.24: fair, lawful and transparent processing; purpose limitation; minimisation; **storage limitation** ("retained for not longer than is necessary"); accuracy; security; and a duty of care and accountability (s.24(3)). Further processing for archiving, research or statistics is not incompatible (s.24(4)(b)). GAID Art. 15 adds "data minimisation and ethics" and "duty of care". | [confirmed] |
| Lawful bases | s.25(1): consent; contract; legal obligation; vital interest; **public interest or official authority**; legitimate interests. Legitimate interests do not apply if they override the data subject's rights, conflict with the other bases, or go beyond the data subject's reasonable expectations (s.25(2)). | [confirmed] |
| Public interest (GAID Art. 25) | May be relied on where there is (a) a public health or humanitarian emergency, (b) a "clear and present danger to public safety", or (c) dire destitution or deprivation. Processing must be necessary and proportionate, with the Art. 23 safeguards (necessity, proportionality, compliance with sections 37 and 45 of the Constitution). | [confirmed] |
| Legitimate interest (GAID Art. 26) | A Legitimate Interest Assessment (Schedule 8) is **mandatory** before processing. The controller must "identify and eliminate data processing … that may lead to behavioural monitoring or profiling". | [confirmed] |
| Notice (s.27) | The notice must give the lawful basis, purposes, recipients, rights, **retention period** and any automated decision-making. Where data is **not collected from the data subject** (s.27(2)), the controller must inform the subject unless the subject already has the information or informing them is "impossible or would involve a disproportionate effort or expense". The available text of s.27(2) is an OCR copy that is partly garbled. | [confirmed] |
| DPIA | **s.28**: a DPIA is required before processing likely to cause high risk. The controller must consult the NDPC if high risk remains. Required content (s.28(4)): a systematic description of the processing; necessity and proportionality; the risks to data subjects; and the measures to address them. **GAID Art. 28(3)** makes a DPIA mandatory and **filed with the NDPC** for: (a) evaluation or scoring (profiling); (b) automated decisions with legal or similar effects; (c) **systematic monitoring**; (d) sensitive or highly personal data; (e) vulnerable data subjects; (f) innovative processes or new technology; (g) software for communicating with data subjects; (h)–(k), (m), (n) sector cases (finance, health, e-commerce, CCTV, education, hospitality); (l) a legal instrument or policy that processes data about the general public; (o) **cross-border transfer**. A DPIA accredited by the NDPC must vet and sign the DPIA (Art. 28(4), (12)). It is submitted **before processing starts** (Art. 28(9)) and forms part of the CAR (Art. 28(5)). It must show privacy by design (Art. 28(11)) and follow the Schedule 4 template (Art. 28(13)). Failure can lead to restriction across all platforms (Art. 28(6)). | [confirmed] |
| DPIA template (Schedule 4) | Sections: general background; nature of the processing; lawful basis and context; necessity and proportionality; stakeholder consultation; identified or potential vulnerabilities; cross-border transfer; general evaluation; mitigation recommendations (with an optional sandbox); a final verdict of **GO AHEAD, MODIFY or STOP**; and a review frequency. Each section is scored 1–10. The "REMOTE" risk tier applies where the PII is "lawfully in the public domain", limited to nominal contact details, or not sensitive. | [confirmed] |
| Data processing software (GAID Art. 31) | Anyone deploying software that tracks a data subject or sets up a communication link with them must do a DPIA before deployment, design for privacy by design and default, include a privacy policy in the software, and give a privacy statement before installation. | [confirmed] |
| Sensitive data | s.65 defines it as genetic or biometric data, race or ethnic origin, religious or similar beliefs, health, sex life, **political opinions or affiliations**, and trade union membership. s.30 lists the conditions for processing it, including consent, substantial public interest **on the basis of a law**, and archiving or research on the basis of a law. | [confirmed] |
| DPO | s.32: a data controller of major importance (DCPMI) must designate a DPO with expert knowledge, either an employee or on a service contract, to advise, monitor compliance and act as the NDPC contact point. GAID Arts. 11–14: publish the DPO's contact details and notify the NDPC; the DPO reports to management and produces a **semi-annual data protection report**; the NDPC keeps a database of certified DPOs and assesses their credentials annually. | [confirmed] |
| DCPMI registration | s.44: register within 6 months of commencement or of becoming a DCPMI. The filing gives the DPO, data categories and subject counts, purposes, recipients, processors, **countries of transfer**, risks and safeguards. Changes must be notified within 60 days. **GAID Schedule 7** (Guidance Notice NDPC/HQ/GN/VOL.03/B/24, 19 December 2024): an organisation is a DCPMI if it keeps a filing system and processes more than 200 data subjects in 6 months, or works in a listed sector (including "Public Service" and "Communication"). Fees: **UHL ₦250,000** (the list includes "Public social media App developers and proprietors", or more than 5,000 data subjects in 6 months); **EHL ₦100,000** (the list includes "Ministries, Departments and Agencies (MDAs) of government", or 1,000–5,000 data subjects); **OHL ₦10,000** (200–1,000 data subjects). UHL and EHL register once and file a CAR annually; OHL renews annually. | [confirmed] |
| Audits and CAR | GAID Arts. 7 and 10: a compliance audit within 15 months of commencement, then annually. UHL and EHL file the **CAR by 31 March** each year through a licensed Data Protection Compliance Organisation (DPCO). Late filing adds 50% of the fee. CAR fees (Schedule 10): UHL ₦500k–₦1m and EHL ₦100k–₦250k, depending on the number of data subjects. The fees start with the 2026 audit cycle [secondary, S3-4]. | [confirmed] |
| Data subject rights | s.34: access (including the **source** where the data was not collected from the subject, and any automated decision-making), copy, rectification, erasure and restriction. s.34(2): erase data once it is no longer necessary or has no lawful basis. s.35: withdraw consent. s.36: object; the controller must stop unless public-interest or legitimate grounds override. **s.37**: not to be subject to decisions based solely on automated processing with legal or similar effects, with the right to human intervention, to give one's view and to contest. s.38: portability. GAID Art. 37(3): portability may not apply where the processing performs public duties. GAID Art. 38(2): erasure can be refused for freedom of expression, a public-interest task, research or statistics, or legal claims. | [confirmed] |
| Security | s.39: appropriate technical and organisational measures, such as pseudonymisation, encryption, resilience, timely restoration, periodic risk assessment and regular testing. | [confirmed] |
| Breach notification | s.40: a processor notifies its controller (no deadline is set). The **controller notifies the NDPC within 72 hours** of becoming aware of a breach likely to risk individuals' rights. It informs data subjects "**immediately**" if the risk is high, or makes a public communication if direct notice would be disproportionate. All breaches must be recorded (s.40(8)), and information may be given in phases. GAID Art. 33(5) lists the content of the notification. | [confirmed] |
| Processors | s.29: the controller makes sure the processor complies, under a **written agreement** (s.29(2)). GAID Art. 34 sets the agreement's contents. | [confirmed] |
| Cross-border transfer | s.41: personal data may be transferred only where the recipient is bound by a law, binding corporate rules, contractual clauses, a code or a certification giving adequate protection, or where a s.43 condition applies. The basis and the adequacy assessment must be **recorded** (s.41(2)). s.42 sets the adequacy factors. s.43 conditions: informed consent to the risks; contract; sole benefit of the subject; important public interest; legal claims; vital interests. s.43(2): no international transfer code may be adopted as a national standard without National Assembly approval. **GAID Art. 45 and Schedule 5**: an NDPC adequacy decision, an NDPC-approved Cross-Border Data Transfer Instrument (CBDTI: codes, certifications, BCRs, SCCs) or another lawful basis. Schedule 5: "Profit and personal business/organisational development considerations do not fall within" a compelling legal right. | [confirmed] |
| NDPC adequacy list | No published list of adequate countries was found. | [not found] |
| Exemptions | s.3(2): Part V obligations, other than ss.24, 25, 32 and 40, do not apply to crime prevention, a public health emergency or national security by a competent authority; to publication in the public interest for journalism, education, art or literature; or to legal claims. | [confirmed] |
| Penalties | s.48(4)–(5): for a DCPMI, up to the greater of ₦10,000,000 or 2% of annual gross revenue; for others, the greater of ₦2,000,000 or 2%. | [confirmed] |
| Publicly available or social media data | The NDPA text has **no exemption for publicly available personal data**, and no NDPC guidance on scraping or social listening was found. | [not found] |
| Related provisions | NDPA s.27(2) (indirect collection); GAID Art. 26(2)(d) (behavioural monitoring and profiling); Art. 28(3)(a) and (c); Schedule 4 ("lawfully in the public domain" as a risk factor). Schedule 1: processing that lets a platform "monitor a data subject's behaviour for the purpose of systematic matching … with advertisements or contents without the explicit and voluntary consent" does not meet the purpose principle. Schedule 7 para 4(c): "A Community of Friends, Professionals or People of Common Interest who interact on Social Media Platforms" are not DCPMIs. | [confirmed] |
| NITDA social media framework | NITDA's Framework and Guidelines for the Use of Social Media Platforms in Public Institutions (2019), s.2.11: "PIs are to monitor and analyse all information available, created, processed, and/or stored on the Social Media for planning and decision making." | [confirmed] |

**Sources §3.**
- S3-1: The NDPA 2023 text, read from a third-party copy of the gazetted Act (OCR, partly garbled): https://www.dataguidance.com/sites/default/files/data_protection_act_2023.pdf
- S3-2: GAID 2025 (official): https://ndpc.gov.ng/wp-content/uploads/2025/07/NDP-ACT-GAID-2025-MARCH-20TH.pdf
- S3-3: Gazette details from a search snippet of https://ncc.gov.ng/media/801/view and https://kpmg.com/ng/en/insights/2023/06/president-signs-the-nigerian-data-protection-bill--2023-into-law.html
- S3-4: DLA Piper: https://privacymatters.dlapiper.com/2025/06/nigeria-ndpc-issues-gaid-key-compliance-insights/
- S3-5: https://nitda.gov.ng/wp-content/uploads/2020/11/FrameworkAndGuidelinesForTheUseOfSocialMediaPlatformsInPublicInstitutions1.pdf

---

## 4. Data classification and residency

| Instrument | Classification levels | Residency rule | Tag | Src |
|---|---|---|---|---|
| **Guidelines for Nigerian Content Development in ICT** (2013, amended August 2019; in force 2 August 2019) | — | Requires ICT companies to host sovereign or government data in Nigeria; such data may not go offshore without the express approval of NITDA and the SGF. NCP 2025 s.4.3 cites "Section 13.1 of the Guidelines for Nigerian Content Development in ICT (2019), which mandates local hosting of sovereign data". The full text could not be opened (policyvault.africa refused the connection). | [secondary]; NCP citation [confirmed]; clause text [not found] | S4-1, S4-3 |
| **Nigeria Cloud Computing Policy (NCCP)**, Release V1.2, August 2019 | (i) Official, public or non-confidential; (ii) Confidential, routine government business (may include health or financial data about individuals); (iii) Secret, sensitive government and citizen data; (iv) Classified or national security. A separate scheme has 3 security levels. | (i) may move to the cloud immediately. (ii) and (iii) "must reside primarily in a cloud framework within the Nigerian territorial boundary" but may be accessed and processed on international platforms; (iii) also needs encryption at rest and in motion and strong authentication. (iv) "must reside only on-premise … or collocated or in a cloud within the Nigerian territorial boundary". | [confirmed] | S4-2 |
| **National Cloud Policy 2025** (NCP2025), V1.0, October 2025 | Schedule A: Level 1 Open; Level 2 Sensitive; Level 3 Highly Sensitive; Level 4 Classified | s.4.3: Levels 3 and 4 are "hosted exclusively within Nigeria" (temporary waivers only for CSP strategic investment). Level 2 may be hosted abroad "where legally permissible" on an NDPA basis. Transfers of metadata and operational data are not restricted. | [confirmed] | S4-3 |
| **National Guideline for Cloud Computing in Nigeria 2026** (NCG2026): v1.0, approved 4 August 2026, **effective 1 January 2027**, "**Mandatory**" | Level 4 Classified (military intelligence, CNII, strategic secrets); Level 3 Highly Sensitive (regulated-sector data, sensitive personal data affecting the national interest, PPP and CNII data, "Inter-governmental communications, internal memos"); Level 2 Sensitive ("Personal health and social information"); Level 1 Open (open government data, public reports, "personally shared information") | s.9.3: "All sovereign data classified as Level 2 and above … shall be hosted within Nigeria by default". From the table: **Level 4** only on-premises, collocated, or in a government-certified private cloud in Nigeria ("Stringent/Mandatory"). **Level 3** primarily in a private or secure hybrid cloud in Nigeria, with cross-border transfer only through NDPA mechanisms ("Mandatory"). **Level 2** in Nigeria by default; cross-border hosting "only … with prior authorisation from NITDA", an NDPA mechanism and an adequate jurisdiction ("Highly Recommended"). **Level 1** may use a public cloud ("Flexible"). The detailed Level 2 text (s.15.3) allows hosting abroad subject to the NDPA, which is **inconsistent with the table**. Level 3 retention must be "strictly necessary", documented and auditable. Sector regulators may set a higher class but not a lower one. | [confirmed] | S4-4 |
| **National Cloud Technical Guideline 2026**: approved 4 August 2026, effective 1 January 2027, mandatory | Same levels as NCG2026 | For Level 2 and above, the primary and secondary DR sites must both be in Nigeria, in different geopolitical zones. Level 4 data may "under no circumstances" be stored or transferred outside Nigeria. Level 3 and 4 backups stay in Nigeria. An offshore tertiary backup is allowed only for Levels 1 and 2, with a NITDA justification and NDPA compliance. Providers need Zero Trust Architecture, an ISMS aligned to ISO/IEC 27001, **AES-256 at rest and in transit**, an **annual independent penetration test**, continuous vulnerability scanning, and a **WAF** for public-facing government applications and APIs. | [confirmed] | S4-5 |

| Fact | Tag | Src |
|---|---|---|
| None of the NCCP 2019, NCP 2025 or NCG 2026 uses the label "Restricted". The checklist's "Restricted data in Nigeria" has to be mapped to a level, most likely Level 2 or 3, by the authors. | [not found] (as a NITDA term) | S4-2–S4-4 |
| NCG 2026 cites a "National Data Classification & Localisation Framework" and a "National Sovereign Cloud Policy" as related documents. Neither is published separately on the regulations page. | [not found] | S1-0, S4-4 |
| A change of data classification or hosting environment counts as a significant change and triggers software recertification. | [confirmed] | S1-5 |

**Sources §4.**
- S4-1: https://digitalpolicyalert.org/change/13259-data-localisation-requirement-in-national-information-technology-development-agencys-guidelines-for-nigerian-content-development-in-information-and-communication-technology. The PDF was not reachable: https://policyvault.africa/wp-content/uploads/policy/NGA295.pdf
- S4-2: https://nitda.gov.ng/wp-content/uploads/2020/11/NCCPolicy_New1.pdf
- S4-3: https://nitda.gov.ng/wp-content/uploads/2025/10/National-Cloud-Policy-2025-Oct2-2025.pdf
- S4-4: https://nitda.gov.ng/wp-content/uploads/2026/08/NATIONAL-GUIDELINE-FOR-CLOUD-COMPUTING-IN-NIGERIA-2026_Final.pdf
- S4-5: https://nitda.gov.ng/wp-content/uploads/2026/08/NATIONAL-CLOUD-TECHNICAL-GUIDELINE-2026_-Final.pdf

---

## 5. NDEPS and SRAP pillars (for KPI mapping)

| Framework | Pillars (official wording) | Tag | Src |
|---|---|---|---|
| **NDEPS 2020–2030** | 1 Developmental Regulation; 2 Digital Literacy and Skills; 3 Solid Infrastructure; 4 Service Infrastructure; 5 Digital Services Development and Promotion; 6 Soft Infrastructure; 7 Digital Society and Emerging Technologies; 8 Indigenous Content Development and Adoption | [confirmed] | S5-1 |
| **NITDA SRAP 2.0 (2024–2027)** | 1 Foster Digital Literacy and Cultivate Talent; 2 Building a Robust Technology Ecosystem; 3 Strengthening Policy Implementation and Legal Framework; 4 Promoting Inclusive Access to Digital Infrastructure and Services; 5 Strengthening Cybersecurity and Enhance Digital Trust; 6 Nurturing an Innovative and Entrepreneurial Ecosystem; 7 Forging Strategic Partnerships and Collaborations; 8 Cultivating a Vibrant Organisational Structure and an Agile Workforce in NITDA (NITDA page, 5 July 2024) | [confirmed] | S5-2 |
| SRAP 2.0 variants and targets | Press reports give pillar 2 as "build a robust technology **research** system". The pillar 1 target is **70% digital literacy by 2027**. | [secondary] | S5-3 |
| SRAP 2021–2024 (previous plan) | Anchored on 7 pillars | [secondary] | S5-4 |
| National AI Strategy 2025 | 5 pillars, listed in §1.5 | [confirmed] | S1-8 |

**Sources §5.**
- S5-1: https://nitda.gov.ng/wp-content/uploads/2020/11/National-Digital-Economy-Policy-and-Strategy2.pdf
- S5-2: https://nitda.gov.ng/?p=8257
- S5-3: https://nairametrics.com/2024/03/04/nitda-unveils-srap-to-push-nigerias-digital-literacy-to-70-by-2027/
- S5-4: https://www.nesgroup.org/download_policy_drafts/NITDA-%20Strategic%20Roadmap%20&%20Action%20Plan_2021-2024_1661854785.pdf (search snippet only)

---

## 6. Standards (short)

| Standard | Fact | Tag | Src |
|---|---|---|---|
| **OWASP ASVS** | The current stable release is **5.0.0**, published 30 May 2025. It has 17 chapters: V1 Encoding and Sanitization; V2 Validation and Business Logic; V3 Web Frontend Security; V4 API and Web Service; V5 File Handling; V6 Authentication; V7 Session Management; V8 Authorization; V9 Self-contained Tokens; V10 OAuth and OIDC; V11 Cryptography; V12 Secure Communication; V13 Configuration; V14 Data Protection; V15 Secure Coding and Architecture; V16 Security Logging and Error Handling; V17 WebRTC. NITDA maps the levels as L1 = Class C, L2 = Class B, L3 = Class A (§1.4). | [confirmed] | S6-1 |
| **NIST SP 800-218 (SSDF)** | Version 1.1 has been final since 3 February 2022. **SP 800-218 Rev. 1 (SSDF v1.2)** has been a **draft** since 17 December 2025; comments closed 30 January 2026, and it was still listed as a draft on 2026-11-22. SP 800-218A (an SSDF profile for generative AI) has been final since 26 July 2024. | [confirmed] | S6-2 |
| SSDF v1.1 practices | **PO** (Prepare the Organization): PO.1 Define Security Requirements for Software Development; PO.2 Implement Roles and Responsibilities; PO.3 Implement Supporting Toolchains; PO.4 Define and Use Criteria for Software Security Checks; PO.5 Implement and Maintain Secure Environments for Software Development. **PS** (Protect the Software): PS.1 Protect All Forms of Code from Unauthorized Access and Tampering; PS.2 Provide a Mechanism for Verifying Software Release Integrity; PS.3 Archive and Protect Each Software Release. **PW** (Produce Well-Secured Software): PW.1 Design Software to Meet Security Requirements and Mitigate Security Risks; PW.2 Review the Software Design…; *PW.3 moved to PW.4*; PW.4 Reuse Existing, Well-Secured Software…; PW.5 Create Source Code by Adhering to Secure Coding Practices; PW.6 Configure the Compilation, Interpreter, and Build Processes…; PW.7 Review and/or Analyze Human-Readable Code…; PW.8 Test Executable Code…; PW.9 Configure Software to Have Secure Settings by Default. **RV** (Respond to Vulnerabilities): RV.1 Identify and Confirm Vulnerabilities on an Ongoing Basis; RV.2 Assess, Prioritize, and Remediate Vulnerabilities; RV.3 Analyze Vulnerabilities to Identify Their Root Causes. | [confirmed] | S6-3 |
| **ISO/IEC 27001:2022** | Annex A has **93 controls in 4 themes**: Organizational 37 (A.5), People 8 (A.6), Physical 14 (A.7), Technological 34 (A.8). There are 11 new controls compared with the 2013 edition. Amd 1:2024 (February 2024) adds "Climate action changes" to clauses 4.1 and 4.2. iso.org returned 403, so this could not be read at the source. | [secondary] | S6-4 |
| **CycloneDX** | The current specification is **1.7**, released 21 October 2025. It is standardised as **ECMA-424**, which the page lists as published 10 December 2025. | [confirmed] | S6-5 |
| **SPDX** | spdx.dev lists SPDX **3.0** as current. ISO/IEC 5962:2021 is the ISO-published SPDX; the page does not say which SPDX version it corresponds to. | [confirmed] | S6-6 |
| SBOM and VAPT in NITDA texts | No NITDA instrument names an SBOM, SPDX or CycloneDX. The NITDA texts do require "Third-Party Licenses", "Dependency Management" and SCA (Development Guideline s.13; Testing Guideline s.16). VAPT appears as "Penetration Testing Reports" (Development Guideline s.13), "vulnerability assessments and penetration testing" (Testing Guideline s.16) and an annual third-party penetration test for cloud providers (Cloud Technical Guideline s.10.1). | [confirmed] | S1-5, S1-7, S4-5 |

**Sources §6.**
- S6-1: https://asvs.owasp.org/ and https://github.com/OWASP/ASVS/tree/master/5.0/en
- S6-2: https://csrc.nist.gov/projects/ssdf/publications and https://csrc.nist.gov/pubs/sp/800/218/final
- S6-3: https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-218.pdf
- S6-4: https://secureframe.com/hub/iso-27001/controls.md, https://blog.ansi.org/anab/iso-iec-27001-2013-2022-comparison/ and https://www.iso.org/standard/88435.html (Amd 1, via search)
- S6-5: https://cyclonedx.org/specification/overview/
- S6-6: https://spdx.dev/use/specifications/

---

## 7. Providers currently used by the platform (prices read 2026-11-22)

**2026-12-02:** since this date (C-02 CL-42) the platform's code reaches the providers in 7.1 to 7.4 only through the BeeSoft Social API, which calls them on BeeSoft's accounts as BeeSoft's sub-processors (Apify, 7.4, not at all while the service refuses scraping) (implemented and verified locally; staging runs the earlier release until it is deployed); Resend (7.5) is still called directly.

### 7.1 API Direct (apidirect.io): X and Instagram post search

| Fact | Tag | Src |
|---|---|---|
| Pay per request with no subscription. Each endpoint has **50 free requests per month**. Only "answered" requests are billed. A payment method is required beyond the free tier, and daily and monthly spending caps can be set. | [confirmed†] | S7-1, S7-2 |
| **X Search Posts** (`GET /v1/twitter/posts`) costs **$0.006 per page**, with 1–20 pages per call. It supports X advanced search operators, queries of up to 500 characters, sorting by most_recent or relevance, and filtering by posted_ago or by start and end date. Optional Plutchik emotion analysis costs **+$0.001 per page**. Fields: author, author_followers, author_verified, snippet, lang, hashtags, user_mentions, date, url, likes, retweets, replies, quotes, bookmarks, views. The number of results per page is not stated. | [confirmed] | S7-3 |
| **Instagram Search Posts** (`GET /v1/instagram/posts`) costs **$0.006 per page**, with 1–20 pages. It searches by keyword only, without `#` or `@`; Hashtag Posts is a separate endpoint at $0.006 per page. Fields include username, display name, caption, hashtags, mentions, engagement, media URLs (which expire after about 6–24 hours) and **geotag location**. | [confirmed] | S7-2, S7-4 |
| Rate limits: the Terms (§9) set "5,000 requests per hour per IP address and a maximum of 10 concurrent requests per endpoint per user". The docs give 10 concurrent requests per endpoint, with HTTP 429 `concurrency_limit_exceeded` when exceeded. | [confirmed†] | S7-5, S7-6 |
| **Terms (last updated October 2026):** the service "provides access to **publicly available social media and forum data**"; "Data is sourced from third-party platforms"; "**You are responsible for complying with the terms of service of the underlying platforms** (LinkedIn, Twitter/X, Reddit, YouTube, Instagram, etc.)". API Direct is not affiliated with X or Meta. It is prohibited to "Harass, abuse, or harm individuals using data obtained through the Service". The service is provided as is, with liability capped at the fees paid in the prior 12 months. Governing law is England and Wales, with LCIA arbitration in London. No legal entity name or address is published. | [confirmed†] | S7-6 |
| Whether the data comes from official APIs or from scraping is **not stated**. | [not found] | S7-1, S7-6 |
| **Privacy (November 2026):** API Direct is the controller and UK-based, and follows UK GDPR. "We do not log the parameters of your API queries when a request succeeds" and "We do not log the data returned in API responses". | [confirmed] | S7-7 |
| Sub-processors (November 2026): Supabase, Vercel, Upstash, Stripe, AWS SES, Mixpanel, FirstPromoter, **OpenRouter** (optional sentiment analysis; it receives the text of the public content), Google and jsDelivr. No locations are given beyond "Some … outside the United Kingdom", covered by the UK IDTA or Addendum. | [confirmed] | S7-8 |
| Where data is stored, and any statement on model training, are not given. | [not found] | — |

### 7.2 NewsData.io

| Fact | Tag | Src |
|---|---|---|
| **Free** costs $0, with 200 API credits per day. It covers only the past 48 hours, with "Data delayed by 12 hours" and 1–10 articles per credit, and is labelled "**For testing & personal projects**". **Basic** costs $199.99 per month for 20,000 credits, 6 months of history and 1–50 articles per credit. **Professional** costs $349.99 per month for 50,000 credits and 2 years of history. **Corporate** costs $1,299.99 per month for 1,000,000 credits and 10 years of history. Yearly billing saves 20%. An archive request costs 5 credits and the Count API costs 50 credits. | [confirmed†] | S7-9 |
| Rate limits are 30 credits per 15 minutes on the free plan and 1,800 credits per 15 minutes on paid plans. Some docs text gives the Corporate allowance as 300,000 credits per month, which conflicts with the pricing page. | [secondary] (search snippet of the docs; the docs page is JS-rendered) | S7-10 |
| **Terms:** NewsData.io is a brand of **Bytesview Analytics Private Limited** (India), under Indian law and courts. The licence covers "personal or internal business purposes", and Data Derivatives may be used for internal and external business. **Attribution "Powered by NewsData.io API" is required.** Content "is the property of the respective content owner", and the API may not be used to "reproduce copyrighted material". No last-updated date is shown. | [confirmed] | S7-11 |
| **Privacy:** hosted on AWS, GCP and DigitalOcean. No country or log retention period is stated. | [confirmed]; location [not found] | S7-12 |

### 7.3 Google Gemini API (Developer API, `google-genai`)

| Fact | Tag | Src |
|---|---|---|
| **`gemini-2.5-flash` is deprecated.** It is "no longer available to select in Google AI Studio", was released 17 June 2025 and **shuts down 1 December 2026**: "Effective December 1, 2026, all API requests to `gemini-2.5-flash` will automatically route to Gemini 3.5 Flash-Lite (`gemini-3.5-flash-lite`) and be billed at Gemini 3.5 Flash-Lite rates." `gemini-2.5-flash-lite` has no announced shutdown date. | [confirmed†] | S7-13, S7-14 |
| **`gemini-2.5-flash`, paid tier per 1M tokens:** input **$0.30** for text, image or video and $1.00 for audio; output, including thinking tokens, **$2.50**; Batch $0.15 input and $1.25 output; context caching $0.03 plus $1.00 per 1M tokens per hour of storage; Google Search grounding 1,500 requests per day free, then $35 per 1,000. The free tier is "Free of charge". | [confirmed†] | S7-13 |
| **`gemini-3.5-flash-lite`, paid tier per 1M tokens:** input **$0.30** (text, image, video or audio); output **$2.50**; Batch $0.15 input and $1.25 output; Search grounding 5,000 requests per month free (shared across Gemini 3 and newer models), then $14 per 1,000. No price change is scheduled. | [confirmed†] | S7-13 |
| "Used to improve our products": **Free tier: Yes; Paid tier: No.** | [confirmed†] | S7-13 |
| **Terms (effective 23 March 2026).** On the Unpaid Services, Google uses content to improve products, and "human reviewers may read, annotate, and process your API input and output". Users must not "submit sensitive, confidential, or personal information to the Unpaid Services". On the Paid Services, prompts and responses are not used to improve products, and they are logged "for a limited period of time" for policy enforcement under the "**Data Processing Addendum for Products Where Google is a Data Processor**". A Cloud project with an active billing account counts as Paid. Users must be 18 or over, and only Paid Services may serve users in the EEA, Switzerland or UK. | [confirmed] | S7-15 |
| On data location, the terms say: "This data may be stored transiently or cached **in any country in which Google or its agents maintain facilities**." The Gemini Developer API makes no data residency commitment. | [confirmed] | S7-15 |
| For abuse monitoring, prompts, contextual information and outputs are retained for **55 days**, and are "not used to train or fine-tune any AI/ML models besides those used specifically for policy enforcement". | [confirmed] | S7-16 |
| Developer-visible logs are kept for a default maximum of 55 days (configurable to 7, 14, 28 or 55). Logging is on by default for projects created on or after 26 October 2026. | [secondary] (search snippet) | S7-17 |
| Nigeria is listed among the countries where the Gemini API is available. | [confirmed] | S7-18 |
| Usage tiers: Free needs an active project; Tier 1 needs a linked billing account; Tier 2 needs $100 of spend and 3 days; Tier 3 needs $1,000 of spend and 30 days. Batch enqueued-token caps at Tier 1 are 3M for 2.5 Flash and 10M for 3.5 Flash-Lite. Per-model RPM, TPM and RPD are shown only in AI Studio, behind a login. | [confirmed]; per-model RPM [not found] | S7-19 |
| The Vertex AI alternative offers in-region processing in the US, EU, Brazil, Canada, France, Germany, the Netherlands, the UK, Australia, India, Japan, Singapore and South Korea. **No African region is listed**, and the global endpoint "don't provide any data residency guarantees". | [confirmed] | S7-20 |

### 7.4 Apify (platform and actors)

| Fact | Tag | Src |
|---|---|---|
| **Plans:** **Free** $0, with $5 of prepaid usage per month, $0.20 per CU, 16 GB RAM and 5 concurrent runs. **Starter** $19 per month ($17 annual), with $19 of usage, $0.20 per CU and 32 runs. **Scale** $199 ($179), $0.16 per CU, 128 runs. **Business** $999 ($899), $0.13 per CU, 256 runs. **Enterprise** custom. Residential proxies cost $8 down to $7 per GB. Unused prepaid usage does not roll over. | [confirmed] | S7-21 |
| Some third parties list Starter at $29. | [secondary] | S7-22 |
| Actor prices come from Apify's public API (`pricingInfos` current on 2026-11-22). The tiers are named FREE, BRONZE, SILVER and GOLD, which correspond to the Free, Starter, Scale and Business plans. | prices [confirmed†]; tier-to-plan mapping [secondary] | S7-23, S7-22 |
| **`apidojo/twitter-scraper`**: "Actor with this name was not found", and the Store page returns 404. | [confirmed†] | S7-23 |
| **`apidojo/tweet-scraper`** (Tweet Scraper V2, the nearest live equivalent) costs **$0.0004 per tweet** ($0.40 per 1,000) on all tiers. Each query must return at least 50 tweets. On the Free plan it runs in demo mode only (5 runs per month, 10 items per run). The page says "Don't run the same query repeatedly in short intervals" and allows at most 1 concurrent run with up to 5 batched queries. | [confirmed†] | S7-23, S7-24 |
| **`apidojo/twitter-user-scraper`** charges per event: dataset item $0.0004 (FREE) and $0.000396 (BRONZE); profile URL query $0.004; keyword search $0.008; follower, following or retweeters query $0.016; About query $0.0002. A run needs at least 5 objects. On the Free plan: 5 runs per month, 10 items per run. | [confirmed†] | S7-23, S7-25 |
| **`apify/instagram-profile-scraper`** costs per profile $0.0026 (Free), $0.0023 (Starter), $0.0020 (Scale) and $0.0016 (Business). The "About account" add-on costs $0.007 down to $0.004. | [confirmed†] | S7-23, S7-26 |
| **`apify/instagram-post-scraper`** costs per post $0.0017 (Free), $0.0015 (Starter), $0.0013 (Scale) and $0.0010 (Business). Post details cost $0.001 down to $0.0006. The Store README still says "$2.70 per 1,000 results" on Free, which is inconsistent with the API pricing. | [confirmed†] | S7-23, S7-27 |
| Disclaimers on the Apify Instagram actor pages: the actors "do not extract any private user data, such as email addresses, gender, or location", and "You should not scrape personal data unless you have a legitimate reason to do so." The apidojo actor pages have no legal or personal-data disclaimer. | [confirmed] | S7-24–S7-27 |
| **Terms (effective 9 July 2026):** the customer is "solely responsible for the legality, accuracy, quality, appropriateness, and use of all Customer Data" (5.8). A DPA applies to personal data in Customer Data (9.1). Czech law governs (16.9). | [confirmed] | S7-28 |
| **Privacy (21 October 2026):** Apify Technologies s.r.o., Prague. Data is processed and stored "**primarily in the European Union and the United States**", with transfers under EU SCCs. Retention: unnamed storages and runs beyond the 10 most recent are deleted when the plan's retention period ends. The Free plan keeps the 10 most recent runs for four months. Retention days for paid plans are not stated. | [confirmed] | S7-29, S7-30 |

### 7.5 Resend

| Fact | Tag | Src |
|---|---|---|
| **Free** $0: 3,000 emails per month, **100 per day**, 3 domains, 30-day data retention. **Pro** $20 for 50k or $35 for 100k, with no daily limit and overage at $0.90 per 1,000. **Scale** from $90 (100k) to $1,150 (2.5M). A dedicated IP is a $30 per month add-on. **Enterprise** is custom. | [confirmed] | S7-31 |
| The API rate limit is "**10 requests per second per team**" across all API keys, with HTTP 429 when exceeded. Increases are available on request. | [confirmed†] | S7-32 |
| Sending regions are us-east-1, eu-west-1, sa-east-1 and ap-northeast-1, but "**All account data, including email metadata, logs, and API records, is stored in the United States**". | [confirmed] | S7-33 |
| The operator is **Plus Five Five, Inc.** Its privacy policy (27 August 2026) says data is transferred to and processed in the US. The privacy policy does not mention a DPA. | [confirmed] | S7-34 |

**Sources §7.**
- S7-1: https://apidirect.io/
- S7-2: https://apidirect.io/docs/pricing
- S7-3: https://apidirect.io/docs/twitter-posts
- S7-4: https://apidirect.io/docs/instagram-posts
- S7-5: https://apidirect.io/docs/rate-limits
- S7-6: https://apidirect.io/terms
- S7-7: https://apidirect.io/privacy
- S7-8: https://apidirect.io/sub-processors
- S7-9: https://newsdata.io/pricing
- S7-10: https://newsdata.io/docs (search snippet)
- S7-11: https://newsdata.io/terms
- S7-12: https://newsdata.io/privacy-policy
- S7-13: https://aistudio.google.com/docs/pricing (redirected from ai.google.dev/gemini-api/docs/pricing; raw text at https://aistudio.google.com/docs/pricing.md)
- S7-14: https://aistudio.google.com/docs/deprecations
- S7-15: https://aistudio.google.com/docs/terms
- S7-16: https://aistudio.google.com/docs/usage-policies
- S7-17: https://ai.google.dev/gemini-api/docs/logs-policy (search snippet)
- S7-18: https://aistudio.google.com/docs/available-regions
- S7-19: https://aistudio.google.com/docs/rate-limits
- S7-20: https://docs.cloud.google.com/vertex-ai/generative-ai/docs/learn/data-residency
- S7-21: https://apify.com/pricing and https://apify.com/pricing.md
- S7-22: https://docs.apify.com/actors/publishing/monetize/pricing-and-costs and https://www.capterra.com/p/150854/Apify/pricing/ (search summary)
- S7-23: https://api.apify.com/v2/acts/apidojo~twitter-scraper and the same endpoint for `apidojo~tweet-scraper`, `apidojo~twitter-user-scraper`, `apify~instagram-profile-scraper` and `apify~instagram-post-scraper`
- S7-24: https://apify.com/apidojo/tweet-scraper
- S7-25: https://apify.com/apidojo/twitter-user-scraper
- S7-26: https://apify.com/apify/instagram-profile-scraper
- S7-27: https://apify.com/apify/instagram-post-scraper
- S7-28: https://docs.apify.com/legal/general-terms-and-conditions
- S7-29: https://docs.apify.com/legal/privacy-policy
- S7-30: https://docs.apify.com/platform/storage/usage
- S7-31: https://resend.com/pricing
- S7-32: https://resend.com/docs/api-reference/introduction and https://resend.com/docs/api-reference/rate-limit.md
- S7-33: https://resend.com/docs/dashboard/domains/regions
- S7-34: https://resend.com/legal/privacy-policy

---

## 8. Official platform APIs as alternatives, and the platforms' own terms (prices read 2026-11-22)

### 8.1 X (Twitter)

| Fact | Tag | Src |
|---|---|---|
| X describes the API as "pay-per-usage pricing with no subscriptions", paid for with prepaid credits. Prices: **Posts read $0.005 per resource**; User read $0.010; Following/Followers $0.010; Counts (recent) $0.005 per request; Counts (all) $0.010; Post create $0.015. A resource requested twice within 24 hours is charged once. Pay-per-use is **capped at 3,000,000 Post reads per monthly billing cycle**; above that, an Enterprise plan is required. A new account gets $20 of credits after its first purchase. | [confirmed] | S8-1, S8-2 |
| Recent search (`/2/tweets/search/recent`) covers the **last 7 days**, returns up to 100 posts per request and accepts queries of 512 characters. Full-archive search (`/2/tweets/search/all`) goes back to 2006 and is available **only on pay-per-use and Enterprise**, with up to 500 posts per request and 1,024-character queries. Rate limits: recent search 450 requests per 15 minutes per app and 300 per user; full-archive search 300 per 15 minutes per app plus 1 request per second. | [confirmed] | S8-3, S8-4 |
| The Free tier is discontinued for new developers. **Basic ($200 per month)** and **Pro ($5,000 per month)** have been closed to new sign-ups since February 2026, with pay-per-use the default from 6 February 2026. X does not publish Enterprise prices; third parties estimate about **$42,000+ per month**. | [secondary] | S8-5, S8-6 |
| **Developer Agreement (last updated 27 April 2026):** the self-serve and pay-per-use tier is for "hobbyists, commercial prototyping, initial development" and "applications with a limited number of end-users". Uses beyond that need **Enterprise** (§III.L and §III.M). | [confirmed] | S8-7 |
| §XIV.B prohibits, without X's written approval: "conducting or providing **surveillance or gathering intelligence**"; monitoring sensitive events (protests, rallies, community organising); and profiling individuals by sensitive personal information, including health, **political affiliation or beliefs**, racial or ethnic origin and religion. | [confirmed] | S8-7 |
| §XIV.C: making X content available to a **Government End User** requires an Enterprise plan. Government users must be identified in the use-case review, and X may refuse. X content may never be served to a Government End User "whose primary function or mission includes conducting surveillance or gathering intelligence". | [confirmed] | S8-7 |
| The **Developer Policy** allows redistribution of Post and User IDs only, up to 1,500,000 Post IDs per entity per 30 days without permission. Rate limits may not be circumvented. | [confirmed] | S8-8 |
| **X Terms of Service** (effective 9 October 2026, the version for users outside the EU, EFTA and UK; contracting party X Corp.; Texas law): "**crawling or scraping the Services in any form, for any purpose without our prior written consent is expressly prohibited**". Access is permitted only through "currently available, published interfaces". **Liquidated damages:** anyone who violates the Terms, or "induce[s] or knowingly facilitate[s] others to do so", is liable for "$15,000 USD per 1,000,000 posts" for requesting, viewing or accessing more than 1,000,000 posts in any 24-hour period. | [confirmed†] | S8-9 |

### 8.2 YouTube Data API v3

| Fact | Tag | Src |
|---|---|---|
| The default quota is now "**100 search.list calls, 100 videos.insert calls, and 10,000 units per day** combined for all other endpoints". search.list has its own bucket and "The quota cost is 1 per call". List reads cost 1 unit. Quotas reset at midnight Pacific Time. More quota can be requested through the quota extension form. The pages were last updated 2026-11-12, and this replaces the older model in which a search cost 100 of the 10,000 daily units. | [confirmed†] | S8-10, S8-11 |

### 8.3 Meta (Facebook and Instagram)

| Fact | Tag | Src |
|---|---|---|
| **Meta Content Library and its API** are for researchers at **academic institutions or not-for-profit organisations that have research as a primary purpose**. Applications go through the Meta Research Tools Manager and are reviewed independently by CASD. Compute on the Meta Secure Research Environment is free. Analysis happens in secure environments (the Meta Secure Research Environment or the SOMAR Virtual Data Enclave). The library covers public content from Facebook, Instagram, Threads (web tool only) and WhatsApp Channels. Applicants in sanctioned jurisdictions are excluded. Eligibility for commercial or government users is not stated beyond the not-for-profit requirement. | [confirmed] | S8-12 |
| **Instagram Graph API hashtag search** allows **30 unique hashtags per rolling 7-day window** per Instagram Business or Creator account. It needs App Review approval for "Instagram Public Content Access" and `instagram_basic`. Story hashtags are not supported, and sensitive hashtags return a generic error. From 16 February 2027, `top_media` will return at most 200 results, include Reels and refresh hourly. | [confirmed] | S8-13 |
| **Meta Terms of Service s.3.2.3** (quoted in Meta developer docs): "You may not access or collect data from our Products using automated means (without our prior permission)". "Platform APIs are the only allowable means to access data programmatically, unless you have our prior written permission". The terms apply "even if the conduct is not intentional". | [confirmed] | S8-14 |
| **Meta Platform Terms** (last updated 3 February 2026) §3.a.iii prohibit "Processing Platform Data to perform, facilitate, or provide tools for **surveillance**", which includes law enforcement and national security purposes. | [confirmed] | S8-15 |
| The **Instagram Terms of Use** prohibit accessing or collecting information in unauthorised ways, including automated collection without express permission. help.instagram.com could not be rendered, so this comes from secondary copies. | [secondary] | S8-16 |

### 8.4 TikTok Research API

| Fact | Tag | Src |
|---|---|---|
| Eligible: academic institutions in the US, EEA, UK, Canada and Switzerland; not-for-profit research bodies in the EU (in beta in the US, UK, CH, NO, IS and LI); academic and not-for-profit organisations in Brazil studying youth safety; and other not-for-profits with limited access through a Virtual Compute Environment. **Commercial entities are not eligible.** Government entities are not mentioned, and **Nigeria is not on the eligible list**. A decision typically takes about 4 weeks. The page does not state costs or rate limits. | [confirmed] | S8-17 |

**Sources §8.**
- S8-1: https://docs.x.com/x-api/getting-started/pricing and https://docs.x.com/x-api/getting-started/pricing.md
- S8-2: https://docs.x.com/x-api/fundamentals/post-cap.md
- S8-3: https://docs.x.com/x-api/posts/search/introduction
- S8-4: https://docs.x.com/x-api/fundamentals/rate-limits
- S8-5: https://www.postproxy.dev/blog/x-api-pricing-2026/
- S8-6: https://opentermsarchive.org/en/memos/x-replaces-its-dollar200-entry-level-api-plan-with-a-pay-per-use-model/
- S8-7: https://docs.x.com/developer-terms/agreement
- S8-8: https://docs.x.com/developer-terms/policy
- S8-9: https://x.com/en/tos
- S8-10: https://developers.google.com/youtube/v3/getting-started
- S8-11: https://developers.google.com/youtube/v3/determine_quota_cost
- S8-12: https://transparency.meta.com/researchtools/meta-content-library
- S8-13: https://developers.facebook.com/docs/instagram-platform/instagram-api-with-facebook-login/hashtag-search
- S8-14: https://developers.facebook.com/documentation/development/terms-and-policies/automated-data-collection
- S8-15: https://developers.facebook.com/terms/dfc_platform_terms/
- S8-16: https://opentermsarchive.org/en/memos/instagram-blocks-data-retrieval-and-clarifies-what-information-it-retrieves/ (2021) and the Instagram Terms of Use at https://help.instagram.com/581066165581870 (not renderable)
- S8-17: https://developers.tiktok.com/products/research-api/

---

## 9. Not found or not verified (do not assert these without a new source)

1. Everything that is specific to the DSGF: its expansion, v4, phase definitions and per-stage artefacts, Annex III, the ATSC, the Central Software Registry, the DS Clearance Certificate, the Go-Live Gate, ITSA&G, the ITD's 15 and 10 working-day review SLAs, and any appeal route against ITD decisions. Request the text from NITDA ITD.
2. The text of the Guidelines for Nigerian Content Development in ICT (2019), including the exact hosting clause and its section number. The only source is a secondary summary and NCP 2025's citation of "Section 13.1".
3. A "National Data Classification & Localisation Framework" or "National Sovereign Cloud Policy" as standalone published documents. Any NITDA use of "Restricted" as a classification label.
4. Any NDPC list of adequate countries for cross-border transfers, and any NDPC guidance specific to scraping, social listening or publicly available social media data.
5. Whether the National Assembly has adopted the National AI Strategy (reports conflict).
6. ISO/IEC 27001 Annex A counts read at the source (iso.org returned 403; the counts come from consistent secondary sources).
7. The data sources behind API Direct (official APIs or scraping), and where API Direct and NewsData.io store data. Gemini per-model RPM, TPM and RPD (shown only in AI Studio, behind a login). Retention days on Apify paid plans. Results per page for API Direct's X and Instagram endpoints.
8. NewsData.io rate limits and the conflicting Corporate allowance (300k vs 1M), which are confirmed only through search snippets.
9. X's current legacy-tier status and Enterprise pricing, which come only from secondary sources. The exact live wording of the Instagram Terms of Use.
