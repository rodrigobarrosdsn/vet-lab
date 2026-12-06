# Staff RBAC verification

**Verdict**: PASS
**Proofs**: `proofs.md` at 9a6b38d (27 pass, 0 fail)
**Verifier**: self-verified (degraded - no sub-agent): the executing agent ran under a no-sub-agent constraint, so author == verifier

## Checks

| Check | Test | Holds |
| --- | --- | --- |
| C1 | `tests/test_auth.py` `test_login_returns_jwt_when_credentials_valid` | yes - decodes the JWT and asserts sub, tenant_id and the exact Clinician scope set, 8h expiry |
| C2 | `tests/test_auth.py` `test_login_returns_401_when_password_wrong` | yes - wrong password and unknown email return the identical 401 body |
| C3 | `tests/test_auth.py` `test_login_returns_401_when_user_inactive` | yes - correct password on an inactive user returns 401 and no token |
| C4 | `tests/test_auth.py` `test_staff_password_is_hashed_when_activated` | yes - stored value is `$argon2id$`, does not contain the plaintext, and verifies |
| C5 | `tests/test_auth.py` `test_me_returns_profile_when_bearer_valid` | yes - `/v1/me` returns the caller's id, tenant, group and the token's scopes |
| C6 | `tests/test_rbac.py` `test_create_group_when_admin` | yes - 201, permissions persisted on the caller's tenant, group listed |
| C7 | `tests/test_rbac.py` `test_create_group_returns_400_when_permission_unknown` | yes - 400 and no group row written |
| C8 | `tests/test_rbac.py` `test_create_group_returns_403_when_missing_scope` | yes - Reception token gets 403 on create and update, no row written |
| C9 | `tests/test_rbac.py` `test_permissions_catalog_is_read_only` | yes - POST is 405 and the catalog count stays 12 |
| C10 | `tests/test_rbac.py` `test_staff_login_scopes_match_group_when_assigned` | yes - scopes equal the exact Reception set, then the exact Clinician set after reassignment |
| C11 | `tests/test_rbac.py` `test_create_staff_returns_404_when_group_other_tenant` | yes - 404 and no staff row written |
| C12 | `tests/test_rbac.py` `test_groups_list_returns_401_when_no_token` | yes - groups, staff and permissions lists all 401 without a token |
| C13 | `tests/test_rbac.py` `test_groups_list_excludes_other_tenant` | yes - lists are disjoint across tenants, cross-tenant GETs are 404 |
| C14 | `tests/test_rbac.py` `test_seed_groups_exist_when_db_fresh` | yes - exact permission sets for Admin (12), Reception (10), Clinician (5) |
| C15 | `tests/test_auth.py` `test_forgot_password_same_response_when_email_unknown` | yes - known, unknown and unknown-tenant answers are identical; only the known account gets mail |
| C16 | `tests/test_auth.py` `test_reset_password_updates_hash_when_token_valid` | yes - 204 with empty body (no auto-login), old password fails, new works, token single-use |
| C17 | `tests/test_auth.py` `test_login_requires_mfa_after_reset_when_enrolled` | yes - login after reset answers `mfa_required` and no access token |
| C18 | `tests/test_auth.py` `test_activate_sets_password_and_active_when_token_valid` | yes - user active, chosen password logs in, token reuse 400 |
| C19 | `tests/test_auth.py` `test_login_returns_mfa_token_when_mfa_enabled` | yes - no access token, and the mfa_token is refused (401) on protected routes |
| C20 | `tests/test_auth.py` `test_mfa_challenge_returns_access_token_when_code_valid` | yes - access JWT claims match the user and group scopes |
| C21 | `tests/test_auth.py` `test_admin_clear_mfa_allows_password_login` | yes - after clear, password login returns an access token and re-enroll starts |
| C22 | `tests/test_rbac.py` `test_strip_last_admin_returns_409` | yes - reassign, strip role:manage and deactivate are each 409, state unchanged |
| C23 | `tests/test_rbac.py` `test_delete_group_returns_409_when_members_exist` | yes - 409 with the group still present; an empty group deletes (204) |
| C24 | walk - `/login` HTML has `tenant_slug`, `email`, `password` inputs | yes - see `**Walked:**` in tasks.md |
| C25 | walk - `docker-compose.yml` `mailpit` service; `.env.example` SMTP to Mailpit | yes - see `**Walked:**` in tasks.md |

## Findings

None - probed at HEAD with requests against the running stack: password exactly 8 chars accepted on reset (7 is the tested rejection) and the browser schema enforces the same minimum; pagination `limit=0`, `limit=101`, `page=0` return 422 and `limit=100` returns 200; forgot-password rate limit holds when the email's case changes (key is lower-cased), and an upper-cased tenant slug matches no tenant so it sends nothing; a live password reset on an MFA-enrolled user still answered `mfa_required`.
