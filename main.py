import sqlite3
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional

app = FastAPI()

DATABASE = "db.sqlite"


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row  # Enables column access by name (dict-like)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


# Schema for Customer
class Customer(BaseModel):
    name: str
    phone: str

@app.get("/")
async def root():#keeping root for a simple health check
    return {"message": "Dosa restaurant API is running"}

#GET /customers (all of them)
@app.get("/customers")
async def get_all_customers():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, phone FROM customers;")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


# GET /customers/{id} (filtered by id/individualized)
@app.get("/customers/{id}")
def get_customer(id: int):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, phone FROM customers WHERE id = ?;", (id,))
    row = cursor.fetchone()
    conn.close()

    if row is None:
        raise HTTPException(status_code=404, detail="Customer not found")

    return dict(row)


# POST /customers
@app.post("/customers")
def create_customer(customer: Customer):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO customers (name, phone) VALUES (?, ?);",
        (customer.name, customer.phone),
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()

    return {"id": new_id, "name": customer.name, "phone": customer.phone}

#PUT /customers

@app.put("/customers/{id}")
def update_customer(id: int, customer: Customer):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE customers SET name = ?, phone = ? WHERE id = ?;",
        (customer.name, customer.phone, id),
    )
    conn.commit()
    updated = cursor.rowcount
    conn.close()

    if updated == 0:
        raise HTTPException(status_code=404, detail="Customer not found")

    return {"id": id, "name": customer.name, "phone": customer.phone}

#DELETE /customers

@app.delete("/customers/{id}")
def delete_customer(id: int):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM customers WHERE id = ?;", (id,))
    conn.commit()
    deleted = cursor.rowcount
    conn.close()

    if deleted == 0:
        raise HTTPException(status_code=404, detail="Customer not found")

    return {"message": f"Customer {id} deleted successfully"}

# Schema for Items
class Item(BaseModel):
    name: str
    price: float

# GET /items (all of them)
@app.get("/items")
def get_all_items():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, price FROM items;")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


# GET /items/{id} (each item)
@app.get("/items/{id}")
def get_item(id: int):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, price FROM items WHERE id = ?;", (id,))
    row = cursor.fetchone()
    conn.close()

    if row is None:
        raise HTTPException(status_code=404, detail="Item not found")

    return dict(row)


# POST /items
@app.post("/items")
def create_item(item: Item):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO items (name, price) VALUES (?, ?);",
        (item.name, item.price),
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()

    return {"id": new_id, "name": item.name, "price": item.price}


# PUT /items/{id}
@app.put("/items/{id}")
def update_item(id: int, item: Item):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE items SET name = ?, price = ? WHERE id = ?;",
        (item.name, item.price, id),
    )
    conn.commit()
    updated = cursor.rowcount
    conn.close()

    if updated == 0:
        raise HTTPException(status_code=404, detail="Item not found")

    return {"id": id, "name": item.name, "price": item.price}


# DELETE /items/{id}
@app.delete("/items/{id}")
def delete_item(id: int):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM items WHERE id = ?;", (id,))
    conn.commit()
    deleted = cursor.rowcount
    conn.close()

    if deleted == 0:
        raise HTTPException(status_code=404, detail="Item not found")

    return {"message": f"Item {id} deleted successfully"}


# Schema for orders
class Order(BaseModel):
    cust_id: int
    notes: Optional[str] = ""
    item_ids: List[int] = []


# Helper for orders
def validate_order_references(cursor, cust_id: int, item_ids: List[int]):
    cursor.execute("SELECT id FROM customers WHERE id = ?;", (cust_id,))
    if cursor.fetchone() is None:
        return "Customer not found"

    for item_id in item_ids:
        cursor.execute("SELECT id FROM items WHERE id = ?;", (item_id,))
        if cursor.fetchone() is None:
            return "Item not found"

    return None


