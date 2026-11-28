# UI Wireframes & User Flows Documentation — EverNote

**Project:** EverNote — Digital Legacy Diary & Memory Vault  
**Owners:** UX Lead (UX), Frontend Lead (FE)  
**Figma Low-Fidelity Wireframes:** [EverNote Figma Wireframes](https://www.figma.com/files/team/1475630473915633856/folder/343271076?fuid=1475630472224945108)  
**Baseline Reference:** `docs/project_proposal.md` & `docs/diagrams/use_case_diagram.jpg`  

---

## 1. End-to-End User Flows

```mermaid
flowchart TD
    Start(["WF-01: Main User / Role Sign-In"]) --> RoleCheck{"Select Role & Auth"}

    %% Vault Owner Flow
    RoleCheck -->|"Vault Owner (Password / Face ID)"| CreateOrDash["WF-02: Create Account / Owner Dashboard"]
    CreateOrDash --> DiaryNote["WF-04: Write Diary Note (Mode + Tags + SHA-256 Seal)"]
    CreateOrDash --> TotalEntries["WF-05: Total Entries & Hash Chain List"]
    CreateOrDash --> PhotoMem["WF-06: Photo Memory Attachment"]
    CreateOrDash --> PolicyDSL["WF-07: Legacy Policy DSL Rules"]

    %% Key Trustee Flow
    RoleCheck -->|"Key Trustee (Face ID)"| TrusteeScreen["WF-08: Trustee 2-of-3 Quorum Unlock (Zero Read Access)"]
    TrusteeScreen --> QuorumCheck{"Quorum >= 2 of 3?"}
    QuorumCheck -->|"No (1/3)"| WaitQuorum["Pending 2nd Trustee Shard"]
    QuorumCheck -->|"Yes (2/3)"| UnlockedState["Vault Status: UNLOCKED"]

    %% Beneficiary Flow
    RoleCheck -->|"Beneficiary (Face ID)"| BenQA["WF-09: Beneficiary Reading Modes & Grounded Q&A"]
    BenQA --> PrologCheck["Prolog PolicyEngine Access & Date Check"]
    PrologCheck --> Permitted{"Permitted Memories Found?"}
    Permitted -->|"No"| NeutralMsg["Display Neutral Reply (No Data Leakage)"]
    Permitted -->|"Yes"| CitedReply["Display Grounded Answer + [Memory ID] Citations"]