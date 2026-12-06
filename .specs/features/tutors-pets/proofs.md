# tutors-pets proofs

**HEAD**: 6f81e70
**Tree**: dirty - .gitignore, .cursor/mcp.json, k8s/, scripts/oci_launch_retry.py, uv.lock
**Shell**: /bin/sh
**Result**: 40 pass, 0 fail

| Check | Proof | Result |
| --- | --- | --- |
| C1 | `run api / test_create_tutor_returns_201_when_manage_scope PASSED` | pass |
| C2 | `run api / test_create_tutor_returns_422_when_name_or_phone_blank PASSED` | pass |
| C3 | `run api / test_list_tutors_returns_only_caller_tenant PASSED` | pass |
| C4 | `run api / test_get_tutor_returns_200_when_in_tenant PASSED` | pass |
| C5 | `run api / test_get_tutor_returns_404_when_other_tenant PASSED` | pass |
| C6 | `run api / test_update_tutor_persists_when_manage_scope PASSED` | pass |
| C7 | `run api / test_list_tutors_returns_403_when_missing_read_scope PASSED` | pass |
| C8 | `run api / test_create_tutor_returns_403_when_missing_manage_scope PASSED` | pass |
| C9 | `run api / test_list_tutors_returns_401_when_no_token PASSED` | pass |
| C10 | `run api / test_tutor_response_excludes_crm_fields PASSED` | pass |
| C11 | `run api / test_create_pet_returns_201_when_manage_scope PASSED` | pass |
| C12 | `run api / test_create_pet_returns_404_when_tutor_other_tenant PASSED` | pass |
| C13 | `run api / test_create_pet_returns_422_when_species_invalid PASSED` | pass |
| C14 | `run api / test_list_pets_returns_only_tutor_pets_in_tenant PASSED` | pass |
| C15 | `run api / test_get_pet_returns_200_when_in_tenant PASSED` | pass |
| C16 | `run api / test_get_pet_returns_404_when_other_tenant PASSED` | pass |
| C17 | `run api / test_update_pet_persists_when_manage_scope PASSED` | pass |
| C18 | `run api / test_create_pet_returns_403_when_missing_manage_scope PASSED` | pass |
| C19 | `run api / test_create_pet_returns_400_when_tutor_id_missing PASSED` | pass |
| C20 | `run api / test_list_tutors_filters_by_q_on_name_or_phone PASSED` | pass |
| C21 | `run api / test_list_tutors_ignores_empty_q PASSED` | pass |
| C22 | `run api / test_list_tutors_filters_by_q_on_name_or_phone PASSED` | pass |
| C23 | `walk - /tutors shows search control and tutor rows from API` | pass (Walked) |
| C24 | `walk - Reception creates tutor on /tutors and sees it in list` | pass (Walked) |
| C25 | `walk - /tutors/{id} lists pets and create pet form when manage` | pass (Walked) |
| C26 | `walk - Clinician /tutors has no create/edit tutor controls` | pass (Walked) |
| C27 | `walk - Clinician tutor detail has no create/edit pet controls` | pass (Walked) |
| C28 | `walk - /tutors without session redirects to /login` | pass (Walked) |
| C29 | `walk - /tutors with no matches shows empty copy` | pass (Walked) |
| C30 | `walk - failed tutor create shows error toast or inline error` | pass (Walked) |
| C31 | `run api / test_deactivate_tutor_sets_inactive_when_manage_scope PASSED` | pass |
| C32 | `run api / test_deactivate_pet_sets_inactive_when_manage_scope PASSED` | pass |
| C33 | `run api / test_list_tutors_excludes_inactive_by_default PASSED` | pass |
| C34 | `run api / test_reactivate_tutor_sets_active_when_manage_scope PASSED` | pass |
| C35 | `run api / test_delete_tutor_soft_deactivates_not_hard_delete PASSED` | pass |
| C36 | `run api / test_create_pet_returns_409_when_tutor_inactive PASSED` | pass |
| C37 | `run api / test_create_tutor_allows_duplicate_phone_in_tenant PASSED` | pass |
| Build | `ruff check main tests` | pass |
| Build | `ruff format --check main tests` | pass |
| Build | `npm --prefix web run lint` | pass |

## Output

`Run api` - exit 0

```
tests/test_pets.py::test_update_pet_persists_when_manage_scope PASSED    [ 80%]
tests/test_pets.py::test_create_pet_returns_403_when_missing_manage_scope PASSED [ 83%]
tests/test_pets.py::test_list_pets_returns_403_when_missing_read_scope PASSED [ 86%]
tests/test_pets.py::test_create_pet_returns_400_when_tutor_id_missing PASSED [ 90%]
tests/test_pets.py::test_create_pet_returns_409_when_tutor_inactive PASSED [ 93%]
tests/test_pets.py::test_deactivate_pet_sets_inactive_when_manage_scope PASSED [ 96%]
tests/test_pets.py::test_reactivate_pet_sets_active_when_manage_scope PASSED [100%]

=============================== warnings summary ===============================
../usr/local/lib/python3.12/site-packages/starlette/testclient.py:40
  /usr/local/lib/python3.12/site-packages/starlette/testclient.py:40: DeprecationWarning: The anyio.abc.BlockingPortal alias is deprecated, use anyio.from_thread.BlockingPortal instead.
    _PortalFactoryType = typing.Callable[[], typing.ContextManager[anyio.abc.BlockingPortal]]

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
======================== 30 passed, 1 warning in 5.27s =========================
```
