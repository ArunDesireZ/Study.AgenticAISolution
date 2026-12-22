# {{Capability Name}} - Business Overview

{{SolutionName}} | {{Business Context}}

**Feature:** {{One-sentence description of the business capability and value}}

**Audience:** Business analysts and product owners

**Reference Basis:** {{Technical report title and relevant section names, if available;
otherwise describe the available evidence in business terms. No file paths.}}

## Contents

{{Contents matching the completed sections below}}

## Part A - Common Reference

Shared business facts are stated once here. Part B refers to the applicable
sections instead of repeating them.

### A1. Purpose And Scope

{{What the feature does, why it exists, the need it addresses, and the boundaries
of the selected capability. Distinguish current behavior from proposed changes.}}

#### Who Uses It

| User, Application, Or Feature | Business Need | How It Uses The Capability |
| --- | --- | --- |
| {{Consumer}} | {{Need}} | {{Usage}} |

### A2. Scenario Types And Business Rules

| Scenario | Meaning | Eligibility Or Condition | Business Outcome | See |
| --- | --- | --- | --- | --- |
| {{Scenario}} | {{Business meaning}} | {{Condition}} | {{Outcome}} | {{Part A section}} |

#### Business Rule Summary

{{Plain-language eligibility, filtering, display, authorization, calculation,
and other relevant rules. Identify unconfirmed rules without guessing.}}

### A3. Dependencies And Related Systems

| System Or Team | Business Responsibility | Information Or Outcome Provided | Dependency Impact |
| --- | --- | --- | --- |
| {{Conceptual system/team name}} | {{Role}} | {{Contribution}} | {{Impact if unavailable}} |

{{Explain relevant feature availability and business enablement conditions without
configuration keys, service methods, or technical interfaces.}}

### A4. End-To-End Process Flow

#### A4.1 Business Narrative

{{For each selected flow, provide numbered steps from the initiating user action
or business request to the outcome. Include user-visible pages where relevant,
decisions, handoffs, and alternatives. Avoid technical call sequences.}}

#### A4.2 Business Sequence Diagram

{{Insert an evidence-supported Mermaid sequence diagram with business actors and
plain-language messages, or explain why a reliable diagram cannot be supplied.}}

### A5. Information Involved

#### A5.1 Information Needed And Returned

| Business Step | Information Needed | Information Returned | Business Use |
| --- | --- | --- | --- |
| {{Step}} | {{Business inputs}} | {{Business outputs}} | {{Purpose}} |

#### A5.2 Business Meaning And Transformations

{{Explain meaningful information changes, calculations, defaults, and relationships
without field names, payloads, serialization details, or implementation mappings.}}

### A6. Error And Exception Scenarios

| ID | Business Situation | User Or Business Impact | Recovery Or Next Action | See |
| --- | --- | --- | --- | --- |
| E-01 | {{Situation}} | {{Impact}} | {{Evidenced recovery or unconfirmed}} | {{Relevant section}} |

{{Cover empty results, invalid information, ineligibility, unavailable dependencies,
and incomplete outcomes where relevant. Separate observed recovery from suggestions.}}

### A7. Duplicate Prevention And Consistency Controls

| Control | Business Behavior | Risk Addressed | See |
| --- | --- | --- | --- |
| {{Control or unconfirmed/not applicable}} | {{Behavior}} | {{Risk}} | {{Section}} |

{{Do not equate retries with guaranteed duplicate prevention.}}

### A8. Auditability And Business Tracking

| Business Event | What Is Tracked | Business Purpose | Availability Or Limitation |
| --- | --- | --- | --- |
| {{Event}} | {{Business information, no sensitive values}} | {{Purpose}} | {{Known limitation}} |

### A9. Business State Transitions

| Starting State Or Situation | Trigger Or Decision | Resulting State | Business Consequence |
| --- | --- | --- | --- |
| {{State}} | {{Trigger}} | {{Next state}} | {{Meaning}} |

{{Use business status labels, not internal identifiers. State unconfirmed or not
applicable when a lifecycle cannot be established.}}

### A10. Payment Conditions And Related Business Rules

{{Describe payment, refund, adjustment, settlement, or other financial conditions
only if applicable and evidenced. Otherwise state not applicable or unconfirmed.}}

## Part B - Acceptance Criteria And Scenario Coverage

{{State whether the scenarios reflect documented acceptance criteria,
reverse-engineered current behavior, or proposed criteria needing approval.}}

### AC-01: {{Business Scenario Name}}

#### Acceptance Criteria

**Basis:** {{Documented criterion / observed behavior / proposal requiring approval}}

**Given** {{Business precondition}}

**When** {{Business action or event}}

**Then** {{Observable business outcome}}

#### Scenario Coverage

| Scenario | Given | When | Then | Evidence Status |
| --- | --- | --- | --- | --- |
| {{Normal, alternative, or failure scenario}} | {{Precondition}} | {{Action}} | {{Outcome}} | {{Confirmed or needs confirmation}} |

#### Applies From Part A

| Aspect | Application To This Scenario | See |
| --- | --- | --- |
| {{Aspect}} | {{How it applies}} | {{Part A section ID}} |

{{Repeat the AC block for each relevant scenario; do not assume a fixed count.}}

## Appendix 1 - Additional Business Information

### Information Reference

| Business Step | Information Supplied | Information Received | Notes |
| --- | --- | --- | --- |
| {{Step}} | {{Business terms}} | {{Business terms}} | {{Limitations}} |

### Open Questions And Evidence Limitations

{{List gaps, conflicting descriptions, unavailable evidence, and business decisions
needing confirmation. Do not include source paths or claim runtime validation.}}
