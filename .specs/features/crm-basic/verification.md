# CRM basic verification

**Verdict**: PASS
**Proofs**: `proofs.md` at c05165d
**Verifier**: independent sub-agent (author != verifier)

## Checks

| Check | Test | Holds |
| --- | --- | --- |
| C1 | `tests/test_crm.py` `test_list_lifecycle_labels_returns_observed_set_when_read_scope` | yes |
| C2 | `tests/test_crm.py` `test_list_clients_returns_recent_visit_when_lifecycle_is_under_one_month` | yes |
| C3 | `tests/test_crm.py` `test_list_clients_returns_visit_when_lifecycle_is_one_to_three_months` | yes |
| C4 | `tests/test_crm.py` `test_list_clients_returns_visit_when_lifecycle_is_three_to_six_months` | yes |
| C5 | `tests/test_crm.py` `test_list_clients_returns_visit_when_lifecycle_is_six_months_to_one_year` | yes |
| C6 | `tests/test_crm.py` `test_list_clients_returns_visit_when_lifecycle_is_one_to_two_years` | yes |
| C7 | `tests/test_crm.py` `test_list_clients_returns_visit_when_lifecycle_is_two_to_three_years` | yes |
| C8 | `tests/test_crm.py` `test_list_clients_returns_visit_when_lifecycle_is_three_to_five_years` | yes |
| C9 | `tests/test_crm.py` `test_list_clients_returns_visit_when_lifecycle_is_more_than_five_years` | yes |
| C10 | `tests/test_crm.py` `test_list_clients_returns_archived_when_lifecycle_is_archived` | yes |
| C11 | `tests/test_crm.py` `test_assign_origin_returns_422_when_crm_status_is_lead` | yes |
| C12 | `tests/test_crm.py` `test_list_clients_omits_client_when_no_completed_visit` | yes |
| C13 | `tests/test_crm.py` `test_list_clients_returns_401_when_no_token` | yes |
| C14 | `tests/test_crm.py` `test_list_clients_returns_403_when_missing_read_scope` | yes |
| C15 | `tests/test_crm.py` `test_list_clients_applies_lifecycle_in_api_when_query_sent` | yes |
| C16 | `tests/test_crm.py` `test_list_lifecycle_labels_includes_formula_less_labels_when_read_scope` | yes |
| C17 | `tests/test_crm.py` `test_assign_origin_returns_422_when_lifecycle_is_active` | yes |
| C18 | `tests/test_crm.py` `test_list_clients_returns_empty_when_formula_less_label_selected` | yes |
| C19 | `tests/test_crm.py` `test_list_origins_returns_seed_names_when_megavet` | yes |
| C20 | `tests/test_crm.py` `test_create_origin_is_offered_when_name_is_new` | yes |
| C21 | `tests/test_crm.py` `test_create_origin_returns_422_when_name_blank` | yes |
| C22 | `tests/test_crm.py` `test_create_origin_returns_409_when_name_case_differs` | yes |
| C23 | `tests/test_crm.py` `test_rename_origin_shows_new_name_when_client_uses_it` | yes |
| C24 | `tests/test_crm.py` `test_delete_origin_returns_409_when_client_uses_it` | yes |
| C25 | `tests/test_crm.py` `test_create_origin_returns_201_when_name_is_outside_ad008_list` | yes |
| C26 | `tests/test_crm.py` `test_create_origin_returns_403_when_missing_manage_scope` | yes |
| C27 | `tests/test_crm.py` `test_list_clients_places_exact_month_when_visit_is_one_calendar_month_ago` | yes |
| C28 | `tests/test_crm.py` `test_list_clients_omits_archived_when_lifecycle_is_under_one_month` | yes |
| C29 | `tests/test_crm.py` `test_list_clients_returns_intersection_when_origin_and_lifecycle_set` | yes |

## Findings

