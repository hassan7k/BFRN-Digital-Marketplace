# Candidate Major Functionalities Scope & Analysis

**Module:** UFCFTR-30-3 - Distributed and Enterprise Software Development  
**Project:** Bristol Regional Food Network (BFRN) Digital Marketplace  

---

## 1. Executive Summary
Based on the strategic process analysis and high-level BPMN modeling, two core business functionalities have been identified for detailed operational modeling and Camunda process automation.

---

## 2. Functionality 1: Multi-Vendor Trading, Payment & Settlement Lifecycle

### 2.1 Description & Scope
This functionality manages the end-to-end customer order journey, spanning product listing validation, multi-vendor cart aggregation, payment processing, producer notifications, and automated commission distribution.

### 2.2 Key Participants & Lanes
* **Customer:** Browses, selects products across different local producers, and submits multi-orders.
* **Producer:** Receives order notifications, updates inventory, and fulfills goods.
* **Marketplace Platform:** Handles order validation, 5% commission calculation, and settlement.
* **External Services:** Certification Verification Service, Payment Service (Sandbox), Notification Service.

### 2.3 Process Flow & Requirements
1. **Producer Registration & Listing:** Product registration with seasonal availability and credential verification.
2. **Catalog Publishing:** Validated listings published on the platform.
3. **Multi-Vendor Checkout:** Customer places an order spanning items from multiple producers.
4. **Order Aggregation & Validation:** Grouping items by producer and verifying stock.
5. **Payment Execution:** Charging customer via Payment Service and deducting 5% commission.
6. **Fulfillment & Settlement:** Notifying producers and distributing earnings.

---

## 3. Functionality 2: Food Safety Quality Incident Management & Traceability

### 3.1 Description & Scope
This functionality provides governance and exception-handling capabilities when a food safety complaint or quality dispute arises, allowing the Administrator to freeze batch sales and resolve incidents.

### 3.2 Key Participants & Lanes
* **Customer:** Reports quality issues or food safety complaints.
* **Marketplace Administrator:** Investigates incidents, audits traceability data, and enforces compliance.
* **Producer:** Provides batch logs and receives incident alerts.

### 3.3 Process Flow & Requirements
1. **Incident Trigger:** Customer logs a formal quality complaint.
2. **Triage & Isolation:** Administrator isolates the affected batch and halts listed stock.
3. **Traceability Investigation:** Querying historical supply chain data and producer logs.
4. **Resolution Decision:** Issuing refunds, batch recalls, or compliance warnings.

---

## 4. Legal, Ethical, Social and Professional Considerations

These are design considerations for a UK/England deployment, not a claim that the current prototype is compliant. Responsibilities should be confirmed against the final operating model before launch. The payment integration is currently a sandbox.

### 4.1 Legal

- **Data protection:** UK GDPR and the Data Protection Act 2018 apply to personal data such as account, order and incident-contact details. Define controller/processor roles and a lawful basis; minimize collection, restrict access, provide a privacy notice, and set retention and deletion rules.
- **Food safety and product information:** Confirm which parties have food-business responsibilities under the operating model. Provide accurate product, origin and allergen information; verify certification claims; retain producer, product/batch and order links needed to investigate incidents and support withdrawals.
- **Consumer and payment transparency:** Clearly identify the seller and show total prices, marketplace fees, delivery/collection responsibilities, and refund or complaint terms before checkout. Confirm required pre-contract information and applicable cancellation terms. Before real transactions, assess payment-provider, security and regulatory responsibilities; do not store card details in the marketplace.
- **Electronic messages:** Separate essential order or safety notices from promotional messages. Apply PECR consent and opt-out requirements to direct marketing.

### 4.2 Ethical

- Explain the 5% commission and producer settlement calculations clearly, and apply them consistently.
- Do not imply that products are certified or safe beyond what has been verified and recorded.
- Handle complaints impartially; document reasons for product suspension or refunds, and notify affected customers promptly.
- Use customer contact details only for stated purposes, with access limited to people handling orders or incidents.

### 4.3 Social

- Make producer listing and customer checkout usable for people with different levels of digital confidence; use plain language and accessible forms.
- Consider accessibility duties under the Equality Act 2010 and use WCAG 2.2 as a practical design benchmark.
- Avoid disadvantaging small producers or customers with limited transport, connectivity or ability to collect orders; make per-producer fulfilment choices and responsibilities clear.

### 4.4 Professional

- Apply privacy and security by design, including role-based access and auditable changes to product, payment and incident records.
- Test stock mismatches, failed payments, refunds, failed notifications and incident escalation, as well as the normal order path.
- Document requirements, decisions, testing evidence and limitations; review legal assumptions with appropriate specialists before production.
- Label the payment integration as a sandbox and service tasks as proposed until implemented and tested. Follow the [BCS Code of Conduct](https://www.bcs.org/membership-and-registrations/become-a-member/bcs-code-of-conduct/) and use properly licensed third-party material.

### 4.5 References

- [UK GDPR guidance (ICO)](https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/) and [Data Protection Act 2018](https://www.legislation.gov.uk/ukpga/2018/12/contents)
- [Food Safety Act 1990](https://www.legislation.gov.uk/ukpga/1990/16/contents) and [Food Information Regulations 2014](https://www.legislation.gov.uk/uksi/2014/1855/contents/made)
- [Consumer Rights Act 2015](https://www.legislation.gov.uk/ukpga/2015/15/contents) and [Consumer Contracts Regulations 2013](https://www.legislation.gov.uk/uksi/2013/3134/contents/made)
- [Privacy and Electronic Communications Regulations 2003](https://www.legislation.gov.uk/uksi/2003/2426/contents/made) and [Equality Act 2010](https://www.legislation.gov.uk/ukpga/2010/15/contents)
