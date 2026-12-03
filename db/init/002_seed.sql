-- Fictitious data only.
insert into vets (name) values ('Dr. Example One'), ('Dr. Example Two');

insert into owners (name, phone) values ('Test Owner', null);

insert into pets (owner_id, name, species) values
    (1, 'Rex (fictitious)', 'dog'),
    (1, 'Mia (fictitious)', 'cat');
