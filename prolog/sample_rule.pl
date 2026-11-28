% EverNote — Sample Access Rule for Python-to-Prolog Bridge Verification
% Rule: An asker can read an entry ONLY IF an explicit allow rule exists,
% the entry tag matches, and the vault is in the required state (or rule is always).

vault_state(frozen).

entry(entry_01, family).
entry(entry_02, business).
entry(entry_03, private_diary).

allow(maria, family, frozen).
allow(maria, business, always).

can_read(Asker, EntryID) :-
    entry(EntryID, Tag),
    vault_state(State),
    allow(Asker, Tag, RequiredState),
    (RequiredState == State ; RequiredState == always).