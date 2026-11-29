# Entity Relationship Diagram (ERD) & Storage Architecture

## 1. Storage Design Decisions

To preserve immutability, enforce policy-based access control, and maintain cryptographic tamper evidence across the **EverNote Legacy Vault**, persistence is separated into five core concerns:

1. **Vault & Lifecycle (Death Trigger) State (`OWNERS`, `VAULTS`)**
   - Each `Owner` owns a `Vault` that tracks the active lifecycle state (`NORMAL`, `CHECKIN_OVERDUE`, `EMERGENCY`, `MEMORIAL`) along with check-in timestamps (`last_checkin_at`, `checkin_interval_days`, `triggered_at`) to drive the dead-man's switch / death trigger state machine.
2. **Immutable Original Entries (`ENTRIES`)**
   - Original user entries are stored in `ENTRIES` with an append-only database constraint (no `UPDATE` or `DELETE` permitted on content columns).
   - Subtype-specific attributes (`DiaryEntry.mood`, `LetterOfWishes.recipient_beneficiary_id`, `LetterOfWishes.release_date`, `AudioMemoryEntry.duration_seconds`) are stored cleanly via single-table inheritance with `entry_type` discriminator so original payloads remain untouched.
3. **Separate Processed Versions (`PROCESSED_ENTRY_VERSIONS`)**
   - Outputs from the pure functional text pipeline (`normalized_text`, `extracted_names`, `extracted_topics`, `corrected_text`, `unified_diff`) are stored in a separate table referencing `ENTRIES(entry_id)`. This guarantees the original entry is never overwritten or mutated.
4. **Access Control, Policies, Protocols & Grants (`POLICIES`, `BENEFICIARIES`, `PROTOCOLS`, `GRANTS`)**
   - Raw EBNF policy definitions are versioned in `POLICIES` and compiled into structured `PROTOCOLS` (bound to a `required_state`) and `GRANTS` (`target_type`: `ALL` | `TAG` | `ENTRY`, `target_value`, `action`, `allowed`).
   - Each `Beneficiary` is assigned a `Protocol` governing what they may read in each vault state.
5. **Tamper-Evident Append-Only Hash Chain (`CHAIN_BLOCKS`)**
   - Every appended entry produces an immutable `CHAIN_BLOCKS` record storing its sequential `block_index`, `previous_hash` (referencing the prior block's `entry_hash`, or `64x'0'` for genesis), and SHA-256 `entry_hash`.

---

## 2. Entity Relationship Diagram (Mermaid ERD)

```mermaid
erDiagram
    OWNERS ||--|| VAULTS : owns
    OWNERS ||--o{ BENEFICIARIES : registers
    OWNERS ||--o{ POLICIES : authors

    VAULTS ||--o{ ENTRIES : stores
    VAULTS ||--o{ CHAIN_BLOCKS : secures

    ENTRIES ||--|| CHAIN_BLOCKS : anchored_by
    ENTRIES ||--o{ PROCESSED_ENTRY_VERSIONS : derives
    ENTRIES ||--o{ ENTRY_TAGS : tagged_with

    BENEFICIARIES }o--|| PROTOCOLS : governed_by
    POLICIES ||--o{ PROTOCOLS : compiles_into
    PROTOCOLS ||--|{ GRANTS : contains

    OWNERS {
        string owner_id PK
        string name
        string email UK
        timestamp created_at
    }

    VAULTS {
        string vault_id PK
        string owner_id FK, UK
        string lifecycle_state "NORMAL | CHECKIN_OVERDUE | EMERGENCY | MEMORIAL"
        int checkin_interval_days
        timestamp last_checkin_at
        timestamp death_trigger_activated_at "Nullable until trigger fires"
    }

    ENTRIES {
        string entry_id PK
        string vault_id FK
        string entry_type "DiaryEntry | LetterOfWishes | AudioMemoryEntry"
        string title
        text original_text "Immutable after insert"
        date entry_date
        string sensitivity "LOW | MEDIUM | SEALED"
        string mood "Nullable (DiaryEntry)"
        string recipient_beneficiary_id FK "Nullable (LetterOfWishes)"
        date release_date "Nullable (LetterOfWishes)"
        int duration_seconds "Nullable (AudioMemoryEntry)"
        timestamp created_at
    }

    ENTRY_TAGS {
        string entry_id PK, FK
        string tag PK
    }

    PROCESSED_ENTRY_VERSIONS {
        string version_id PK
        string entry_id FK
        text normalized_text
        json extracted_names
        json extracted_topics
        text corrected_text
        text unified_diff
        timestamp processed_at
    }

    CHAIN_BLOCKS {
        int block_index PK
        string vault_id PK, FK
        string entry_id FK, UK
        string previous_hash "64-char SHA-256 (0*64 at genesis)"
        string entry_hash UK "64-char SHA-256 digest"
        timestamp appended_at
    }

    BENEFICIARIES {
        string beneficiary_id PK
        string owner_id FK
        string protocol_id FK
        string name
        string role "ASKER | TRUSTEE | EXECUTOR"
        string relation
    }

    POLICIES {
        string policy_id PK
        string owner_id FK
        string policy_name
        text ebnf_source_text
        int version
        timestamp created_at
    }

    PROTOCOLS {
        string protocol_id PK
        string policy_id FK
        string name
        string required_state "NORMAL | CHECKIN_OVERDUE | EMERGENCY | MEMORIAL"
    }

    GRANTS {
        string grant_id PK
        string protocol_id FK
        string target_type "ALL | TAG | ENTRY"
        string target_value
        string action "READ_MEMORIES | TRIGGER_MEMORIAL"
        boolean allowed "DENY overrides ALLOW"
        string condition "Optional EBNF predicate"
    }