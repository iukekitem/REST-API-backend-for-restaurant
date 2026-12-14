import json
import sqlite3

connection = sqlite3.connect("db.sqlite")
cursor = connection.cursor()

# Enable foreign keys
cursor.execute("PRAGMA foreign_keys = ON;")

cursor.execute("""
CREATE TABLE IF NOT EXISTS customers(
    id INTEGER PRIMARY KEY,
    name CHAR(64) NOT NULL,
    phone CHAR(10) NOT NULL
);
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS items(
    id INTEGER PRIMARY KEY,
    name CHAR(64) NOT NULL,
    price REAL NOT NULL
);
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS orders(
    id INTEGER PRIMARY KEY,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    cust_id INT NOT NULL,
    notes TEXT,
    FOREIGN KEY(cust_id) REFERENCES customers(id)
);
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS item_list(
    order_id INTEGER NOT NULL,
    item_id INTEGER NOT NULL,
    FOREIGN KEY(order_id) REFERENCES orders(id),
    FOREIGN KEY(item_id) REFERENCES items(id)
);
""")

with open('example_orders.json') as file_object:
    example_orders = json.load(file_object)

for order in example_orders:
    name = order['name']
    phone = order['phone']
    notes = order['notes']
    timestamp = order['timestamp']

    # Find or insert customer
    cursor.execute('SELECT id FROM customers WHERE name=? AND phone=?;', (name, phone))
    cust_row = cursor.fetchone()
    if cust_row is None:
        cursor.execute('INSERT INTO customers (name, phone) VALUES (?, ?);', (name, phone))
        cust_id = cursor.lastrowid
    else:
        cust_id = cust_row[0]

    # Find or insert order
    cursor.execute(
        'SELECT id FROM orders WHERE timestamp=? AND cust_id=? AND notes=?;',
        (timestamp, cust_id, notes)
    )
    order_row = cursor.fetchone()
    if order_row is None:
        cursor.execute(
            'INSERT INTO orders (timestamp, cust_id, notes) VALUES (?, ?, ?);',
            (timestamp, cust_id, notes)
        )
        order_id = cursor.lastrowid
    else:
        order_id = order_row[0]

    # Process items
    for item in order['items']:
        item_name = item['name']
        price = item['price']

        cursor.execute('SELECT id FROM items WHERE name=?;', (item_name,))
        item_row = cursor.fetchone()
        if item_row is None:
            cursor.execute('INSERT INTO items (name, price) VALUES (?, ?);', (item_name, price))
            item_id = cursor.lastrowid
        else:
            item_id = item_row[0]

        # Add the item relationship only once
        cursor.execute(
            'SELECT 1 FROM item_list WHERE order_id=? AND item_id=?;',
            (order_id, item_id)
        )
        if cursor.fetchone() is None:
            cursor.execute(
                'INSERT INTO item_list (order_id, item_id) VALUES (?, ?);',
                (order_id, item_id)
            )

connection.commit()
connection.close()
print("Database initialized successfully as db.sqlite!")