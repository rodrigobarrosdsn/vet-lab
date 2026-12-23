-- Seed tenant, the day-1 permission catalog and the editable default groups.
-- The first Admin user is created on API startup from BOOTSTRAP_ADMIN_* (password hashing
-- needs Argon2id, which Postgres does not have).

insert into tenants (slug, name) values ('megavet', 'Mega Vet e Pet');

insert into permissions (name, description) values
    ('permission:read', 'List permission catalog'),
    ('role:manage', 'Create/update/delete groups and their permissions'),
    ('staff:manage', 'Create/update staff users and assign group'),
    ('staff:read', 'List/view staff users'),
    ('tutor:read', 'View tutors'),
    ('tutor:manage', 'Create/update tutors'),
    ('pet:read', 'View pets'),
    ('pet:manage', 'Create/update pets'),
    ('appointment:read', 'View agenda'),
    ('appointment:manage', 'Create/update appointments'),
    ('crm:read', 'View CRM'),
    ('crm:manage', 'Update CRM');

insert into groups (tenant_id, name)
select id, g.name
from tenants, (values
    ('Administrador'), ('Recepcionista'), ('Veterinário'), ('Esteticista'), ('Gestor')
) as g (name)
where slug = 'megavet';

-- Esteticista and Gestor start empty: an administrator decides what they open.
insert into group_permissions (group_id, permission_id)
select g.id, p.id
from groups g
join tenants t on t.id = g.tenant_id and t.slug = 'megavet'
join permissions p on
    g.name = 'Administrador'
    or (g.name = 'Recepcionista' and p.name in (
        'staff:read', 'permission:read',
        'tutor:read', 'tutor:manage', 'pet:read', 'pet:manage',
        'appointment:read', 'appointment:manage', 'crm:read', 'crm:manage'
    ))
    or (g.name = 'Veterinário' and p.name in (
        'tutor:read', 'pet:read', 'appointment:read', 'appointment:manage', 'crm:read'
    ));
