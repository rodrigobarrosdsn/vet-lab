-- CRM origins and the tutor archive flag. Agenda tables are unchanged.
-- Fresh volumes run this from docker-entrypoint-initdb.d after 007.

begin;

create table origins (
    id bigint generated always as identity primary key,
    tenant_id bigint not null references tenants (id),
    name text not null
);

create unique index origins_tenant_lower_name_idx
    on origins (tenant_id, lower(name));

insert into origins (tenant_id, name)
select tenants.id, seed.name
from tenants
cross join (
    values
        ('Facebook'),
        ('storefront'),
        ('Google'),
        ('friend referral'),
        ('vet referral'),
        ('Instagram'),
        ('flyer'),
        ('radio'),
        ('magazine')
) as seed (name)
where tenants.slug = 'megavet';

alter table tutors add column origin_id bigint references origins (id);
alter table tutors add column is_archived boolean not null default false;

commit;
