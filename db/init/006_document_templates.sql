-- Document templates for the staff editor. Fresh volumes run this from
-- docker-entrypoint-initdb.d. An existing database needs this file applied once.

begin;

create table if not exists document_templates (
    id bigint generated always as identity primary key,
    tenant_id bigint not null references tenants (id),
    name text not null,
    kind text not null,
    shared boolean,
    controlled boolean,
    header_layout text not null,
    identification_layout text not null,
    body text not null default '',
    footer_layout text not null,
    status text not null default 'ativo',
    created_at timestamptz not null default now(),
    constraint document_templates_kind_check
        check (kind in ('documento', 'receita')),
    constraint document_templates_header_layout_check
        check (header_layout in ('logo_left', 'logo_narrow', 'logo_only', 'none')),
    constraint document_templates_identification_layout_check
        check (identification_layout in ('standard', 'with_contact', 'none')),
    constraint document_templates_footer_layout_check
        check (footer_layout in ('meta', 'none')),
    constraint document_templates_status_check
        check (status in ('ativo', 'inativo')),
    constraint document_templates_receita_fields_check
        check (
            (
                kind = 'documento'
                and shared is null
                and controlled is null
            )
            or (
                kind = 'receita'
                and shared is not null
                and controlled is not null
            )
        )
);

create index if not exists document_templates_tenant_id_idx
    on document_templates (tenant_id);

insert into permissions (name, description)
values ('document:manage', 'Create and update document templates')
on conflict (name) do nothing;

insert into group_permissions (group_id, permission_id)
select g.id, p.id
from groups g
join permissions p on p.name = 'document:manage'
where g.name = 'Admin'
on conflict do nothing;

commit;
