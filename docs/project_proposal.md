# Project Proposal: EverNote — Digital Legacy Diary & Memory Vault

**Document Version:** 1.0  
**Project Name:** EverNote  
**Prepared By:** Documentation Lead (DOC), Backend Lead (BE), UX Lead (UX)  
**Status:** Finalized Reference Baseline  

> **Important Legal Disclaimer (Not a Legal Will):**  
> **EverNote** is strictly a personal digital diary, memory preservation vault, and guided legacy communication tool. Any access policies, release dates, custody transfers, or letters written within EverNote **do not** constitute a legally binding Last Will and Testament, financial power of attorney, or estate transfer instrument under any jurisdiction.

---

## 1. Problem Statement & System Purpose

Individuals accumulate meaningful life stories, personal reflections, family histories, and business lessons over their lifetime. However, conventional note-taking apps and cloud drives suffer from two opposing risks:
1. **Premature Exposure:** Sharing account credentials early compromises personal privacy while the owner is still active.
2. **Permanent Loss:** Keeping accounts locked behind private passwords causes irreplaceable personal memories and parting letters to be lost forever if the owner passes away or becomes incapacitated.

**Purpose of EverNote:**  
EverNote solves this dilemma by providing a **privacy-first, multi-paradigm digital legacy vault**. It allows a Vault Owner to write and organize entries using distinct writing modes, define declarative access rules in a custom policy language, seal entries in a tamper-evident hash chain, and entrust vault unlock authority to a **2-of-3 Trustee quorum**—while ensuring that Registered Askers only receive verified, cited answers from entries they are explicitly permitted to view.

---

## 2. System Users & Roles

EverNote enforces strict role separation across three user types (all examples below use **fictional data only**):

| User Role | Fictional Example | Responsibilities & Permissions |
| :--- | :--- | :--- |
| **Vault Owner** | *Mateo Reyes* | Creates, edits, and tags diary entries; selects entry writing modes; authors and updates the legacy access policy; enrolls Registered Askers and Trustees. Has full unrestricted access to their own vault. |
| **Registered Askers (Beneficiaries)** | *Maria Reyes* (Daughter), *Carlos Reyes* (Brother) | Authenticated family members or trusted contacts who can query the vault via the Q&A interface. Access is governed strictly by **deny-by-default** Prolog rules, entry tags, vault state, and letter release dates. |
| **Key Trustees** | *Trustee Ana*, *Trustee Ben*, *Trustee Clara* | Human custodians holding 1 of 3 recovery key shards. Trustees have **zero read access** to diary entries, media, or policies. When at least **2 of 3 Trustees** verify their shards, the vault transitions from `ACTIVE` to `FROZEN` (unlocked for legacy release). |

---

## 3. Scope & Limitations

### 3.1 In-Scope
* Multi-paradigm architecture integrating Object-Oriented domain models, Functional data pipelines, a custom EBNF Policy Parser, a Prolog access-control engine, and a Grounded Q&A AI assistant.
* Tamper-evident SHA-256 hash chaining for stored vault entries.
* Distinct entry writing modes controlling visibility and immutability.
* Web user interface supporting Owner authoring/policy management, Registered Asker Q&A with citations, and Trustee shard verification.

### 3.2 Out-of-Scope
* Legal notarization, probate verification, or binding financial/property asset transfer.
* Storage or automated distribution of banking passwords, cryptocurrency private keys, or government-issued legal deeds.
* Autonomous death-certificate scraping from civil registries (vault state transitions rely exclusively on the 2-of-3 Trustee quorum mechanism).

---

## 4. Six Required Core Components

