# Dosa Restaurant REST API Backend

A FastAPI and SQLite backend for managing restaurant customers, menu items, and orders. This project was developed as a final project for **IS601: Web Systems Development at the New Jersey Institute of Technology (NJIT)**.

The repository currently provides a FastAPI application scaffold, a SQLite database initialization script, and a large JSON dataset containing 10,000 example dosa orders.

## Project Overview

The goal of this project is to demonstrate how a REST API can serve as the backend for a restaurant ordering system. The database is organized around three core resources:

- **Customers** — name and phone number
- **Items** — dosa menu items and prices
- **Orders** — customer orders, timestamps, and notes

A junction table, `item_list`, represents the many-to-many relationship between orders and menu items. One order may contain multiple items, and each menu item may appear in multiple orders.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3 | Core programming language |
| FastAPI | REST API framework |
| Uvicorn | ASGI development server |
| SQLite | Lightweight relational database |
| Python `sqlite3` | Database creation and SQL operations |
| Python `json` | Importing example order data |

## Repository Contents

| File | Description |
|---|---|
| `main.py` | FastAPI application containing the API routes |
| `create_db.py` | Creates SQLite tables and imports `example_orders.json` |
| `example_orders.json` | Example restaurant order dataset |
| `dosa.db` | Generated SQLite database after running `create_db.py` |
| `db.sqlite` | Existing SQLite database file used by earlier project code |
| `venv/` | Python virtual environment directory |
| `.venv/` | Alternative Python virtual environment directory |

The virtual environment folders and local database files should not normally be committed to a Git repository. This README documents the project while preserving the existing repository structure.

## Data Model

```text
┌──────────────────┐       ┌────────────────────────┐       ┌──────────────────┐
│    customers     │       │        orders          │       │      items       │
├──────────────────┤       ├────────────────────────┤       ├──────────────────┤
│ id (PK)          │       │ id (PK)                │       │ id (PK)          │
│ name             │◄──────│ cust_id (FK)           │       │ name             │
│ phone            │       │ timestamp              │       │ price            │
└──────────────────┘       │ notes                  │       └────────┬─────────┘
                           └───────────┬────────────┘                │
                                       │                             │
                                       ▼                             ▼
                           ┌────────────────────────────────────────────────┐
                           │                    item_list                   │
                           ├────────────────────────────────────────────────┤
                           │ order_id (FK)                                  │
                           │ item_id (FK)                                  │
                           └────────────────────────────────────────────────┘
```

### `customers`

Stores a customer's name and phone number.

| Column | Type | Constraint |
|---|---|---|
| `id` | INTEGER | Primary key |
| `name` | CHAR(64) | Not null |
| `phone` | CHAR(10) | Not null |

Customers are considered duplicates only when both `name` and `phone` match. This permits two people with the same name to have separate records when their phone numbers differ.

### `items`

Stores the menu items available to customers.

| Column | Type | Constraint |
|---|---|---|
| `id` | INTEGER | Primary key |
| `name` | CHAR(64) | Not null |
| `price` | REAL | Not null |

`create_db.py` searches by item name before inserting a menu item. As a result, items with the same name are reused even if they occur in many orders.

### `orders`

Stores individual customer orders.

| Column | Type | Constraint |
|---|---|---|
| `id` | INTEGER | Primary key |
| `timestamp` | TIMESTAMP | Defaults to the current timestamp when omitted |
| `cust_id` | INTEGER | References `customers(id)` |
| `notes` | TEXT | Optional order note |

The imported JSON dataset uses Unix timestamp integers for the timestamp values.

### `item_list`

Acts as a junction table linking orders to menu items.

| Column | Type | Constraint |
|---|---|---|
| `order_id` | INTEGER | Foreign key referencing `orders(id)` |
| `item_id` | INTEGER | Foreign key referencing `items(id)` |

This table supports orders containing more than one item.

## Example Dataset

The `example_orders.json` dataset contains:

- **10,000 example orders**
- **30 unique customers**
- **19 unique dosa menu items**
- **30,096 item/order connections**

Each JSON order is structured similarly to:

```json
{
  "timestamp": 1702219784,
  "name": "Damodhar",
  "phone": "732-555-5509",
  "items": [
    {
      "name": "Cheese Madurai Masala Dosa",
      "price": 13.95
    }
  ],
  "notes": "extra spicy"
}
```

## API Endpoints

The current FastAPI application defines the following routes:

| Method | Endpoint | Current Response |
|---|---|---|
| `GET` | `/` | Returns `{"message":"Hello World"}` |
| `GET` | `/customers` | Returns a placeholder customer-list message |
| `GET` | `/customers/{customer_id}` | Accepts an integer customer ID and returns a placeholder message |
| `GET` | `/items` | Returns a placeholder item-list message |
| `GET` | `/items/{item_id}` | Accepts an integer item ID and returns a placeholder message |
| `GET` | `/orders` | Returns a placeholder order-list message |
| `GET` | `/orders/{order_id}` | Accepts an integer order ID and returns a placeholder message |

Interactive API documentation is automatically provided by FastAPI:

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`
- OpenAPI JSON: `http://127.0.0.1:8000/openapi.json`

> **Current status:** These endpoints are route scaffolds. They do not yet query the SQLite database. The next stage of development is to replace placeholder responses with database queries.

## Setup Instructions

### 1. Clone the Repository

```bash
git clone https://github.com/iukekitem/REST-API-backend-for-restaurant.git
cd REST-API-backend-for-restaurant
```

### 2. Create a Virtual Environment

On macOS or Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

On Windows:

