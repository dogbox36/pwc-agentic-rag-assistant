# AI Vendor Risk Assessment Guideline

## 1. Purpose
This guideline provides a structured process for evaluating the risks associated with procuring and deploying AI systems from third-party vendors. It ensures vendor AI solutions meet organizational standards for safety, fairness, transparency, and compliance.

## 2. Applicability
This guideline applies whenever:
- A new AI vendor product is being evaluated for procurement
- An existing vendor AI product undergoes a major version update
- A vendor AI service is integrated into internal business processes

## 3. Pre-Assessment Questionnaire
Before engaging with a vendor, the procuring team must gather:
- Description of the AI system and its intended use
- Training data sources and data handling practices
- Model architecture summary (not proprietary details, but class of model)
- Deployment model (cloud, on-premises, hybrid)
- Certifications held (ISO 27001, SOC 2, ISO 42001)
- Compliance with relevant regulations (EU AI Act, GDPR)

## 4. Risk Evaluation Criteria

### 4.1 Data Governance
- Does the vendor document training data provenance?
- Is personal data processed in compliance with privacy laws?
- Are data retention and deletion policies in place?
- Is data processed in approved jurisdictions?

### 4.2 Model Transparency
- Can the vendor explain how the model produces outputs?
- Is model documentation (model card or equivalent) available?
- Are known limitations and failure modes documented?

### 4.3 Bias and Fairness
- Has the vendor conducted bias testing across relevant demographic groups?
- Are fairness metrics reported?
- Is there a process for remediating discovered biases?

### 4.4 Security and Resilience
- Does the vendor have a vulnerability management program?
- Are adversarial robustness tests performed?
- Is there a disaster recovery plan for the AI service?
- Are encryption standards applied for data at rest and in transit?

### 4.5 Ongoing Monitoring
- Does the vendor provide performance monitoring dashboards?
- Is there a process for detecting and responding to model drift?
- How are model updates tested and deployed?

### 4.6 Contractual Protections
- Does the contract include a right to audit?
- Are liability clauses clear regarding AI failures?
- Is there a service-level agreement for model accuracy and uptime?
- Are provisions for data portability and exit included?

## 5. Risk Scoring
Each criterion is rated on a 1–5 scale:
- 1: Not addressed
- 2: Partially addressed with significant gaps
- 3: Addressed with minor gaps
- 4: Well addressed
- 5: Fully addressed with evidence

An overall vendor risk score is computed as the average across all criteria. Scores below 3.0 require escalation to the AI Ethics Board.

## 6. Approval Workflow
- Scores 4.0+: Approved by AI Program Office
- Scores 3.0–3.9: Approved with conditions and a remediation plan
- Scores below 3.0: Requires AI Ethics Board review

## 7. Ongoing Vendor Monitoring
- Annual reassessment of vendor risk profile
- Incident notification requirements from vendor within 48 hours
- Periodic review of vendor compliance reports
