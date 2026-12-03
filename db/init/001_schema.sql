create table vets (
    id bigint generated always as identity primary key,
    name text not null
);

create table owners (
    id bigint generated always as identity primary key,
    name text not null,
    phone text
);

create table pets (
    id bigint generated always as identity primary key,
    owner_id bigint not null references owners (id),
    name text not null,
    species text not null
);

create table appointments (
    id bigint generated always as identity primary key,
    vet_id bigint not null references vets (id),
    pet_id bigint not null references pets (id),
    starts_at timestamptz not null,
    ends_at timestamptz not null,
    created_at timestamptz not null default now(),
    check (ends_at > starts_at)
);

-- TODO (topic 3): nothing here stops two appointments for the same vet from overlapping.
-- Reference: https://www.postgresql.org/docs/16/ddl-constraints.html#DDL-CONSTRAINTS-EXCLUSION
