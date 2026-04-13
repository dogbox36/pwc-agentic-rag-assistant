# AI Model Governance Checklist

## Pre-Development Phase
- [ ] Use case registered in AI Use Case Inventory
- [ ] Business justification documented
- [ ] Stakeholders and affected groups identified
- [ ] Initial risk classification completed (Tier 1/2/3)
- [ ] Data sources identified and documented
- [ ] Data privacy impact assessment completed (if personal data involved)
- [ ] Regulatory requirements mapped (EU AI Act, GDPR, sector-specific rules)

## Development Phase
- [ ] Training data provenance documented
- [ ] Data quality assessment performed
- [ ] Bias assessment on training data completed
- [ ] Model architecture and methodology documented
- [ ] Performance metrics defined and baselined
- [ ] Explainability approach determined
- [ ] Security threat modeling completed
- [ ] Version control in place for code and model artifacts

## Pre-Deployment Review
- [ ] Model validation on held-out test sets completed
- [ ] Fairness and bias testing across relevant groups completed
- [ ] Robustness testing (edge cases, adversarial inputs) completed
- [ ] Explainability documentation finalized
- [ ] Human oversight mechanism defined (for Tier 2 and Tier 3)
- [ ] AI Ethics Board approval obtained (for Tier 3)
- [ ] Incident response plan documented
- [ ] Rollback procedure documented
- [ ] User notification mechanism in place (transparency)
- [ ] Conformity assessment completed (if required under EU AI Act)

## Deployment Phase
- [ ] Production monitoring dashboards configured
- [ ] Performance thresholds and alerts defined
- [ ] Logging and audit trail enabled
- [ ] User-facing disclosures published
- [ ] Feedback mechanism for end users available

## Post-Deployment / Ongoing
- [ ] Performance monitored against baseline metrics
- [ ] Drift detection active
- [ ] Periodic bias re-assessment scheduled
- [ ] Annual model review completed
- [ ] Incident reports reviewed and remediated
- [ ] Model retraining triggers defined
- [ ] Regulatory compliance re-verified after material changes
- [ ] Decommissioning plan maintained
