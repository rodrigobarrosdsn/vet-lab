# Tutors & pets verification

**Verdict**: PASS
**Proofs**: `proofs.md` at 819aff9
**Verifier**: independent sub-agent (author != verifier)

## Checks

| Check | Test | Holds |
| --- | --- | --- |
| C1 | `tests/test_tutors.py` `test_create_tutor_returns_201_when_manage_scope` | yes - 201, stripped name and phone, `is_active` true, `tenant_id` from the caller |
| C2 | `tests/test_tutors.py` `test_create_tutor_returns_422_when_name_or_phone_blank` | yes - blank name or phone on create and update is 400/422, and the stored tutor and active count stay put |
| C3 | `tests/test_tutors.py` `test_list_tutors_returns_only_caller_tenant` | yes - envelope keys, count equals active rows in the caller tenant, the other tenant's id is absent |
| C4 | `tests/test_tutors.py` `test_get_tutor_returns_200_when_in_tenant` | yes - 200 with the same id, name, and phone |
| C5 | `tests/test_tutors.py` `test_get_tutor_returns_404_when_other_tenant` | yes - a foreign id and an unknown id are both 404 |
| C6 | `tests/test_tutors.py` `test_update_tutor_persists_when_manage_scope` | yes - response and stored row match the patched fields, tenant unchanged |
| C7 | `tests/test_tutors.py` `test_list_tutors_returns_403_when_missing_read_scope` | yes - list and get are 403 without `tutor:read` |
| C8 | `tests/test_tutors.py` `test_create_tutor_returns_403_when_missing_manage_scope` | yes - create and update are 403 and the name is unchanged |
| C9 | `tests/test_tutors.py` `test_list_tutors_returns_401_when_no_token` | yes - list, create, get, and update are 401; delete, activate, and a bad token were probed and are 401 too |
| C10 | `tests/test_tutors.py` `test_tutor_response_excludes_crm_fields` | yes - create with status/origin is rejected and not stored; the body has no status, origin, or tenant_id. PATCH of those fields is 422 |
| C11 | `tests/test_pets.py` `test_create_pet_returns_201_when_manage_scope` | yes - 201, stripped name, species, tutor_id, and the tutor's tenant |
| C12 | `tests/test_pets.py` `test_create_pet_returns_404_when_tutor_other_tenant` | yes - foreign and unknown tutor_id are 404 and no pet row is written |
| C13 | `tests/test_pets.py` `test_create_pet_returns_422_when_species_invalid` | yes - species `bird` is 422, a blank name is 400/422, and no pet row is written. A blank name on update and species `DOG` are 422 |
| C14 | `tests/test_pets.py` `test_list_pets_returns_only_tutor_pets_in_tenant` | yes - count 2, only that tutor's ids, sibling and foreign pets excluded, foreign tutor_id lists empty |
| C15 | `tests/test_pets.py` `test_get_pet_returns_200_when_in_tenant` | yes - 200 with that id and tutor_id |
| C16 | `tests/test_pets.py` `test_get_pet_returns_404_when_other_tenant` | yes - foreign and unknown pet ids are 404 |
| C17 | `tests/test_pets.py` `test_update_pet_persists_when_manage_scope` | yes - response and stored row match; tutor_id and tenant stay |
| C18 | `tests/test_pets.py` `test_create_pet_returns_403_when_missing_manage_scope` | yes - create and update are 403 and write nothing. List and get without `pet:read` are 403 in `test_list_pets_returns_403_when_missing_read_scope` in the same run |
| C19 | `tests/test_pets.py` `test_create_pet_returns_400_when_tutor_id_missing` | yes - omitted tutor_id is 400 and no pet is stored. Spec allows 400 for missing; JSON null is the same 400 |
| C20 | `tests/test_tutors.py` `test_list_tutors_filters_by_q_on_name_or_phone` | yes - `q=%` does not return a tutor whose name and phone have no `%`, a name containing `%` matches, and a middle substring matches |
| C21 | `tests/test_tutors.py` `test_list_tutors_ignores_empty_q` | yes - omitted `q` and `q=` share the count and the same ids |
| C22 | `tests/test_tutors.py` `test_list_tutors_filters_by_q_on_name_or_phone` | yes - the filtered page is the API response |
| C23 | walk - `/tutors` shows search control and tutor rows from API | yes - Reception saw "Buscar por nome ou telefone", tutor rows, and a phone search that left only Ana Walk |
| C24 | walk - Reception creates tutor on `/tutors` and sees it in list | yes - submitting Ana Walk / 11988887777 put that row in the list. The edit form was not submitted; PATCH is C6 |
| C25 | walk - `/tutors/{id}` lists pets and create pet form when manage | yes - empty copy, Novo pet, then Bidu, Cão, Ativo, and Editar |
| C26 | walk - Clinician `/tutors` has no create/edit tutor controls | yes - Clinician saw the search and Ana Walk, and no Novo tutor, Cadastrar, or Editar. Sign-in drops the previous session's scopes, so Reception controls do not stick |
| C27 | walk - Clinician tutor detail has no create/edit pet controls | yes - Clinician saw Ana Walk and Bidu, and no Novo pet or Editar |
| C28 | walk - `/tutors` without session redirects to `/login` | yes - no session on `/tutors` redirected to `/login`. The same layout wraps tutor detail |
| C29 | walk - `/tutors` with no matches shows empty copy | yes - `zzz-sem-tutor-walk` showed "Nenhum tutor encontrado." and no table |
| C30 | walk - failed tutor create shows error toast or inline error | yes - an empty submit showed "Este campo é obrigatório." on Nome and Telefone, the form stayed, and the next submit created the tutor |
| C31 | `tests/test_tutors.py` `test_deactivate_tutor_sets_inactive_when_manage_scope` | yes - 200 body with `is_active` false, row kept, get still returns it, reader 403, other tenant 404 |
| C32 | `tests/test_pets.py` `test_deactivate_pet_sets_inactive_when_manage_scope` | yes - 200 body with `is_active` false, row kept, default list hides it |
| C33 | `tests/test_tutors.py` `test_list_tutors_excludes_inactive_by_default` | yes - default tutor search count is 0 and `include_inactive` returns that row. Pet default list count 0 is in the pet deactivate test. The active-only count matches the default list |
| C34 | `tests/test_tutors.py` `test_reactivate_tutor_sets_active_when_manage_scope` | yes - 200 `is_active` true and the tutor is listed again; reader 403. Pet reactivate is `test_reactivate_pet_sets_active_when_manage_scope` in the same run |
| C35 | `tests/test_tutors.py` `test_delete_tutor_soft_deactivates_not_hard_delete` | yes - DELETE returns the row with `is_active` false and the tutor count is unchanged. Pet DELETE keeps the row in the pet deactivate test |
| C36 | `tests/test_pets.py` `test_create_pet_returns_409_when_tutor_inactive` | yes - 409 and no pet row |
| C37 | `tests/test_tutors.py` `test_create_tutor_allows_duplicate_phone_in_tenant` | yes - two 201s, same phone, search count 2 with both ids |

## Findings

| Finding | Evidence | Fix | Closed |
| --- | --- | --- | --- |
| Tutor `q` is not a literal contains | `GET /v1/tutors/?q=%` returned count 233, the same as the unfiltered active page. `main/routes/tutors.py` wraps `q` as `f"%{q}%"` for `ilike`, so `%` and `_` are pattern metacharacters. A middle substring (`beatriz` inside the name, digits inside the phone) does match. C20 stays green because its name query is a prefix and its phone query is the whole number. | Escape `%` and `_` in `q` before wrapping the pattern, and assert a middle substring still matches and that `q=%` does not return the whole page. | cf0bc9baf61e406a39debe9d464637c1148800d2 C20 |
