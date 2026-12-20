-- Runs once, when the database volume is empty.
create table products (
    id    serial primary key,
    name  text not null,
    price numeric(10, 2) not null
);

insert into products (name, price) values
    ('LeLe mug', 12.90),
    ('LeLe sticker pack', 4.50),
    ('LeLe hoodie', 49.00);
