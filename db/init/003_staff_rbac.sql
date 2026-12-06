-- Staff RBAC: tenants, the global permission catalog, tenant groups, staff users,
-- single-use reset/activation tokens and optional TOTP MFA devices.

create table tenants (
    id bigint generated always as identity primary key,
    slug text not null unique,
    name text not null,
    created_at timestamptz not null default now()
);

create table permissions (
    id bigint generated always as identity primary key,
    name text not null unique,
    description text not null
);

create table groups (
    id bigint generated always as identity primary key,
    tenant_id bigint not null references tenants (id),
    name text not null,
    unique (tenant_id, name)
);

create table group_permissions (
    group_id bigint not null references groups (id) on delete cascade,
    permission_id bigint not null references permissions (id),
    primary key (group_id, permission_id)
);

create table staff_users (
    id bigint generated always as identity primary key,
    tenant_id bigint not null references tenants (id),
    group_id bigint not null references groups (id),
    email text not null,
    name text not null,
    password_hash text,
    is_active boolean not null default false,
    mfa_enabled boolean not null default false,
    created_at timestamptz not null default now(),
    unique (tenant_id, email)
);

create table staff_tokens (
    id bigint generated always as identity primary key,
    staff_id bigint not null references staff_users (id) on delete cascade,
    purpose text not null check (purpose in ('password_reset', 'activation')),
    token_hash text not null unique,
    expires_at timestamptz not null,
    used_at timestamptz,
    created_at timestamptz not null default now()
);

create index staff_tokens_staff_id_idx on staff_tokens (staff_id);

create table staff_mfa_devices (
    staff_id bigint primary key references staff_users (id) on delete cascade,
    secret_encrypted bytea not null,
    confirmed_at timestamptz,
    recovery_codes_hashes text[] not null default '{}'
);
