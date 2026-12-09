# agenda proofs

**HEAD**: ce72994
**Tree**: clean
**Shell**: /bin/sh
**Result**: 44 pass, 0 fail

| Check | Proof | Result |
| --- | --- | --- |
| C1 | `run api / test_list_appointments_returns_day_week_and_month_when_read_scope PASSED` | pass |
| C2 | `run api / test_list_appointments_filters_set_when_upcoming_or_done PASSED` | pass |
| C3 | `run api / test_list_appointments_returns_same_ids_when_summary_or_full PASSED` | pass |
| C4 | `walk - /agenda with no rows shows Nenhum agendamento neste período.` | pass (Walked) |
| C5 | `walk - /agenda shows Carregando... before the list resolves` | pass (Walked) |
| C6 | `walk - failed /agenda load shows Não foi possível carregar a agenda. and Tentar de novo calls the list again` | pass (Walked) |
| C7 | `run api / test_list_appointments_returns_401_when_no_token PASSED` | pass |
| C8 | `run api / test_list_appointments_returns_403_when_missing_read_scope PASSED` | pass |
| C9 | `run api / test_create_appointment_returns_201_when_required_fields_present PASSED` | pass |
| C10 | `run api / test_create_appointment_returns_422_when_required_field_missing PASSED` | pass |
| C11 | `run api / test_create_appointment_returns_422_when_duration_out_of_bounds PASSED` | pass |
| C12 | `run api / test_create_appointment_returns_422_when_status_not_on_visit_type PASSED` | pass |
| C13 | `run api / test_create_appointment_returns_422_when_visit_type_has_no_status PASSED` | pass |
| C14 | `run api / test_create_appointment_stores_one_row_when_recurrence_off PASSED` | pass |
| C15 | `run api / test_create_appointment_stores_one_recurring_row_when_recurrence_on PASSED` | pass |
| C16 | `run api / test_create_appointment_resolves_one_client_when_name_or_chart_number PASSED` | pass |
| C17 | `run api / test_create_appointment_returns_422_when_client_match_is_not_one PASSED` | pass |
| C18 | `run api / test_create_appointment_returns_phone_breed_and_packages_when_client_resolved PASSED` | pass |
| C19 | `run api / test_create_appointment_returns_422_when_animal_not_linked PASSED` | pass |
| C20 | `run api / test_create_appointment_returns_422_when_professional_not_in_tenant PASSED` | pass |
| C21 | `run api / test_create_appointment_returns_403_when_missing_manage_scope PASSED` | pass |
| C22 | `run api / test_create_appointment_rejects_duration_in_api_when_browser_is_absent PASSED` | pass |
| C23 | `run api / test_create_visit_type_returns_201_when_name_present PASSED` | pass |
| C24 | `run api / test_create_visit_type_returns_422_when_name_blank PASSED` | pass |
| C25 | `run api / test_create_visit_type_stores_row_when_name_is_return PASSED` | pass |
| C26 | `run api / test_create_visit_type_stores_row_when_name_is_outside_observed_list PASSED` | pass |
| C27 | `run api / test_create_visit_type_returns_422_when_area_unknown PASSED` | pass |
| C28 | `run api / test_create_visit_type_stores_flow_when_value_is_free_text PASSED` | pass |
| C29 | `run api / test_create_agenda_settings_returns_201_when_description_present PASSED` | pass |
| C30 | `run api / test_create_agenda_settings_returns_422_when_description_blank PASSED` | pass |
| C31 | `run api / test_create_agenda_settings_returns_422_when_day_end_before_start PASSED` | pass |
| C32 | `run api / test_get_shift_scale_returns_month_when_read_scope PASSED` | pass |
| C33 | `run api / test_confirm_shift_scale_stores_month_when_manage_scope PASSED` | pass |
| C34 | `run api / test_get_shift_scale_omits_detail_fields_when_month_loaded PASSED` | pass |
| C35 | `run api / test_update_appointment_returns_422_when_required_field_missing PASSED` | pass |
| C36 | `run api / test_delete_appointment_hides_row_from_views_when_manage_scope PASSED` | pass |
| C37 | `run api / test_get_appointment_returns_404_when_other_tenant_or_missing PASSED` | pass |
| C38 | `run api / test_update_appointment_keeps_second_write_when_two_saves PASSED` | pass |
| C39 | `run api / test_list_appointments_returns_422_when_limit_above_100 PASSED` | pass |
| C40 | `run api / test_create_appointment_returns_201_when_active_packages_empty PASSED` | pass |
| C41 | `node --experimental-strip-types --test "web/app/(app)/agenda/professional-options.test.ts"` | pass |
| Build | `ruff check main tests` | pass |
| Build | `ruff format --check main tests` | pass |
| Build | `npm --prefix web run lint` | pass |

## Output

`Run api` - exit 0

```
tests/test_agenda.py::test_create_agenda_settings_returns_201_when_description_present PASSED [ 84%]
tests/test_agenda.py::test_create_agenda_settings_returns_422_when_description_blank PASSED [ 86%]
tests/test_agenda.py::test_create_agenda_settings_returns_422_when_day_end_before_start PASSED [ 89%]
tests/test_agenda.py::test_get_shift_scale_returns_month_when_read_scope PASSED [ 92%]
tests/test_agenda.py::test_confirm_shift_scale_stores_month_when_manage_scope PASSED [ 94%]
tests/test_agenda.py::test_get_shift_scale_omits_detail_fields_when_month_loaded PASSED [ 97%]
tests/test_appointments.py::test_create_appointment_when_range_inverted PASSED [100%]

=============================== warnings summary ===============================
../usr/local/lib/python3.12/site-packages/starlette/testclient.py:40
  /usr/local/lib/python3.12/site-packages/starlette/testclient.py:40: DeprecationWarning: The anyio.abc.BlockingPortal alias is deprecated, use anyio.from_thread.BlockingPortal instead.
    _PortalFactoryType = typing.Callable[[], typing.ContextManager[anyio.abc.BlockingPortal]]

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
======================== 38 passed, 1 warning in 10.06s ========================
```

`node --experimental-strip-types --test "web/app/(app)/agenda/professional-options.test.ts"` - exit 0

```
  ---
  duration_ms: 1.812552
  type: 'suite'
  ...
1..1
# tests 2
# suites 1
# pass 2
# fail 0
# cancelled 0
# skipped 0
# todo 0
# duration_ms 136.170761
(node:205825) ExperimentalWarning: Type Stripping is an experimental feature and might change at any time
(Use `node --trace-warnings ...` to show where the warning was created)
```
