# Industry Analysis Framework (Section 3)

Five industries chosen to span the full range of privacy sensitivity and
domain complexity: **Healthcare, Banking, Education, Customer Support, Real
Estate**. This spread deliberately covers high-privacy/high-stakes
(healthcare, banking) vs lower-privacy (education, real estate), and
high-domain-complexity (healthcare, banking) vs moderate (customer support).

*Note: this section is analytical reasoning based on domain knowledge and
public regulatory frameworks (HIPAA, GDPR, PCI-DSS, FERPA) — it is not
experimental data and doesn't require live model benchmarks. The "suitable
LLM architecture" recommendations should be cross-checked against actual
Section 7/12 benchmark results once you run them; treat these as informed
starting hypotheses, not final conclusions.*

---

## Industry 1: Healthcare

| Field | Answer |
|---|---|
| 1. Major problems | Clinical documentation burden, patient triage backlogs, medication information lookup errors, health literacy gaps for patients |
| 2. Target users | Clinicians (documentation assistance), administrative staff (scheduling/coding), patients (symptom-checking, appointment prep) |
| 3. Potential chatbot/LLM applications | Clinical note summarization, patient-facing symptom triage (non-diagnostic), medication interaction lookup via RAG over formularies, discharge instruction simplification |
| 4. Required knowledge | Medical terminology, drug interactions, clinical guidelines, ICD/CPT coding conventions |
| 5. Required datasets | De-identified clinical notes, formulary/drug interaction databases, clinical guideline documents (e.g. UpToDate-style sources) |
| 6. Data sensitivity | **High** — protected health information (PHI) is among the most regulated data categories |
| 7. Security requirements | Encryption at rest/in transit, role-based access control, audit logging of every query, no PHI in third-party API logs |
| 8. Privacy requirements | HIPAA (US) / GDPR Article 9 (EU, special category health data) — both generally require local/on-prem processing or a signed BAA with any cloud vendor |
| 9. Suitable LLM architecture | Local, small-to-mid parameter model (3-8B) deployed on-prem or in a HIPAA-compliant private cloud; cloud frontier APIs only viable with a signed BAA |
| 10. Is RAG necessary? | **Yes** — grounding responses in verified clinical sources is essential to reduce hallucination risk in a domain where errors have safety consequences |
| 11. Is fine-tuning useful? | Moderate value — light domain adaptation (medical terminology, note format) helps, but RAG matters more than fine-tuning for factual grounding |
| 12. Deployment requirements | On-prem or private cloud with BAA; strict access logging; human-in-the-loop review before any clinical decision is acted on |
| 13. Benefits | Reduces documentation time, improves consistency, gives patients faster access to general health information |
| 14. Limitations | Hallucination risk is unacceptable for direct diagnosis; regulatory approval burden is high; small local models may underperform on nuanced clinical reasoning |
| 15. Recommended model characteristics | Strong grounding/RAG compatibility, local deployability, conservative "I don't know" behavior over confident guessing |

---

## Industry 2: Banking