| Finding | Evidence | Fix | Closed |
| --- | --- | --- | --- |
| 1 to 3 months test does not sit on either edge | `tests/test_crm.py` `test_list_clients_returns_visit_when_lifecycle_is_one_to_three_months` uses a visit two months before the frozen today | place one visit on each edge of that band | check_commit: OK

After the last commit of `access-profiles` the feature is not done: run check_proofs.py access-profiles, then dispatch the Verifier, and the screens sub-agent when a criterion cites a capture. `access-profiles` is done when validate_verification.py access-profiles exits 0.

After the last commit of `institutional-site` the feature is not done: run check_proofs.py institutional-site, then dispatch the Verifier, and the screens sub-agent when a criterion cites a capture. `institutional-site` is done when validate_verification.py institutional-site exits 0.
[docs/spec-shipped ab8e374] test(crm): lock lifecycle edges the loose filters skipped
 1 file changed, 70 insertions(+), 25 deletions(-)
ab8e3745c1fb8d2a34d796e737d2db091436cafd C3 |
| No completed visit is checked in one band | `tests/test_crm.py` `test_list_clients_omits_client_when_no_completed_visit` queries only returned less than 1 month | query every ranged band | check_commit: OK

After the last commit of `access-profiles` the feature is not done: run check_proofs.py access-profiles, then dispatch the Verifier, and the screens sub-agent when a criterion cites a capture. `access-profiles` is done when validate_verification.py access-profiles exits 0.

After the last commit of `institutional-site` the feature is not done: run check_proofs.py institutional-site, then dispatch the Verifier, and the screens sub-agent when a criterion cites a capture. `institutional-site` is done when validate_verification.py institutional-site exits 0.
[docs/spec-shipped ab8e374] test(crm): lock lifecycle edges the loose filters skipped
 1 file changed, 70 insertions(+), 25 deletions(-)
ab8e3745c1fb8d2a34d796e737d2db091436cafd C12 |
| Formula-less labels are checked for one of three | `tests/test_crm.py` `test_list_clients_returns_empty_when_formula_less_label_selected` queries only active clients | query needs attention and abandoned as well | check_commit: OK

After the last commit of `access-profiles` the feature is not done: run check_proofs.py access-profiles, then dispatch the Verifier, and the screens sub-agent when a criterion cites a capture. `access-profiles` is done when validate_verification.py access-profiles exits 0.

After the last commit of `institutional-site` the feature is not done: run check_proofs.py institutional-site, then dispatch the Verifier, and the screens sub-agent when a criterion cites a capture. `institutional-site` is done when validate_verification.py institutional-site exits 0.
[docs/spec-shipped ab8e374] test(crm): lock lifecycle edges the loose filters skipped
 1 file changed, 70 insertions(+), 25 deletions(-)
ab8e3745c1fb8d2a34d796e737d2db091436cafd C18 |
| Origin plus lifecycle does not vary the lifecycle | `tests/test_crm.py` `test_list_clients_returns_intersection_when_origin_and_lifecycle_set` gives both clients a visit on 2026-06-01 | add a client who has the origin and a visit outside the band | check_commit: OK

After the last commit of `access-profiles` the feature is not done: run check_proofs.py access-profiles, then dispatch the Verifier, and the screens sub-agent when a criterion cites a capture. `access-profiles` is done when validate_verification.py access-profiles exits 0.

After the last commit of `institutional-site` the feature is not done: run check_proofs.py institutional-site, then dispatch the Verifier, and the screens sub-agent when a criterion cites a capture. `institutional-site` is done when validate_verification.py institutional-site exits 0.
[docs/spec-shipped ab8e374] test(crm): lock lifecycle edges the loose filters skipped
 1 file changed, 70 insertions(+), 25 deletions(-)
ab8e3745c1fb8d2a34d796e737d2db091436cafd C29 |

A visit exactly three calendar months before 2026-06-15 is asserted outside no return 1 to 3 months and inside 3 to 6 months. active clients, needs attention, and abandoned each return an empty page.
