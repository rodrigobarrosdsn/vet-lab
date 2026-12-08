# Agenda verification

**Verdict**: PASS
**Proofs**: `proofs.md` at c05165d
**Verifier**: independent sub-agent (author != verifier)

## Checks

| Check | Test | Holds |
| --- | --- | --- |
| C1 | `tests/test_agenda.py` `test_list_appointments_returns_day_week_and_month_when_read_scope` | yes |
| C2 | `tests/test_agenda.py` `test_list_appointments_filters_set_when_upcoming_or_done` | yes |
| C3 | `tests/test_agenda.py` `test_list_appointments_returns_same_ids_when_summary_or_full` | yes |
| C4 | walk `/agenda` empty copy `Nenhum agendamento neste período.` | yes |
| C5 | walk `/agenda` loading copy `Carregando...` | yes |
| C6 | walk `/agenda` error copy and `agenda.refetch` | yes |
| C7 | `tests/test_agenda.py` `test_list_appointments_returns_401_when_no_token` | yes |
| C8 | `tests/test_agenda.py` `test_list_appointments_returns_403_when_missing_read_scope` | yes |
| C9 | `tests/test_agenda.py` `test_create_appointment_returns_201_when_required_fields_present` | yes |
| C10 | `tests/test_agenda.py` `test_create_appointment_returns_422_when_required_field_missing` | yes |
| C11 | `tests/test_agenda.py` `test_create_appointment_returns_422_when_duration_out_of_bounds` | yes |
| C12 | `tests/test_agenda.py` `test_create_appointment_returns_422_when_status_not_on_visit_type` | yes |
| C13 | `tests/test_agenda.py` `test_create_appointment_returns_422_when_visit_type_has_no_status` | yes |
| C14 | `tests/test_agenda.py` `test_create_appointment_stores_one_row_when_recurrence_off` | yes |
| C15 | `tests/test_agenda.py` `test_create_appointment_stores_one_recurring_row_when_recurrence_on` | yes |
| C16 | `tests/test_agenda.py` `test_create_appointment_resolves_one_client_when_name_or_chart_number` | yes |
| C17 | `tests/test_agenda.py` `test_create_appointment_returns_422_when_client_match_is_not_one` | yes |
| C18 | `tests/test_agenda.py` `test_create_appointment_returns_phone_breed_and_packages_when_client_resolved` | yes |
| C19 | `tests/test_agenda.py` `test_create_appointment_returns_422_when_animal_not_linked` | yes |
| C20 | `tests/test_agenda.py` `test_create_appointment_returns_422_when_professional_not_in_tenant` | yes |
| C21 | `tests/test_agenda.py` `test_create_appointment_returns_403_when_missing_manage_scope` | yes |
| C22 | `tests/test_agenda.py` `test_create_appointment_rejects_duration_in_api_when_browser_is_absent` | yes |
| C23 | `tests/test_agenda.py` `test_create_visit_type_returns_201_when_name_present` | yes |
| C24 | `tests/test_agenda.py` `test_create_visit_type_returns_422_when_name_blank` | yes |
| C25 | `tests/test_agenda.py` `test_create_visit_type_stores_row_when_name_is_return` | yes |
| C26 | `tests/test_agenda.py` `test_create_visit_type_stores_row_when_name_is_outside_observed_list` | yes |
| C27 | `tests/test_agenda.py` `test_create_visit_type_returns_422_when_area_unknown` | yes |
| C28 | `tests/test_agenda.py` `test_create_visit_type_stores_flow_when_value_is_free_text` | yes |
| C29 | `tests/test_agenda.py` `test_create_agenda_settings_returns_201_when_description_present` | yes |
| C30 | `tests/test_agenda.py` `test_create_agenda_settings_returns_422_when_description_blank` | yes |
| C31 | `tests/test_agenda.py` `test_create_agenda_settings_returns_422_when_day_end_before_start` | yes |
| C32 | `tests/test_agenda.py` `test_get_shift_scale_returns_month_when_read_scope` | yes |
| C33 | `tests/test_agenda.py` `test_confirm_shift_scale_stores_month_when_manage_scope` | yes |
| C34 | `tests/test_agenda.py` `test_get_shift_scale_omits_detail_fields_when_month_loaded` | yes |
| C35 | `tests/test_agenda.py` `test_update_appointment_returns_422_when_required_field_missing` | yes |
| C36 | `tests/test_agenda.py` `test_delete_appointment_hides_row_from_views_when_manage_scope` | yes |
| C37 | `tests/test_agenda.py` `test_get_appointment_returns_404_when_other_tenant_or_missing` | yes |
| C38 | `tests/test_agenda.py` `test_update_appointment_keeps_second_write_when_two_saves` | yes |
| C39 | `tests/test_agenda.py` `test_list_appointments_returns_422_when_limit_above_100` | yes |
| C40 | `tests/test_agenda.py` `test_create_appointment_returns_201_when_active_packages_empty` | yes |
| C41 | `web/app/(app)/agenda/professional-options.test.ts` `does not leave the selection empty when the appointment has a professional missing from the first staff page` | yes |

## Findings

| Finding | Evidence | Fix | Closed |
| --- | --- | --- | --- |
| Recurrence off does not assert a single row | `tests/test_agenda.py` `test_create_appointment_stores_one_row_when_recurrence_off` asserts `recurring is False` on the returned row and never reads the count | assert the tenant appointment count rises by one | check_commit: OK

After the last commit of `access-profiles` the feature is not done: run check_proofs.py access-profiles, then dispatch the Verifier, and the screens sub-agent when a criterion cites a capture. `access-profiles` is done when validate_verification.py access-profiles exits 0.

After the last commit of `institutional-site` the feature is not done: run check_proofs.py institutional-site, then dispatch the Verifier, and the screens sub-agent when a criterion cites a capture. `institutional-site` is done when validate_verification.py institutional-site exits 0.
[docs/spec-shipped 5a33e04] test(agenda): fail when recurrence off stores more than one row
 1 file changed, 21 insertions(+), 2 deletions(-)
5a33e041a5c3b6a644c68150f5b3ebfff18ab5b0 C14 |
| Saved professional has no check | `web/app/(app)/agenda/professional-options.test.ts` is outside `Run api`, so the pytest proofs stay green if that file is removed | add a check whose proof runs that test | check_commit: OK

After the last commit of `access-profiles` the feature is not done: run check_proofs.py access-profiles, then dispatch the Verifier, and the screens sub-agent when a criterion cites a capture. `access-profiles` is done when validate_verification.py access-profiles exits 0.

After the last commit of `institutional-site` the feature is not done: run check_proofs.py institutional-site, then dispatch the Verifier, and the screens sub-agent when a criterion cites a capture. `institutional-site` is done when validate_verification.py institutional-site exits 0.
[docs/spec-shipped 5612d31] test(agenda): run the saved-professional check from the proofs
 1 file changed, 3 insertions(+)
5612d3161b1a29acac224cd180b82b39c3b2b320 C41 |

Duration 5 and 720 are accepted and 716 is rejected in `test_create_appointment_returns_422_when_duration_out_of_bounds`. A settings day with equal start and end was probed and is not asserted. The walk on 2026-12-08 already recorded Test Staff on `/agenda/1`.
