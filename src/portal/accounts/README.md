# Accounts

Members, their display names and member ids, platform roles, and investor verification.

Terms: member, display name, member id, platform role, investor verification.

Public interface, imported from `portal.accounts`; each operation is one transaction and takes the
identity provider's subject:

- `ensure_profile(subject)` returns the member's `Profile`, creating it the first time.
- `read_member(subject)` returns the member's `Profile`, or raises `MemberNotFoundError`.

A `Profile` gives `member_id`, `display_name` (`None` until set) and `complete`. Every error is an
`AccountsError`: `MemberNotFoundError`, `MemberIdExhaustedError` and `ProfileStoreError`.

Events: see [docs/bc-map.md](../../../docs/bc-map.md).
