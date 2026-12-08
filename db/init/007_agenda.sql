-- Product agenda. The lab appointments table is unchanged.
-- Fresh volumes run this from docker-entrypoint-initdb.d after 006.

begin;

alter table pets add column chart_number text;

create table visit_types (
    id bigint generated always as identity primary key,
    tenant_id bigint not null references tenants (id),
    name text not null,
    agenda_flow text,
    attendance_model text
);

create table visit_type_statuses (
    id bigint generated always as identity primary key,
    visit_type_id bigint not null references visit_types (id),
    label text not null,
    unique (visit_type_id, label)
);

create table visit_type_areas (
    visit_type_id bigint not null references visit_types (id),
    area text not null,
    primary key (visit_type_id, area),
    constraint visit_type_areas_area_check
        check (area in ('Bath and groom', 'Clinic', 'Pet shop'))
);

create table agenda_appointments (
    id bigint generated always as identity primary key,
    tenant_id bigint not null references tenants (id),
    visit_type_id bigint not null references visit_types (id),
    visit_type_status_id bigint not null references visit_type_statuses (id),
    professional_id bigint not null references staff_users (id),
    tutor_id bigint not null references tutors (id),
    pet_id bigint not null references pets (id),
    appointment_date date not null,
    start_time time not null,
    duration_minutes integer not null,
    recurring boolean not null default false,
    schedule_set text not null default 'upcoming',
    deleted_at timestamptz,
    created_at timestamptz not null default now(),
    constraint agenda_appointments_schedule_set_check
        check (schedule_set in ('upcoming', 'done')),
    constraint agenda_appointments_duration_check
        check (
            duration_minutes >= 5
            and duration_minutes <= 720
            and duration_minutes % 5 = 0
        )
);

create index agenda_appointments_tenant_date_idx
    on agenda_appointments (tenant_id, appointment_date);

create table agenda_settings (
    id bigint generated always as identity primary key,
    tenant_id bigint not null references tenants (id),
    description text not null,
    recurring_block text,
    interval text
);

create table agenda_setting_days (
    id bigint generated always as identity primary key,
    agenda_setting_id bigint not null references agenda_settings (id),
    day_label text not null,
    start_time time not null,
    end_time time not null
);

create table agenda_setting_users (
    agenda_setting_id bigint not null references agenda_settings (id),
    staff_user_id bigint not null references staff_users (id),
    primary key (agenda_setting_id, staff_user_id)
);

create table shift_month_confirmations (
    tenant_id bigint not null references tenants (id),
    year integer not null,
    month integer not null,
    confirmed_at timestamptz not null,
    staff_user_id bigint not null references staff_users (id),
    primary key (tenant_id, year, month),
    constraint shift_month_confirmations_month_check
        check (month between 1 and 12)
);

commit;
