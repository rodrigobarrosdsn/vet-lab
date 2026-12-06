# staff-rbac proofs

**HEAD**: 90e459c
**Tree**: clean
**Shell**: /bin/sh
**Result**: 27 pass, 0 fail

| Check | Proof | Result |
| --- | --- | --- |
| C1 | `run api / test_login_returns_jwt_when_credentials_valid PASSED` | pass |
| C2 | `run api / test_login_returns_401_when_password_wrong PASSED` | pass |
| C3 | `run api / test_login_returns_401_when_user_inactive PASSED` | pass |
| C4 | `run api / test_staff_password_is_hashed_when_activated PASSED` | pass |
| C5 | `run api / test_me_returns_profile_when_bearer_valid PASSED` | pass |
| C6 | `run api / test_create_group_when_admin PASSED` | pass |
| C7 | `run api / test_create_group_returns_400_when_permission_unknown PASSED` | pass |
| C8 | `run api / test_create_group_returns_403_when_missing_scope PASSED` | pass |
| C9 | `run api / test_permissions_catalog_is_read_only PASSED` | pass |
| C10 | `run api / test_staff_login_scopes_match_group_when_assigned PASSED` | pass |
| C11 | `run api / test_create_staff_returns_404_when_group_other_tenant PASSED` | pass |
| C12 | `run api / test_groups_list_returns_401_when_no_token PASSED` | pass |
| C13 | `run api / test_groups_list_excludes_other_tenant PASSED` | pass |
| C14 | `run api / test_seed_groups_exist_when_db_fresh PASSED` | pass |
| C15 | `run api / test_forgot_password_same_response_when_email_unknown PASSED` | pass |
| C16 | `run api / test_reset_password_updates_hash_when_token_valid PASSED` | pass |
| C17 | `run api / test_login_requires_mfa_after_reset_when_enrolled PASSED` | pass |
| C18 | `run api / test_activate_sets_password_and_active_when_token_valid PASSED` | pass |
| C19 | `run api / test_login_returns_mfa_token_when_mfa_enabled PASSED` | pass |
| C20 | `run api / test_mfa_challenge_returns_access_token_when_code_valid PASSED` | pass |
| C21 | `run api / test_admin_clear_mfa_allows_password_login PASSED` | pass |
| C22 | `run api / test_strip_last_admin_returns_409 PASSED` | pass |
| C23 | `run api / test_delete_group_returns_409_when_members_exist PASSED` | pass |
| C24 | `walk - /login shows tenant slug, email, password fields` | pass (Walked) |
| C25 | `walk - docker-compose.yml defines mailpit; README or .env.example mentions SMTP to Mailpit` | pass (Walked) |
| Build | `ruff check main tests` | pass |
| Build | `ruff format --check main tests` | pass |

## Output

`Run api` - exit 0

```
tests/test_auth_crypto.py::test_decode_token_raises_when_signed_with_other_secret PASSED [ 91%]
tests/test_auth_crypto.py::test_opaque_token_stores_only_hash_when_created PASSED [ 93%]
tests/test_auth_crypto.py::test_send_mail_delivers_via_smtp_settings_when_server_up PASSED [ 94%]
tests/test_auth_crypto.py::test_send_activation_email_links_activate_page_when_sent PASSED [ 95%]
tests/test_auth_crypto.py::test_send_mail_returns_false_when_smtp_down PASSED [ 97%]
tests/test_appointments.py::test_create_appointment_when_range_inverted PASSED [ 98%]
tests/test_health.py::test_health_when_database_up PASSED                [100%]

=============================== warnings summary ===============================
../usr/local/lib/python3.12/site-packages/starlette/testclient.py:40
  /usr/local/lib/python3.12/site-packages/starlette/testclient.py:40: DeprecationWarning: The anyio.abc.BlockingPortal alias is deprecated, use anyio.from_thread.BlockingPortal instead.
    _PortalFactoryType = typing.Callable[[], typing.ContextManager[anyio.abc.BlockingPortal]]

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
======================== 73 passed, 1 warning in 15.08s ========================
```
