# crm-basic proofs

**HEAD**: 868d638
**Tree**: dirty - .cursor/mcp.json, uv.lock
**Shell**: /bin/sh
**Result**: 32 pass, 0 fail

| Check | Proof | Result |
| --- | --- | --- |
| C1 | `run api / test_list_lifecycle_labels_returns_observed_set_when_read_scope PASSED` | pass |
| C2 | `run api / test_list_clients_returns_recent_visit_when_lifecycle_is_under_one_month PASSED` | pass |
| C3 | `run api / test_list_clients_returns_visit_when_lifecycle_is_one_to_three_months PASSED` | pass |
| C4 | `run api / test_list_clients_returns_visit_when_lifecycle_is_three_to_six_months PASSED` | pass |
| C5 | `run api / test_list_clients_returns_visit_when_lifecycle_is_six_months_to_one_year PASSED` | pass |
| C6 | `run api / test_list_clients_returns_visit_when_lifecycle_is_one_to_two_years PASSED` | pass |
| C7 | `run api / test_list_clients_returns_visit_when_lifecycle_is_two_to_three_years PASSED` | pass |
| C8 | `run api / test_list_clients_returns_visit_when_lifecycle_is_three_to_five_years PASSED` | pass |
| C9 | `run api / test_list_clients_returns_visit_when_lifecycle_is_more_than_five_years PASSED` | pass |
| C10 | `run api / test_list_clients_returns_archived_when_lifecycle_is_archived PASSED` | pass |
| C11 | `run api / test_assign_origin_returns_422_when_crm_status_is_lead PASSED` | pass |
| C12 | `run api / test_list_clients_omits_client_when_no_completed_visit PASSED` | pass |
| C13 | `run api / test_list_clients_returns_401_when_no_token PASSED` | pass |
| C14 | `run api / test_list_clients_returns_403_when_missing_read_scope PASSED` | pass |
| C15 | `run api / test_list_clients_applies_lifecycle_in_api_when_query_sent PASSED` | pass |
| C16 | `run api / test_list_lifecycle_labels_includes_formula_less_labels_when_read_scope PASSED` | pass |
| C17 | `run api / test_assign_origin_returns_422_when_lifecycle_is_active PASSED` | pass |
| C18 | `run api / test_list_clients_returns_empty_when_formula_less_label_selected PASSED` | pass |
| C19 | `run api / test_list_origins_returns_seed_names_when_megavet PASSED` | pass |
| C20 | `run api / test_create_origin_is_offered_when_name_is_new PASSED` | pass |
| C21 | `run api / test_create_origin_returns_422_when_name_blank PASSED` | pass |
| C22 | `run api / test_create_origin_returns_409_when_name_case_differs PASSED` | pass |
| C23 | `run api / test_rename_origin_shows_new_name_when_client_uses_it PASSED` | pass |
| C24 | `run api / test_delete_origin_returns_409_when_client_uses_it PASSED` | pass |
| C25 | `run api / test_create_origin_returns_201_when_name_is_outside_ad008_list PASSED` | pass |
| C26 | `run api / test_create_origin_returns_403_when_missing_manage_scope PASSED` | pass |
| C27 | `run api / test_list_clients_places_exact_month_when_visit_is_one_calendar_month_ago PASSED` | pass |
| C28 | `run api / test_list_clients_omits_archived_when_lifecycle_is_under_one_month PASSED` | pass |
| C29 | `run api / test_list_clients_returns_intersection_when_origin_and_lifecycle_set PASSED` | pass |
| Build | `ruff check main tests` | pass |
| Build | `ruff format --check main tests` | pass |
| Build | `npm --prefix web run lint` | pass |

## Output

`Run api` - exit 0

```
tests/test_crm.py::test_list_clients_omits_archived_when_lifecycle_is_under_one_month PASSED [ 81%]
tests/test_crm.py::test_list_clients_omits_client_when_no_completed_visit PASSED [ 84%]
tests/test_crm.py::test_list_clients_returns_401_when_no_token PASSED    [ 87%]
tests/test_crm.py::test_list_clients_returns_403_when_missing_read_scope PASSED [ 90%]
tests/test_crm.py::test_list_clients_applies_lifecycle_in_api_when_query_sent PASSED [ 93%]
tests/test_crm.py::test_list_clients_returns_empty_when_formula_less_label_selected PASSED [ 96%]
tests/test_crm.py::test_list_clients_returns_intersection_when_origin_and_lifecycle_set PASSED [100%]

=============================== warnings summary ===============================
../usr/local/lib/python3.12/site-packages/starlette/testclient.py:40
  /usr/local/lib/python3.12/site-packages/starlette/testclient.py:40: DeprecationWarning: The anyio.abc.BlockingPortal alias is deprecated, use anyio.from_thread.BlockingPortal instead.
    _PortalFactoryType = typing.Callable[[], typing.ContextManager[anyio.abc.BlockingPortal]]

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
======================== 33 passed, 1 warning in 6.77s =========================
```