```powershell
python -m venv venv
venv\Scripts\activate
```

### 3. Install Dependencies

The project uses FastAPI and Uvicorn:

```bash
pip install fastapi "uvicorn[standard]"
```

A `requirements.txt` file can be added for reproducible dependency installation:

```text
fastapi
uvicorn[standard]
```

Then dependencies can be installed with:

```bash
pip install -r requirements.txt
```

### 4. Create the Database

Run the database setup script from the project directory:

```bash
python create_db.py
```

This creates `dosa.db` and:

1. Creates the `customers`, `items`, `orders`, and `item_list` tables.
2. Opens `example_orders.json`.
3. Inserts unique customers, unique menu items, and all example orders.
4. Links each order to its ordered items.
5. Commits the changes and closes the database connection.

### 5. Start the API Server

```bash
uvicorn main:app --reload
```

Open `http://127.0.0.1:8000` in a browser to verify the root endpoint.

## Database Verification

A database can be inspected using SQLite command-line tools or Python:

```bash
sqlite3 dosa.db
```

Useful SQLite commands:

```sql
.tables
.schema customers
SELECT * FROM customers;
SELECT * FROM items;
SELECT COUNT(*) FROM orders;
SELECT COUNT(*) FROM item_list;
```

The database can also be queried using Python:

```python
import sqlite3

connection = sqlite3.connect("dosa.db")
cursor = connection.cursor()

cursor.execute("SELECT * FROM customers")
print(cursor.fetchall())

connection.close()
```

## Example SQL Queries

### List all customers

```sql
SELECT id, name, phone
FROM customers
ORDER BY name;
```

### List all menu items

```sql
SELECT id, name, price
FROM items
ORDER BY name;
```

### Find orders for a customer

```sql
SELECT orders.id, orders.timestamp, orders.notes
FROM orders
JOIN customers ON orders.cust_id = customers.id
WHERE customers.phone = '609-555-2301';
```

### List items for an order

```sql
SELECT items.name, items.price
FROM item_list
JOIN items ON item_list.item_id = items.id
WHERE item_list.order_id = 1;
```

### Count how many times each item was ordered

```sql
SELECT items.name, COUNT(*) AS order_count
FROM item_list
JOIN items ON item_list.item_id = items.id
GROUP BY items.name
ORDER BY order_count DESC;
```

## Running with a SQLite Database

The FastAPI application is currently separate from the database script. To connect an endpoint to SQLite, application code would open a connection and execute parameterized SQL:

```python
import sqlite3


def get_connection():
    return sqlite3.connect("dosa.db")


@app.get("/customers")
def get_customers():
    connection = get_connection()
    connection.row_factory = sqlite3.Row
    cursor = connection.cursor()
    cursor.execute("SELECT id, name, phone FROM customers")
    customers = [dict(row) for row in cursor.fetchall()]
    connection.close()
    return customers
```

Database connections should be closed after each request, and SQL values should always use parameter binding rather than string interpolation.

## Development Recommendations

For a complete production-quality final project, consider implementing:

1. Real database-backed customer, item, and order endpoints.
2. Pydantic request and response models.
3. `POST`, `PUT`, and `DELETE` operations.
4. Input validation and HTTP error handling.
5. CORS configuration for a frontend application.
6. Database constraints such as primary and foreign key improvements.
7. Idempotent database initialization.
8. A `requirements.txt` or `pyproject.toml` file.
9. Automated API tests using `pytest` and FastAPI's `TestClient`.
10. Environment-based configuration for database paths.
11. Database migration or seeding tooling.
12. Authentication and authorization.

## Suggested API Improvements

A complete version of the API might support endpoints such as:

```text
GET    /customers
GET    /customers/{customer_id}
POST   /customers
PUT    /customers/{customer_id}
DELETE /customers/{customer_id}

GET    /items
GET    /items/{item_id}
POST   /items
PUT    /items/{item_id}
DELETE /items/{item_id}

GET    /orders
GET    /orders/{order_id}
POST   /orders
PUT    /orders/{order_id}
DELETE /orders/{order_id}
GET    /orders/{order_id}/items
```

## Testing

Manual testing can be performed through:

- A browser for `GET /`.
- Swagger UI at `/docs`.
- ReDoc at `/redoc`.
- `curl`, for example:

```bash
curl http://127.0.0.1:8000/
curl http://127.0.0.1:8000/customers
curl http://127.0.0.1:8000/items/1
curl http://127.0.0.1:8000/orders/1
```

When database-backed endpoints are added, tests should cover successful responses, invalid IDs, missing records, and malformed request bodies.

## Known Limitations

- The API endpoints currently return placeholder strings rather than live database data.
- `create_db.py` creates duplicate order and relationship records if run repeatedly.
- The script uses relative file paths, so it should be run from the project directory.
- The SQLite database file is not automatically reset by the script.
- `item_list` has no primary key or unique constraint.
- The `timestamp` values are Unix timestamps represented as integers.
- The project does not yet include authentication or authorization.
- The project does not yet include automated tests or dependency lock files.

## Database Reset

If a clean local database is needed and the script is rerun from scratch:

```bash
rm -f dosa.db
python create_db.py
```

Be careful not to delete `dosa.db` if it contains data that should be preserved.

## GitHub Repository

<https://github.com/iukekitem/REST-API-backend-for-restaurant>

## Author

**Joao Victor Christiansen Kleber**  
IS601 — Web Systems Development  
New Jersey Institute of Technology

## License

A license is not currently specified for this repository. A student project should use an appropriate license, or explicitly document if the project is not intended for reuse.
