CREATE TABLE IF NOT EXISTS customers (
    customer_id SERIAL PRIMARY KEY,
    full_name VARCHAR(120) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    segment VARCHAR(30) DEFAULT 'STANDARD',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS orders (
    order_id SERIAL PRIMARY KEY,
    customer_id INT NOT NULL REFERENCES customers(customer_id),
    total_amount NUMERIC(12, 2) NOT NULL,
    status VARCHAR(30) NOT NULL DEFAULT 'PENDING',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- DELETE ve UPDATE olaylarında önceki satır değerlerini görmek için:
ALTER TABLE customers REPLICA IDENTITY FULL;
ALTER TABLE orders REPLICA IDENTITY FULL;

INSERT INTO customers (full_name, email, segment) VALUES
    ('Ada Lovelace', 'ada@example.com', 'VIP'),
    ('Alan Turing', 'alan@example.com', 'STANDARD');

INSERT INTO orders (customer_id, total_amount, status) VALUES
    (1, 2500.00, 'PAID'),
    (2, 420.50, 'PENDING');
