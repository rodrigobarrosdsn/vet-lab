-- In-place promotion of lab owners/pets to tenant-scoped tutors/pets.
-- Keeps pets.id so appointments.pet_id stays valid. Historical 001/002 are unchanged.

begin;

do $$
begin
    if not exists (select 1 from tenants where slug = 'megavet') then
        raise exception 'tenant slug megavet is missing; 004 must run first';
    end if;
end $$;

alter table owners rename to tutors;

alter table pets rename column owner_id to tutor_id;

-- Lab seed row only (002 inserts 'Test Owner' with phone NULL).
-- Not a product default for new tutors.
update tutors
set phone = '0000000000'
where name = 'Test Owner'
  and phone is null;

alter table tutors
    alter column phone set not null;

alter table tutors
    add column tenant_id bigint references tenants (id),
    add column email text,
    add column notes text,
    add column is_active boolean not null default true,
    add column created_at timestamptz not null default now();

update tutors
set tenant_id = (select id from tenants where slug = 'megavet')
where tenant_id is null;

alter table tutors
    alter column tenant_id set not null;

alter table pets
    add column tenant_id bigint references tenants (id),
    add column breed text,
    add column sex text,
    add column birthdate date,
    add column notes text,
    add column is_active boolean not null default true,
    add column created_at timestamptz not null default now();

update pets
set tenant_id = (select id from tenants where slug = 'megavet')
where tenant_id is null;

alter table pets
    alter column tenant_id set not null;

-- Seed species are dog and cat. Add the product check only when every row already fits.
do $$
begin
    if not exists (
        select 1 from pets where species not in ('dog', 'cat', 'other')
    ) then
        alter table pets
            add constraint pets_species_check
            check (species in ('dog', 'cat', 'other'));
    end if;
end $$;

alter table pets
    add constraint pets_sex_check
    check (sex is null or sex in ('male', 'female', 'unknown'));

create index tutors_tenant_id_name_idx on tutors (tenant_id, name);
create index tutors_tenant_id_phone_idx on tutors (tenant_id, phone);
create index pets_tenant_id_tutor_id_idx on pets (tenant_id, tutor_id);

do $$
begin
    if not exists (
        select 1
        from pg_constraint
        where conrelid = 'appointments'::regclass
          and confrelid = 'pets'::regclass
    ) then
        raise exception 'appointments no longer reference pets.id';
    end if;
end $$;

commit;
