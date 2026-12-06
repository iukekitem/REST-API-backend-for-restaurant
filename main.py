import sqlite3
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

DATABASE = "db.sqlite"


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row  # Enables column access by name (dict-like)
    return conn


# Schema for Customer payloads (POST and PUT)
class CustomerSchema(BaseModel):
    name: str
    phone: str

app = FastAPI()


@app.get("/")
async def root():#keeping root for a simple health check
    return {"message": "Dosa restaurant API is running"}


@app.get("/customers")
async def get_all_customers():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, phone FROM customers;")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


@app.get("/customers/{customer_id}")
async def get_customer(customer_id: int):
    return {"message": f"Customer {customer_id}"}

@app.post("/customer")#decorator
async def post_customer(customer: Customer):
    cursor.execute('INSERT INTO customers (id, name phone VALUEs ? ? ?)')
    (customer.name, customer.phone)
    customer.id = cursor.lastrowid
    return customer
    #print(f"{customer.name}{cursor.lastrowid}")

#finish 




    


@app.get("/items")
async def get_all_items():
    return {"message": "All items"}


@app.get("/items/{item_id}")
async def get_item(item_id: int):
    return {"message": f"Item {item_id}"}

#post endpoint for items
#delete endpoints for items

@app.get("/orders")
async def get_all_orders():
    return {"message": "All orders"}


@app.get("/orders/{order_id}")
async def get_order(order_id: int):
    return {"message": f"Order {order_id}"}
#post endpoint for items
#delete endpoints for both