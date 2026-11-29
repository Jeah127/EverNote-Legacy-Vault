# ✦ EverNote — Digital Legacy Diary & Memory Vault

**EverNote** is a privacy-first digital legacy diary and memory preservation system built using a multi-paradigm architecture (Object-Oriented, Functional, Logic/Prolog, and Grounded AI). It enables a Vault Owner to preserve personal entries, photos, voice keepsakes, and legacy letters while enforcing fine-grained access policies and 2-of-3 Trustee threshold recovery.

> **Disclaimer (Not a Legal Will):** EverNote is a personal digital diary and memory preservation vault. Access policies, letters, and instructions configured within EverNote do not constitute a legally binding Last Will and Testament or estate transfer instrument.

---

## Team Members

| Role | Full Name |
| :--- | :--- |
| **Backend Lead (BE)** | Lacra Jeah G. |
| **Documentation Lead (DOC)** | Flores  Jonah  |
| **Frontend Lead (FE)** | Gillego Althea M.|
| **UX / Design Lead (UX)** | Luares Allowena Claire F. |
| **Quality Assurance Lead (QA)** | Grayda Rashelle |

---

## Repository Structure

```text
evernote-legacy-vault/
├── src/                  # Core source code (FastAPI backend, frontend UI, Prolog bridge)
│   ├── api/              # Object-oriented & functional backend services + MySQL layer
│   └── frontend/         # Web user interface (HTML, CSS, Vanilla JS)
├── grammar/              # EBNF grammar definitions and sample policy programs
├── prolog/               # Prolog knowledge base and access-control inference rules
├── tests/                # Unit, parser, Prolog rule, and integration test suites
├── docs/                 # Project proposal, tech stack decision note, UML diagrams, AI design note
└── reports/              # Sprint status reports, evaluation write-ups, and final defense docs

## Running the Frontend Skeleton
1. cd frontend
2. npm install
3. npm run dev

---

## Running Automated Tests

Run all automated unit, integration, and QA tamper-detection tests with one command:

```bash
python -m unittest discover -s backend/tests -v
```

- **Pipeline Coverage**: Normal and edge-case tests for `normalize_text`, `extract_names_and_topics`, `correct_text`, `diff_text`, and `run_entry_pipeline`.
- **Hash Chain Tamper Detection**: Verifies payload edits, metadata/recipient tampering, block deletion, reordering, forged hashes, and broken pointers.
- **Defect Policy**: Any failed test is logged as a Bug in Kaneo with the owner assigned.