1. **Policy DSL & EBNF Parser:** Parses human-readable legacy instructions written by the Vault Owner (covering protocol permissions, letter release dates, custody transfer rules, and default writing modes) into structured policy facts.
2. **Prolog Access Control Engine:** Evaluates access requests using declarative logic rules (`deny-by-default`, `ALLOW`/`DENY` precedence, tag matching, release-date checks, and `ACTIVE` vs. `FROZEN` vault states).
3. **Entry Pipeline & Tamper-Evident Hash Chain:** Processes new entries functionally, assigns metadata (timestamps, tags, writing mode), and links each entry to the previous entry via a cryptographic **SHA-256 hash chain** to detect unauthorized tampering.
4. **Writing Modes Engine:** Manages entry lifecycle states—such as *Private Reflection* (owner-only), *Legacy Keep* (releasable under policy conditions), and *Time-Capsule Letter* (locked until a specified release date).
5. **2-of-3 Trustee Threshold Recovery:** Splits vault unlock custody across three independent Trustees, requiring a minimum quorum of two verified shards to transition the vault to `FROZEN` status.
6. **Grounded Memory Q&A AI:**
   * **Model:** A dedicated Large Language Model (LLM) configured with zero direct database or file-system access.
   * **Tools:** Restricted exclusively to calling a backend `search_permitted_entries(asker_id, query)` tool that pre-filters entries through the Prolog Access Control Engine.
   * **Instructions:** Strictly instructed to answer *only* from retrieved permitted entries with explicit entry citations, never speculate or fabricate memories, and output a standardized **neutral reply** when zero permitted entries match or exist.

---

## 5. Functional Requirements (FR)

* **FR-1 (Authentication & Role Routing):** The system shall authenticate Vault Owners, Registered Askers, and Key Trustees and route each user to their isolated workspace.
* **FR-2 (Entry Authoring & Writing Modes):** The Vault Owner shall be able to create entries with titles, dates, tags (e.g., `family`, `business`), content, optional release dates, and a selected writing mode.
* **FR-3 (Hash Chain Sealing):** Upon saving an entry, the pipeline shall compute its SHA-256 hash linked to the preceding entry's hash and verify chain integrity on read.
* **FR-4 (Policy DSL Parsing):** The Owner shall be able to write and update legacy policies validated against the formal EBNF grammar, rejecting syntax errors with clear line/token feedback.
* **FR-5 (Prolog Access Evaluation):** Every read or Q&A retrieval request shall invoke the Prolog engine to verify whether the Asker satisfies all active policy conditions and release dates.
* **FR-6 (2-of-3 Trustee Unlock):** The system shall record individual Trustee shard verifications and transition the vault state to `FROZEN` once two distinct Trustees confirm unlock.
* **FR-7 (Grounded Q&A & Citation Display):** When a Registered Asker submits a question, the AI shall invoke the permitted-entry search tool and return an answer citing the exact source entry IDs/titles, or a neutral reply if no permitted entries apply.

---

## 6. Non-Functional Requirements (NFR)

* **NFR-1 Security (Deny-by-Default):** Access to any vault entry is denied unless an explicit `ALLOW` rule evaluates to true in Prolog, no overriding `DENY` rule exists, and all release-date/state conditions are satisfied.
* **NFR-2 Privacy Isolation:** Key Trustees shall never view entry content or policy rules; the LLM shall never read raw vault storage directly.
* **NFR-3 AI Honesty & Non-Hallucination:** The Q&A assistant must never invent facts, extrapolate beyond retrieved text, or reveal the existence of restricted entries when denying or returning a neutral response.
* **NFR-4 Data Integrity & Reliability:** Any modification to a historical entry's text or timestamp must break the SHA-256 hash chain verification check.
* **NFR-5 Usability & Clarity:** Denied access, unreached release dates, and empty search results must display clear, respectful, and non-leaking UI states alongside the visible *Not-a-Legal-Will* disclaimer.

---

## 7. Key Assumptions

1. All entries, users, and test scenarios used during development and evaluation are **100% fictional** and contain no real personal data.
2. The Vault Owner configures their legacy policy and Trustee roster while the vault is in the `ACTIVE` state.
3. Clock/date comparisons for letter release dates evaluate against the system's standardized UTC/local ISO-8601 date.

---

## 8. Team Review & Sign-Off

| Role | Team Member Name | Approval Status |
| :--- | :--- | :--- |
| **Documentation Lead (DOC)** | Flores Jonah | Approved |
| **Backend Lead (BE)** | Lacra Jeah G. | Approved |
| **Frontend Lead (FE)** | Gileego Althea M. | Approved |
| **UX Lead (UX)** | Luares Allowena Claire F. | Approved |
| **Project Manager** | Grayda Rashelle G. | Approved |