| Field | Answer |
|---|---|
| 1. Major problems | Fraud detection false positives, customer service wait times, complex product explanation (loans, investments), regulatory compliance overhead |
| 2. Target users | Retail customers (account questions, product explanations), compliance officers (document review), call center agents (co-pilot) |
| 3. Potential chatbot/LLM applications | Customer-facing FAQ/account assistant, internal compliance-document Q&A via RAG, agent-assist summarization during calls |
| 4. Required knowledge | Financial product terminology, regulatory frameworks (KYC/AML), interest calculation methods |
| 5. Required datasets | Product documentation, regulatory filings, anonymized transaction-pattern data for fraud-related use cases |
| 6. Data sensitivity | **High** — account numbers, balances, transaction history, PII |
| 7. Security requirements | Strong authentication before any account-specific response, encryption, no retention of full account numbers in logs |
| 8. Privacy requirements | PCI-DSS (payment card data), GDPR/CCPA (PII), regional banking-secrecy regulations |
| 9. Suitable LLM architecture | Local/private deployment for any account-specific interaction; cloud API acceptable only for generic product-education content with no PII in the prompt |
| 10. Is RAG necessary? | **Yes** — for product/policy Q&A, grounding answers in current rate sheets and terms prevents the model from inventing figures |
| 11. Is fine-tuning useful? | Yes, for tone/compliance-language consistency (e.g. required disclaimers), but factual figures should always come from RAG, not model memory |
| 12. Deployment requirements | On-prem or private VPC; audit trail of every response for regulatory review; strict separation between "account-specific" (authenticated) and "general education" (unauthenticated) flows |
| 13. Benefits | 24/7 basic support, reduced call center load, consistent disclaimer/compliance language |
| 14. Limitations | Any numeric hallucination (wrong rate, wrong balance) is a serious trust and possibly legal issue; requires very conservative deployment |
| 15. Recommended model characteristics | High instruction-following fidelity, strong RAG citation ability, deployable behind strict authentication |

---

## Industry 3: Education

| Field | Answer |
|---|---|
| 1. Major problems | Uneven access to tutoring, teacher grading workload, students needing 24/7 concept explanations at varying levels |
| 2. Target users | Students (K-12 to university), teachers/instructors (grading assistance, lesson planning) |
| 3. Potential chatbot/LLM applications | Socratic-style tutoring, personalized practice problem generation, teacher-facing lesson plan drafting, RAG-grounded Q&A over course materials |
| 4. Required knowledge | Subject-matter content across the curriculum; pedagogical framing (explaining without simply giving answers) |
| 5. Required datasets | Course syllabi, textbooks (licensing must be verified), past practice problems |
| 6. Data sensitivity | **Low-to-medium** — mostly non-PII content, but student performance data (if used) triggers FERPA (US) |
| 7. Security requirements | Standard access control; stronger protection specifically around any student performance/grade data |
| 8. Privacy requirements | FERPA (US, student education records), COPPA (US, under-13 users) if targeting younger students |
| 9. Suitable LLM architecture | Cloud or local both viable — lower sensitivity than healthcare/banking makes cloud APIs practical for cost/quality reasons, unless grade data is involved |
| 10. Is RAG necessary? | Yes, when grounding answers in a specific course's syllabus/textbook rather than general knowledge |
| 11. Is fine-tuning useful? | Yes — tuning for a Socratic/scaffolded teaching style (rather than just giving direct answers) is a genuine behavioral change fine-tuning is well suited for |
| 12. Deployment requirements | Cloud-friendly; consider cost per student at scale as the main constraint rather than privacy infrastructure |
| 13. Benefits | Scalable personalized support, reduces grading burden, available outside class hours |
| 14. Limitations | Risk of students using it to bypass learning rather than support it; requires pedagogical design, not just model quality |
| 15. Recommended model characteristics | Good instruction-following for "don't just give the answer" behavior; cost-effective at scale; doesn't need frontier-level reasoning for most K-12 use cases |

---

## Industry 4: Customer Support (general/e-commerce)

