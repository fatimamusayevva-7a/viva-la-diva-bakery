-- Viva La Diva Bakery — Database Setup

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    full_name TEXT,
    role TEXT DEFAULT 'user'
);

CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT,
    price REAL NOT NULL,
    category TEXT
);

CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER REFERENCES users(id),
    product_name TEXT NOT NULL,
    quantity INTEGER DEFAULT 1,
    total REAL,
    status TEXT DEFAULT 'pending'
);

INSERT OR IGNORE INTO users (email, password_hash, full_name, role) VALUES
('admin@vivaladiva.com', 'pbkdf2:sha256:admin_hash', 'Admin User', 'admin'),
('test@test.com', 'pbkdf2:sha256:test_hash', 'Test User', 'user');

INSERT OR IGNORE INTO products (name, description, price, category) VALUES
('Chocolate Lava Cake', 'Rich chocolate cake with molten center', 8.50, 'Cakes'),
('Croissant', 'Buttery, flaky French pastry', 3.50, 'Pastries'),
('Cheesecake', 'Classic New York style cheesecake', 6.00, 'Cakes'),
('Tiramisu', 'Italian coffee dessert', 7.00, 'Desserts'),
('Sourdough Bread', 'Freshly baked sourdough', 5.00, 'Breads'),
('Cinnamon Roll', 'Warm cinnamon roll with glaze', 4.00, 'Pastries');

INSERT OR IGNORE INTO orders (user_id, product_name, quantity, total, status) VALUES
(1, 'Chocolate Lava Cake', 2, 17.00, 'completed'),
(2, 'Croissant', 3, 10.50, 'pending');
