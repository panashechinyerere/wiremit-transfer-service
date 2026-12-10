INSERT INTO customers (id, full_name, email) VALUES
    (1, 'Tendai Moyo', 'tendai.moyo@example.com'),
    (2, 'Chiedza Ndlovu', 'chiedza.ndlovu@example.com'),
    (3, 'Farai Mutasa', 'farai.mutasa@example.com'),
    (4, 'Rumbidzai Sibanda', 'rumbidzai.sibanda@example.com');

INSERT INTO recipients (id, customer_id, full_name, email) VALUES
    (1, 1, 'Tatenda Moyo', 'tatenda.moyo@example.com'),
    (2, 1, 'Kudzai Chikwanda', 'kudzai.c@example.com'),
    (3, 2, 'Nyasha Dube', 'nyasha.dube@example.com'),
    (4, 2, 'Tinashe Gumbo', 'tinashe.gumbo@example.com'),
    (5, 3, 'Rutendo Zvobgo', 'rutendo.z@example.com');

INSERT INTO transfers (id, customer_id, recipient_id, amount, fee, total, status, created_at) VALUES
    (1,  1, 1, 100.00,  3.00,  103.00, 'PAID',      NOW() - INTERVAL '5 days'),
    (2,  1, 2, 250.00,  7.50,  257.50, 'PAID',      NOW() - INTERVAL '3 days'),
    (3,  1, 1,  50.00,  2.00,   52.00, 'PENDING',   NOW() - INTERVAL '3 hours'),
    (4,  1, 2,  20.00,  2.00,   22.00, 'CANCELLED', NOW() - INTERVAL '2 days'),
    (5,  2, 3, 500.00, 15.00,  515.00, 'PAID',      NOW() - INTERVAL '4 days'),
    (6,  2, 4, 150.00,  4.50,  154.50, 'PENDING',   NOW() - INTERVAL '90 minutes'),
    (7,  2, 3,  10.00,  2.00,   12.00, 'FAILED',    NOW() - INTERVAL '1 day'),
    (8,  2, 4,  75.00,  2.25,   77.25, 'PENDING',   NOW() - INTERVAL '20 minutes'),
    (9,  3, 5, 1000.00, 30.00, 1030.00, 'PAID',      NOW() - INTERVAL '6 days'),
    (10, 3, 5,  66.67,  2.00,   68.67, 'PENDING',   NOW() - INTERVAL '5 hours'),
    (11, 1, 1, 300.00,  9.00,  309.00, 'PAID',      NOW() - INTERVAL '35 days'),
    (12, 3, 5, 200.00,  6.00,  206.00, 'PAID',      NOW() - INTERVAL '40 days');

SELECT setval(pg_get_serial_sequence('customers', 'id'), COALESCE(MAX(id), 1)) FROM customers;
SELECT setval(pg_get_serial_sequence('recipients', 'id'), COALESCE(MAX(id), 1)) FROM recipients;
SELECT setval(pg_get_serial_sequence('transfers', 'id'), COALESCE(MAX(id), 1)) FROM transfers;
