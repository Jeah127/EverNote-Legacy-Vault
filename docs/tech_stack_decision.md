# Technology Stack Decision Note — EverNote

**Project:** EverNote — Digital Legacy Diary & Memory Vault  
**Owners:** Backend Lead (BE), Frontend Lead (FE)  
**Status:** Finalized & Verified across Team Environments  

---

## 1. Multi-Paradigm Architecture Rationale

EverNote is intentionally designed as a multi-paradigm system so that each core concern is solved by the programming paradigm best suited to its guarantees:

| Architectural Layer / Role | Chosen Technology | Paradigm | Why It Fits Its Paradigm |
| :--- | :--- | :--- | :--- |
| **Core Domain Models & Services** | **Python 3.11+ (FastAPI + Pydantic)** | **Object-Oriented (OOP)** | Encapsulates core entities (`VaultOwner`, `RegisteredAsker`, `KeyTrustee`, `MemoryEntry`, `PolicyRule`) with strict type validation, clear interfaces, and clean dependency boundaries. |
| **Entry Processing & Hash Chain** | **Python Pure Functions (`hashlib`, `dataclasses`)** | **Functional** | Entry transformation, tag normalization, and SHA-256 hash-chain linking are implemented as deterministic, side-effect-free pipelines (`prev_hash + payload -> current_hash`) ensuring repeatable integrity verification. |
| **Access Control & Policy Inference** | **SWI-Prolog + `pyswip`** | **Logic / Declarative** | Access control (`deny-by-default`, `ALLOW`/`DENY` conflict resolution, release-date guards, and 2-of-3 Trustee quorum states) is expressed as formal Horn clauses rather than fragile nested `if/else` chains. |
| **Grounded Q&A & Orchestration** | **LLM API + Python Tool-Calling Script** | **AI / Tool-Augmented Scripting** | Separates natural-language synthesis from vault storage. A deterministic Python orchestrator executes `search_permitted_entries()` (filtered by Prolog) and passes only authorized snippets with entry IDs to the LLM. |
| **User Interface** | **HTML5, CSS3, Vanilla JavaScript** | **Event-Driven / Component UI** | Zero-build, lightweight browser client that cleanly separates Owner authoring/policy views, Asker cited Q&A screens, and Trustee shard custody dashboards while communicating over REST JSON endpoints. |
| **Relational Persistence** | **MySQL (InnoDB)** | **Relational / ACID** | Guarantees durable, transactional storage for users, hash-chained entries, parsed policy rules, and Trustee verification records. |

---

## 2. Team Environment Setup & Verification

Every team member runs the exact same setup:

1. **Install Python 3.11+** and **SWI-Prolog** (`swipl` available on system `PATH`).
2. **Install Python dependencies** from the repository root:
   ```bash
   pip install -r requirements.txt