
% EverNote Legacy Vault - Prolog Fact Structure & Access Control Rules

% Default-deny policy:
%   - A person with no assigned protocol is denied everything.
%   - Access levels are hierarchical:
%       none < existence < summary < full
%   - Explicit 'deny' grants override 'allow' grants at the same or higher level.


:- discontiguous person/3.
:- discontiguous assigned_protocol/2.
:- discontiguous protocol/3.
:- discontiguous entry/5.
:- discontiguous entry_tag/2.
:- discontiguous grant/5.

% ----------------------------------------------------------------------------
% 1. Current Vault State
% ----------------------------------------------------------------------------
vault_state(normal).

% ----------------------------------------------------------------------------
% 2. Registered People: person(PersonId, Name, Role)
% ----------------------------------------------------------------------------
person(owner_juan, 'Juan Dela Cruz', owner).
person(maria, 'Maria Dela Cruz', asker).
person(carlos, 'Carlos Reyes', trustee).
person(elena, 'Elena Santos', executor).
person(visitor_ben, 'Ben Cruz', asker).

% ----------------------------------------------------------------------------
% 3. Protocols: protocol(ProtocolId, ProtocolName, RequiredVaultState)
% ----------------------------------------------------------------------------
protocol(proto_family_normal, 'Family Normal Protocol', normal).
protocol(proto_trustee_normal, 'Trustee Overview Protocol', normal).
protocol(proto_memorial_full, 'Memorial Full Release Protocol', memorial).

% ----------------------------------------------------------------------------
% 4. Person -> Protocol Assignments: assigned_protocol(PersonId, ProtocolId)
%    Note: visitor_ben intentionally has NO assigned protocol (denied all).
% ----------------------------------------------------------------------------
assigned_protocol(owner_juan, proto_family_normal).
assigned_protocol(maria, proto_family_normal).
assigned_protocol(carlos, proto_trustee_normal).
assigned_protocol(elena, proto_memorial_full).

% ----------------------------------------------------------------------------
% 5. Entries: entry(EntryId, Title, Summary, FullText, Sensitivity)
% ----------------------------------------------------------------------------
entry(e_grad, 'Graduation Day', 'Summary: Proud graduation memory.', 'Full text: Dear Maria, watching you graduate was my proudest moment.', medium).
entry(e_will, 'Final Letter of Wishes', 'Summary: Estate and family wishes.', 'Full text: Confidential instructions for my executor and children.', sealed).
entry(e_lullaby, 'Grandmother Lullaby', 'Summary: Childhood song recording.', 'Full text: Audio transcript of Lola singing in Bicol.', low).

% ----------------------------------------------------------------------------
% 6. Entry Tags: entry_tag(EntryId, Tag)
% ----------------------------------------------------------------------------
entry_tag(e_grad, family).
entry_tag(e_grad, milestone).
entry_tag(e_will, legal).
entry_tag(e_will, sealed).
entry_tag(e_lullaby, family).
entry_tag(e_lullaby, audio).

% ----------------------------------------------------------------------------
% 7. Grants: grant(ProtocolId, TargetType, TargetValue, AccessLevel, Effect)
%    TargetType  : all | tag | entry
%    AccessLevel : existence | summary | full
%    Effect      : allow | deny
% ----------------------------------------------------------------------------

% Family Normal Protocol:
% - Full access to anything tagged 'family'
% - Summary access to 'e_will'
% - Explicit deny on full access to 'e_will'
grant(proto_family_normal, tag, family, full, allow).
grant(proto_family_normal, entry, e_will, summary, allow).
grant(proto_family_normal, entry, e_will, full, deny).

% Trustee Overview Protocol:
% - Existence-only access to all entries during normal state
grant(proto_trustee_normal, all, '*', existence, allow).

% Memorial Full Release Protocol:
% - Full access to all entries once vault reaches 'memorial' state
grant(proto_memorial_full, all, '*', full, allow).

% ----------------------------------------------------------------------------
% 8. Access Control Rules (Closed-World Default Deny)
% ----------------------------------------------------------------------------

% Access hierarchy rank
level_rank(none, 0).
level_rank(existence, 1).
level_rank(summary, 2).
level_rank(full, 3).

% Target matching helper
grant_matches_entry(all, '*', _EntryId).
grant_matches_entry(entry, EntryId, EntryId).
grant_matches_entry(tag, Tag, EntryId) :-
    entry_tag(EntryId, Tag).

% A grant is active only if the person is registered, holds the protocol,
% and the protocol's required state matches the current vault_state.
active_grant(PersonId, EntryId, Level, Effect) :-
    person(PersonId, _Name, _Role),
    assigned_protocol(PersonId, ProtocolId),
    protocol(ProtocolId, _ProtoName, ReqState),
    vault_state(ReqState),
    grant(ProtocolId, TargetType, TargetVal, Level, Effect),
    grant_matches_entry(TargetType, TargetVal, EntryId).

% Explicit denial at RequestedLevel or at a lower prerequisite level
explicitly_denied(PersonId, EntryId, RequestedLevel) :-
    level_rank(RequestedLevel, ReqRank),
    active_grant(PersonId, EntryId, DeniedLevel, deny),
    level_rank(DeniedLevel, DenRank),
    DenRank =< ReqRank.

% Core authorization predicate:
% Succeeds iff PersonId is granted at least RequestedLevel on EntryId
% and is not explicitly denied.
can_access(PersonId, EntryId, RequestedLevel) :-
    entry(EntryId, _Title, _Summary, _FullText, _Sensitivity),
    level_rank(RequestedLevel, ReqRank),
    ReqRank > 0,
    active_grant(PersonId, EntryId, GrantedLevel, allow),
    level_rank(GrantedLevel, GrantRank),
    GrantRank >= ReqRank,
    \+ explicitly_denied(PersonId, EntryId, RequestedLevel).

% Convenience predicates for the three distinct access levels
can_see_existence(PersonId, EntryId) :-
    can_access(PersonId, EntryId, existence).

can_see_summary(PersonId, EntryId) :-
    can_access(PersonId, EntryId, summary).

can_see_full(PersonId, EntryId) :-
    can_access(PersonId, EntryId, full).

% Highest effective access level for a person on an entry
effective_access(PersonId, EntryId, full) :-
    can_see_full(PersonId, EntryId), !.
effective_access(PersonId, EntryId, summary) :-
    can_see_summary(PersonId, EntryId), !.
effective_access(PersonId, EntryId, existence) :-
    can_see_existence(PersonId, EntryId), !.
effective_access(_PersonId, _EntryId, none).

% View projection enforcing what data is actually returned
view_entry(PersonId, EntryId, none) :-
    effective_access(PersonId, EntryId, none), !.
view_entry(PersonId, EntryId, existence(EntryId)) :-
    effective_access(PersonId, EntryId, existence), !.
view_entry(PersonId, EntryId, summary(EntryId, Title, Summary)) :-
    effective_access(PersonId, EntryId, summary),
    entry(EntryId, Title, Summary, _FullText, _Sensitivity), !.
view_entry(PersonId, EntryId, full(EntryId, Title, Summary, FullText)) :-
    effective_access(PersonId, EntryId, full),
    entry(EntryId, Title, Summary, FullText, _Sensitivity), !.