| Field | Answer |
|---|---|
| 1. Major problems | High ticket volume, repetitive FAQ questions consuming agent time, inconsistent answer quality across agents |
| 2. Target users | End customers (self-service), support agents (co-pilot/summarization) |
| 3. Potential chatbot/LLM applications | Tier-1 FAQ deflection, order-status lookup (via tool-calling to backend systems), agent-assist ticket summarization |
| 4. Required knowledge | Company-specific policies (returns, shipping), product catalog |
| 5. Required datasets | Historical support tickets (for tone/pattern), product/policy documentation for RAG |
| 6. Data sensitivity | **Low-to-medium** — order details and contact info are PII but not typically regulated as strictly as health/financial data |
| 7. Security requirements | Standard authentication for account-specific lookups; general policy Q&A can be unauthenticated |
| 8. Privacy requirements | GDPR/CCPA for customer PII; no sector-specific regulation beyond general consumer-privacy law |
| 9. Suitable LLM architecture | Cloud API is often the practical choice here — lower sensitivity, and speed/cost at high ticket volume typically matters more than local deployment |
| 10. Is RAG necessary? | **Yes** — grounding in current policy docs (return windows, shipping rules) avoids the model inventing outdated or wrong policies |
| 11. Is fine-tuning useful? | Useful for brand voice/tone consistency; less critical for factual accuracy (RAG handles that) |
| 12. Deployment requirements | Cloud-friendly; needs low latency at scale; integration with ticketing/CRM systems via tool-calling |
| 13. Benefits | Large reduction in Tier-1 ticket volume, consistent policy application, faster response times |
| 14. Limitations | Escalation paths to humans must be reliable; brand-voice fine-tuning can drift if not periodically re-evaluated |
| 15. Recommended model characteristics | Low latency, strong tool-calling ability for order lookups, cost-effective at high query volume |

---

## Industry 5: Real Estate

| Field | Answer |
|---|---|
| 1. Major problems | Buyers/renters overwhelmed by listing volume, agents spending time on repetitive property-detail questions, inconsistent lead qualification |
| 2. Target users | Home buyers/renters, real estate agents, property managers |
| 3. Potential chatbot/LLM applications | Listing Q&A (RAG over property database), lead qualification chatbot, neighborhood/market-info assistant |
| 4. Required knowledge | Local market data, property/zoning terminology, mortgage basics |
| 5. Required datasets | Property listing databases (MLS-style), neighborhood/market statistics |
| 6. Data sensitivity | **Low** — mostly public listing data; some PII in lead-capture flows (contact info, budget) |
| 7. Security requirements | Standard PII protection for lead data; no special regulatory category |
| 8. Privacy requirements | General consumer privacy law (GDPR/CCPA) for lead contact info; Fair Housing Act (US) compliance for any generated content about buyers/tenants (must avoid discriminatory language/steering) |
| 9. Suitable LLM architecture | Cloud API is generally practical — low sensitivity data, and quality/cost trade-offs favor larger cloud-hosted models for natural conversation |
| 10. Is RAG necessary? | **Yes** — listing details (price, square footage, availability) must come from the live database, never from model memory |
| 11. Is fine-tuning useful? | Lower priority than RAG; some value in tuning for consistent, compliant (Fair Housing-safe) language |
| 12. Deployment requirements | Cloud-friendly; needs real-time integration with listing database (RAG index must refresh frequently as listings change) |
| 13. Benefits | 24/7 lead capture, instant answers to common listing questions, agent time freed for high-value interactions |
| 14. Limitations | Stale RAG index is a real failure mode if listings update faster than the index refreshes; Fair Housing compliance requires careful prompt/output constraints |
| 15. Recommended model characteristics | Strong RAG grounding, good instruction-following for compliance constraints, doesn't require frontier-level reasoning |

---

## Cross-Industry Comparison Summary

| Industry | Data Sensitivity | RAG Needed | Fine-Tuning Useful | Recommended Deployment |
|---|---|---|---|---|
| Healthcare | High | Yes (critical) | Moderate | Local / private cloud with BAA |
| Banking | High | Yes (critical) | Yes (tone/compliance) | Local / private cloud, strict auth |
| Education | Low-Medium | Yes (course-specific) | Yes (pedagogical style) | Cloud-friendly |
| Customer Support | Low-Medium | Yes (policy grounding) | Moderate (brand voice) | Cloud-friendly, low-latency priority |
| Real Estate | Low | Yes (critical, live data) | Low priority | Cloud-friendly |

**Pattern worth highlighting in Discussion (Section 25):** RAG is rated
necessary across all five industries — the differentiator between them is
less "does this industry need RAG" and more "does this industry's privacy
requirement force local/private deployment regardless of RAG or fine-tuning
choices." Healthcare and banking are privacy-constrained; education, customer
support, and real estate are primarily cost/latency-constrained.
