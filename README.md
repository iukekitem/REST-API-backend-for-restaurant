# Dosa Restaurant REST API Backend

A FastAPI and SQLite REST API for managing a dosa restaurant's customers, menu items, and orders. This project was developed as a final project for **IS601: Web Systems Development at the New Jersey Institute of Technology (NJIT)**.

The implementation includes full SQLite-backed CRUD operations for customers and items, complete order creation and relationship management, Pydantic request schemas, HTTP 404 responses, and interactive Swagger/ReDoc API documentation. The project also includes a 10,000-order seed dataset for demonstration and testing.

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
| `init_db.py` | Creates and seeds the SQLite database from `example_orders.json` |
| `example_orders.json` | Example restaurant order dataset |
| `db.sqlite` | SQLite database used by the application and initialization script |
| `venv/` | Python virtual environment directory |
| `.venv/` | Alternative Python virtual environment directory |

The virtual environment folders and local database files may be kept locally, but they should not be committed to a Git repository unless the database is intentionally part of the submitted project.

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

`init_db.py` searches by item name before inserting a menu item. As a result, items with the same name are reused even if they occur in many orders.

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

### Customers

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/customers` | List all customers |
| `GET` | `/customers/{id}` | Retrieve one customer |
| `POST` | `/customers` | Create a customer |
| `PUT` | `/customers/{id}` | Update a customer |
| `DELETE` | `/customers/{id}` | Delete a customer |

### Items

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/items` | List all menu items |
| `GET` | `/items/{id}` | Retrieve one menu item |
| `POST` | `/items` | Create a menu item |
| `PUT` | `/items/{id}` | Update a menu item |
| `DELETE` | `/items/{id}` | Delete a menu item |

### Orders

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/orders` | Create an order and link its menu item IDs |
| `GET` | `/orders/{id}` | Retrieve an order and all linked item IDs |
| `PUT` | `/orders/{id}` | Update an order and replace its item relationships |
| `DELETE` | `/orders/{id}` | Delete an order and its `item_list` relationships |

The root route is available at `GET /` and provides a health-check response:

```json
{"message": "Dosa restaurant API is running"}
```

Interactive API documentation is generated automatically:

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`
- OpenAPI JSON: `http://127.0.0.1:8000/openapi.json`

## Visual Overview

### Application Architecture

![Dosa Restaurant API architecture](docs/architecture.svg)

The client sends an HTTP request to FastAPI. Route handlers validate Pydantic request bodies, execute parameterized SQLite SQL, and return JSON. The `item_list` table connects orders to their menu items.

### FastAPI Swagger Interface

![Swagger interface overview](docs/swagger-overview.svg)

To view the live interface in your browser:

1. Start the server with `uvicorn main:app --reload`.
2. Open `http://127.0.0.1:8000/docs`.
3. Expand a route, select **Try it out**, enter the request body, and execute it.
4. Review the response code and JSON response returned by the API.

### Database Relationship Diagram

```mermaid
erDiagram
    CUSTOMERS ||--o{ ORDERS : places
    ORDERS ||--o{ ITEM_LIST : contains
    ITEMS ||--o{ ITEM_LIST : appears_in

    CUSTOMERS {
        int id PK
        char name
        char phone
    }

    ORDERS {
        int id PK
        timestamp timestamp
        int cust_id FK
        text notes
    }

    ITEMS {
        int id PK
        char name
        real price
    }

    ITEM_LIST {
        int order_id FK
        int item_id FK
    }
```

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
python init_db.py
```

This creates `db.sqlite` and:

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
sqlite3 db.sqlite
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

connection = sqlite3.connect("db.sqlite")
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

## Running with SQLite

`main.py` and `init_db.py` both use `db.sqlite`. The initialization script creates and seeds the schema, while the API opens the same database file for CRUD operations.

Every database operation uses SQLite parameter binding rather than string interpolation:

```python
cursor.execute(
    "SELECT id, name, phone FROM customers WHERE id = ?;",
    (customer_id,),
)
```

The API also closes each SQLite connection after the operation is complete.

## Implementation Details

`main.py` opens `db.sqlite` for every database operation using `sqlite3.connect()`. It enables dictionary-like row access with `sqlite3.Row`, uses Pydantic models for customer, item, and order request bodies, and closes connections after operations.

The order workflow also maintains referential relationships:

1. `POST /orders` inserts a record in `orders`.
2. Each supplied `item_id` is inserted into `item_list` with the new `order_id`.
3. `GET /orders/{id}` joins the order record with its item relationship IDs.
4. `PUT /orders/{id}` updates the order and replaces all old item relationships.
5. `DELETE /orders/{id}` deletes relationship rows before deleting the order.

Parameterized SQL placeholders (`?`) are used to protect database values from SQL injection. Missing customer or item records return HTTP 404 responses.

## Testing

The API can be tested interactively in Swagger UI or from a terminal.

### Basic requests

```bash
curl http://127.0.0.1:8000/
curl http://127.0.0.1:8000/customers
curl http://127.0.0.1:8000/customers/1
curl http://127.0.0.1:8000/items
curl http://127.0.0.1:8000/items/1
curl http://127.0.0.1:8000/orders/1
```

### Create a customer

```bash
curl -X POST http://127.0.0.1:8000/customers \
  -H "Content-Type: application/json" \
  -d '{"name":"Test Customer","phone":"555-555-5555"}'
```

### Create an item

```bash
curl -X POST http://127.0.0.1:8000/items \
  -H "Content-Type: application/json" \
  -d '{"name":"Test Masala Dosa","price":12.95}'
```

### Create an order

```bash
curl -X POST http://127.0.0.1:8000/orders \
  -H "Content-Type: application/json" \
  -d '{"cust_id":1,"notes":"extra spicy","item_ids":[1,2]}'
```

Update and delete routes can also be exercised in Swagger UI or with `PUT` and `DELETE` requests. Test missing IDs to verify that the API returns a 404 JSON response.

## Known Limitations

- `init_db.py` adds duplicate orders and relationship rows when run repeatedly against an existing populated database.
- The initialization script should be run from the project directory because it uses relative file paths.
- `item_list` has no primary key or unique constraint.
- Foreign-key enforcement is enabled only in `init_db.py`; application operations should validate referenced IDs explicitly.
- The project does not yet include authentication or authorization.
- The project does not yet include automated tests or a dependency lock file.
- SQLite is suitable for development and small deployments, not highly concurrent production workloads.

## Recommended Future Enhancements

- Create a clean idempotent database initializer.
- Validate customer and item foreign keys before creating or updating orders.
- Add response Pydantic models and consistent error response schemas.
- Add `GET /orders` to list every order.
- Add transaction management and centralized database session handling.
- Add automated tests with `pytest` and FastAPI's `TestClient`.
- Add a `requirements.txt` or `pyproject.toml`.
- Add pagination and filtering for large result sets.
- Add authentication, authorization, logging, and CORS for a frontend.

## Database Reset

To rebuild a clean local database, stop the server and run:

```bash
rm -f db.sqlite
python init_db.py
```

Be careful not to delete `db.sqlite` if it contains data that should be preserved.

## Author

**Joao Victor**  
IS601 — Web Systems Development  
New Jersey Institute of Technology

## License

A license is not currently specified for this repository. A student project should use an appropriate license, or explicitly document if the project is not intended for reuse.