# POST /orders
@app.post("/orders")
def create_order(order: Order):
    conn = get_db()
    cursor = conn.cursor()

    # Validate customer and item references before creating the order
    validation_error = validate_order_references(cursor, order.cust_id, order.item_ids)
    if validation_error:
        conn.close()
        raise HTTPException(status_code=404, detail=validation_error)

    # 1. Create order record
    cursor.execute(
        "INSERT INTO orders (cust_id, notes) VALUES (?, ?);",
        (order.cust_id, order.notes),
    )
    order_id = cursor.lastrowid

    # 2. Link each item in item_list
    for item_id in order.item_ids:
        cursor.execute(
            "INSERT INTO item_list (order_id, item_id) VALUES (?, ?);",
            (order_id, item_id),
        )

    conn.commit()
    conn.close()

    return {
        "id": order_id,
        "cust_id": order.cust_id,
        "notes": order.notes,
        "item_ids": order.item_ids,
    }


# GET /orders (all of them)
@app.get("/orders")
def get_all_orders():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT id, timestamp, cust_id, notes FROM orders;")
    order_rows = cursor.fetchall()

    orders = []
    for order_row in order_rows:
        order_id = order_row["id"]
        cursor.execute("SELECT item_id FROM item_list WHERE order_id = ?;", (order_id,))
        item_rows = cursor.fetchall()

        order_dict = dict(order_row)
        order_dict["item_ids"] = [row["item_id"] for row in item_rows]
        orders.append(order_dict)

    conn.close()
    return orders


# GET /orders/{id}
@app.get("/orders/{id}")
def get_order(id: int):
    conn = get_db()
    cursor = conn.cursor()

    # Fetch order
    cursor.execute(
        "SELECT id, timestamp, cust_id, notes FROM orders WHERE id = ?;", (id,) 
    )
    order_row = cursor.fetchone()

    if order_row is None:
        conn.close()
        raise HTTPException(status_code=404, detail="Order not found")

    # Fetch associated item IDs
    cursor.execute("SELECT item_id FROM item_list WHERE order_id = ?;", (id,))
    item_rows = cursor.fetchall()
    conn.close()

    order_dict = dict(order_row)
    order_dict["item_ids"] = [row["item_id"] for row in item_rows]
    return order_dict


# PUT /orders
@app.put("/orders/{id}")
def update_order(id: int, order: Order):
    conn = get_db()
    cursor = conn.cursor()

    # Check if order exists
    cursor.execute("SELECT id FROM orders WHERE id = ?;", (id,))
    if cursor.fetchone() is None:
        conn.close()
        raise HTTPException(status_code=404, detail="Order not found")

    # Validate customer and item references before updating the order
    validation_error = validate_order_references(cursor, order.cust_id, order.item_ids)
    if validation_error:
        conn.close()
        raise HTTPException(status_code=404, detail=validation_error)

    # Update the order
    cursor.execute(
        "UPDATE orders SET cust_id = ?, notes = ? WHERE id = ?;",
        (order.cust_id, order.notes, id),
    )

    # Replace item relationships
    cursor.execute("DELETE FROM item_list WHERE order_id = ?;", (id,))
    for item_id in order.item_ids:
        cursor.execute(
            "INSERT INTO item_list (order_id, item_id) VALUES (?, ?);",
            (id, item_id),
        )

    conn.commit()
    conn.close()

    return {
        "id": id,
        "cust_id": order.cust_id,
        "notes": order.notes,
        "item_ids": order.item_ids,
    }


# DELETE /orders
@app.delete("/orders/{id}")
def delete_order(id: int):
    conn = get_db()
    cursor = conn.cursor()

    # Remove item links first
    cursor.execute("DELETE FROM item_list WHERE order_id = ?;", (id,))

    # Remove the order
    cursor.execute("DELETE FROM orders WHERE id = ?;", (id,))
    conn.commit()
    deleted = cursor.rowcount
    conn.close()

    if deleted == 0:
        raise HTTPException(status_code=404, detail="Order not found")

    return {"message": f"Order {id} deleted successfully"}