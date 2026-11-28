# AI Collaboration & Prompt Log — EverNote

**Project:** EverNote — Digital Legacy Diary & Memory Vault  
**Owners:** All Team Leads (PM, BE, FE, LOGIC, AI, UX, QA)  
**Repository:** `https://github.com/Jeah127/EverNote-Legacy-Vault`  
**Phase Covered:** Phase 1 — Planning, Architecture, Design & QA Documentation  

---

## 1. AI Governance & Usage Policy

1. **Human-in-the-Loop Verification:** Every AI-assisted artifact (proposals, EBNF grammar rules, UML diagrams, UX documentation, and QA test suites) was reviewed, edited, and validated by the assigned team leads prior to merging into `develop`.
2. **Zero Security Bypass:** AI tools were used strictly for documentation structuring, diagram synthesis, and test-case expansion—never to bypass deterministic access controls (SWI-Prolog) or cryptographic integrity checks (SHA-256).
3. **Traceability:** All accepted outputs are version-controlled under `docs/` via feature branches and Pull Requests.

---

## 2. Phase 1 AI Collaboration Log

| Log ID | Task Ref | Team Role | AI Tool Used | Prompt Objective / Context | Human Review, Corrections & Final Decision | Output Artifact |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **LOG-01** | Task 1 & 2 | PM, BE | Gemini | Structure the finalized project proposal, problem scope, multi-paradigm architecture, and tech stack rationale (`Python/FastAPI`, `SWI-Prolog`, `Lark EBNF`, `SQLite`). | Team verified alignment with academic rubric, enforced `"Not-a-Legal-Will"` disclaimer guardrail, and confirmed local SQLite + SHA-256 hash chaining. | `docs/project_proposal.md`, `docs/tech_stack_decision.md` |
| **LOG-02** | Task 3 | LOGIC, AI | Gemini | Draft and refine formal EBNF grammar rules for legacy sharing policies (`ALLOW`/`DENY`, `WHEN ALWAYS`/`DECEASED`, `CUSTODY TRANSFER`) and Prolog predicates. | Logic Lead verified unambiguous parsing in Lark, enforced strict `DENY`-first precedence over `ALLOW`, and confirmed closed-world default-deny behavior. | `docs/ebnf_grammar.md` |
| **LOG-03** | Task 4 | BE, LOGIC | Gemini + Draw.io | Generate PlantUML/Mermaid definitions for Use Case (`UC-01`–`UC-14`), Sequence (Grounded Q&A retrieval pipeline), and Class diagrams. | Team imported code into Draw.io, manually adjusted node spacing to eliminate label overlaps, verified exact class/method names, and exported `.jpg` diagrams. | `docs/diagrams/use_case_diagram.jpg`, `sequence_diagram.jpg`, `class_diagram.jpg` |
| **LOG-04** | Task 5 | UX, FE | Gemini + Figma | Map low-fidelity Figma wireframes (`WF-01`–`WF-09`) to end-to-end user flows across Vault Owner, Beneficiary, and Key Trustee roles. | UX Lead built the visual frames in Figma, verified zero-read-access isolation for Trustees, and confirmed persistent `"Not-a-Legal-Will"` banner placement. | `docs/ui_wireframes_and_flows.md` + Figma Wireframes |
| **LOG-05** | Task 6 | QA, PM | Gemini + Python (`openpyxl`) | Audit and expand the 81-case QA test suite across 14 modules; clean PDF text truncation and generate a formatted `.xlsx` tracker. | QA Lead resolved team assumptions (`5-attempt` lockout cooldown, password-only Owner login, `DENY`-first precedence, streak rules), fixed `"Ask Memory AI"` naming, and excluded summary sheet per team preference. | `docs/test_plan.md`, `docs/EverNote_Test_Cases.xlsx` |

---

## 3. Key Architectural Decisions Validated Through AI Review

1. **Deterministic Pre-Filtering Before LLM Prompting:** Confirmed that `GroundedQAService` never queries the database directly; instead, `PolicyEngine` (SWI-Prolog) filters permitted memories first so prompt-injection attempts (`TC-056`) cannot leak `#private` entries.
2. **2-of-3 Quorum Custody Isolation:** Verified that `KeyTrustee` accounts hold encrypted key shards with zero read permissions (`TC-024`, `TC-025`), and that duplicate or tampered shards are rejected (`TC-072`, `TC-074`).
3. **Immutable Audit Trail & Tamper-Evident Sealing:** Confirmed sequential SHA-256 hashing (`TC-040`–`TC-042`) and append-only audit logging (`TC-078`–`TC-080`).

---

## 4. Team Sign-Off

| Role | Contributor Verification | Status | Date |
| :--- | :--- | :--- | :--- |
| **Project Manager (PM)** | Verified complete Phase 1 documentation & Kaneo task traceability | Signed Off | 2026-11-29 |
| **Backend & Logic Leads** | Verified UML, EBNF grammar, and Prolog access-control specifications | Signed Off | 2026-11-29 |
| **UX & QA Leads** | Verified Figma wireframe mapping and 81-case QA test suite | Signed Off | 2026-11-29 |