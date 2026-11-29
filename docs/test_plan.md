# Test Plan & Acceptance Checklist — EverNote

**Project:** EverNote — Digital Legacy Diary & Memory Vault  
**Owners:** QA Lead (QA), Project Manager (PM)  
**Detailed Test Suite:** [`docs/EverNote_Test_Cases.xlsx`](https://drive.google.com/drive/folders/1Xx5cr-8_J_IOTDX3E_Jv7rI0x04xVtkP?usp=drive_link) (81 Test Cases across 14 Modules)  
**Baseline Reference:** `docs/project_proposal.md`, `docs/diagrams/use_case_diagram.jpg`, & `docs/ui_wireframes_and_flows.md`  

---

## 1. Test Scope & Verification Strategy

This test plan validates the functional correctness, cryptographic integrity, deterministic access control, and hallucination resistance of EverNote across its four programming paradigms:

1. **OOP Core & Role-Based Access Control (Python / FastAPI):** Dual authentication (`VaultOwner` password login; `Beneficiary` and `KeyTrustee` Face ID login), strict role isolation, and vault lifecycle transitions (`PRIVATE_ACTIVE` → `UNLOCKED`).
2. **Cryptographic Integrity (SHA-256 Hash Chain):** Tamper-evident entry sealing and hash verification across sequential memory entries.
3. **Formal Policy Grammar (EBNF DSL Parser):** Valid syntax compilation and strict rejection of malformed legacy sharing policies.
4. **Logic Access Control (SWI-Prolog Engine):** Deterministic enforcement of `ALLOW`/`DENY` (with `DENY`-first precedence), `WHEN ALWAYS` vs. `WHEN DECEASED` timing conditions, and `2-of-3` Trustee quorum thresholds.
5. **Grounded AI Synthesis (Ask Memory AI Service):** Strict retrieval isolation (only Prolog-permitted entries passed to LLM), mandatory `[Memory ID]` citations, prompt-injection resistance, and neutral fallback responses when zero entries qualify.

---

## 2. Test Environment & Tooling

* **Unit & API Integration Testing:** `pytest` + FastAPI `TestClient`
* **Logic Rule Verification:** `swipl` (SWI-Prolog CLI & `pyswip` bridge test suite)
* **Grammar & Parser Testing:** `lark` EBNF grammar unit tests
* **Database:** Isolated `SQLite` test database (`test_evernote.db`) reset per test suite run

---

## 3. Test Coverage Summary (81 Total Test Cases)

Full step-by-step test cases, test data, and execution tracking are maintained in **`docs/EverNote_Test_Cases.xlsx`**:

| Module | Test Case IDs | Total Cases | Key Focus Areas |
| :--- | :--- | :---: | :--- |
| **Legal Banner** | `TC-001` – `TC-002` | 2 | Persistent `"NOT A LEGAL WILL"` banner visibility & non-dismissibility |
| **Registration** | `TC-003` – `TC-011` | 9 | Role sign-up, required fields, unique username, Face ID capture, password strength |
| **Login - Owner** | `TC-012` – `TC-015` | 4 | Password authentication, invalid login handling, 5-attempt cooldown lockout |
| **Login - Face ID** | `TC-016` – `TC-022` | 7 | Live biometric verification, liveness anti-spoofing, Owner password enforcement |
| **Role Access (RBAC)** | `TC-023` – `TC-028` | 6 | Strict role isolation across Owner, Beneficiary, and Trustee; session logout |
| **My Memories** | `TC-029` – `TC-035` | 7 | Writing modes (`Family Memory`, `Legacy Letter`, `Daily Reflection`), tags, XSS safety |
| **Reading Styles** | `TC-036` – `TC-039` | 4 | `Original`, `Clean Spelling`, and `Polished Card` modes without altering stored text |
| **Digital Fingerprint** | `TC-040` – `TC-042` | 3 | SHA-256 seal generation, determinism, and database tamper detection |
| **Sharing Rules (DSL)** | `TC-043` – `TC-051` | 9 | EBNF syntax validation, `WHEN ALWAYS`/`DECEASED`, `DENY`-first precedence, default-deny |
| **Ask Memory AI** | `TC-052` – `TC-058` | 7 | Grounded answers with `[Memory ID]` citations, neutral fallback, prompt-injection defense |
| **Mood Check-In** | `TC-059` – `TC-068` | 10 | 6 moods, intensity bounds (`1–5`), Most Frequent Mood, Average Positivity, streak logic |
| **Trustee Custody (2-of-3)** | `TC-069` – `TC-077` | 9 | Valid 2-of-3 trustee pairs, single-shard/duplicate/tampered rejection, unlock state rules |
| **Vault Activity** | `TC-078` – `TC-080` | 3 | Append-only audit trail logging for valid and failed security events |
| **End-to-End** | `TC-081` | 1 | Complete 2-minute end-to-end system workflow verification |

---

## 4. Release Acceptance Checklist

- [ ] **Multi-Paradigm Integration:** Python OOP backend, SWI-Prolog policy engine, EBNF DSL parser, and Ask Memory AI service operate end-to-end without manual intervention (`TC-081`).
- [ ] **Cryptographic Tamper-Evidence:** All saved entries generate sequential SHA-256 fingerprints, and tampered records are reliably flagged (`TC-040` – `TC-042`).
- [ ] **Deterministic Access Isolation:** Prolog enforces `WHEN ALWAYS`, `WHEN DECEASED`, default-deny, and `DENY`-first precedence (`TC-043` – `TC-051`).
- [ ] **2-of-3 Quorum Custody:** Vault remains locked with `1/3`, duplicate, or corrupted shards, and unlocks immediately upon `2/3` valid Trustee submissions (`TC-069` – `TC-077`).
- [ ] **Zero-Hallucination Grounded Q&A:** Every factual claim in Ask Memory AI maps to a permitted `[Memory ID]` citation, and unauthorized or unknown queries return a neutral fallback (`TC-052` – `TC-058`).
- [ ] **Mandatory Legal Guardrail:** `"NOT A LEGAL WILL"` banner is verified across all screens (`TC-001` – `TC-002`).

---

## 5. Team Review & Sign-Off

| Role | Responsibility | Status | Date |
| :--- | :--- | :--- | :--- |
| **Documentation** | Test Suite Execution & Defect Verification | Approved | 2026-11-29 |
| **Project Manager (PM)** | Acceptance Criteria & Scope Sign-Off | Approved | 2026-11-29 |
| **Backend Lead (BE)** | API, Auth & SHA-256 Chain Verification | Approved | 2026-11-29 |
| **Frontend** | Prolog Engine, EBNF Parser & Grounded Q&A | Approved | 2026-11-29 |