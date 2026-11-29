# EverNote Legacy Policy Language — Sample Programs & Paper Derivation Proofs

## 1. Statement Semantics (Team Reference)
| Statement Type | Keyword | Meaning |
| :--- | :--- | :--- |
| **Beneficiary Declaration** | `BENEFICIARY` | Registers a family member or trustee and assigns their vault role (`ASKER`, `TRUSTEE`, `EXECUTOR`). |
| **Protocol Permissions** | `PROTOCOL` | Defines allowed actions during vault lifecycle states (`NORMAL`, `CHECKIN_OVERDUE`, `EMERGENCY`, `MEMORIAL`). |
| **Letter Release** | `RELEASE LETTER` | Schedules sealed letters or capsules to unlock on a specific date, duration, or lifecycle event. |
| **Custody Transfer** | `TRANSFER CUSTODY` | Transfers administrative stewardship of the vault to a designated trustee under verified conditions. |
| **Default Writing Mode** | `DEFAULT MODE` | Sets the baseline privacy and AI-indexing behavior for newly created entries. |
| **Memory Access Rule** | `ALLOW / DENY ACCESS` | Explicitly grants or blocks access to specific entries or tags (compiles directly to Prolog predicates). |

---

## 2. Three Sample Programs Accepted by the Grammar

### Sample Program 1: Standard Family Vault Policy (Matches Handout Sample)
```ebnf
DEFAULT MODE PRIVATE SENSITIVITY MEDIUM;
BENEFICIARY maria ROLE ASKER RELATION "Daughter";
BENEFICIARY carlos ROLE TRUSTEE RELATION "Brother";
PROTOCOL NORMAL ALLOW READ_MEMORIES, ASK_AI FOR maria IF STATE IS NORMAL;
ALLOW ACCESS TO ENTRY entry_01 FOR maria;
ALLOW ACCESS TO ENTRY entry_02 FOR maria;
DENY ACCESS TO ENTRY entry_03 FOR maria;