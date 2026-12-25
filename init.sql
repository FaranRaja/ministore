CREATE TABLE products(id SERIAL PRIMARY KEY, name TEXT, price INT);
CREATE TABLE orders(id SERIAL PRIMARY KEY, product TEXT, price INT);
INSERT INTO products(name,price) VALUES ('Keyboard',2500),('Mouse',1200),('Headset',4000);
