
import re
from database import get_connection, log_activity


def valid_email(email):

    if not email:
        return False

    return bool(
        re.fullmatch(
            r"[^@\s]+@[^@\s]+\.[^@\s]+",
            email.strip()
        )
    )


def lookup_orders(email):

    if not valid_email(email):
        return {"error": "Please provide a valid email address."}

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            c.customer_id,
            c.name,
            o.order_id,
            o.product_name,
            o.order_date,
            o.delivery_status

        FROM customers c

        LEFT JOIN orders o
        ON c.customer_id = o.customer_id

        WHERE LOWER(c.email) = LOWER(?)

        ORDER BY o.order_id DESC
    """, (email.strip(),))

    rows = cursor.fetchall()

    connection.close()

    if not rows or rows[0]["order_id"] is None:

        log_activity(
            "Order Lookup",
            email,
            "No orders found"
        )

        return {
            "error": "No customer orders were found for this email."
        }

    orders = []

    for row in rows:

        orders.append({
            "order_id": row["order_id"],
            "product": row["product_name"],
            "order_date": row["order_date"],
            "status": row["delivery_status"]
        })

    log_activity(
        "Order Lookup",
        email,
        "Success"
    )

    return {
        "customer": rows[0]["name"],
        "orders": orders
    }


def create_support_ticket(
    email,
    subject,
    description,
    order_id=None
):

    if not valid_email(email):
        return {"error": "A valid email is required."}

    if not subject.strip() or not description.strip():
        return {
            "error": "Subject and description are required."
        }

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT customer_id
        FROM customers
        WHERE LOWER(email) = LOWER(?)
    """, (email.strip(),))

    customer = cursor.fetchone()

    if not customer:

        connection.close()

        return {
            "error": "Customer not found. Please check your email."
        }

    customer_id = customer["customer_id"]

    if order_id is not None:

        cursor.execute("""
            SELECT order_id
            FROM orders
            WHERE order_id = ?
            AND customer_id = ?
        """, (order_id, customer_id))

        if not cursor.fetchone():

            connection.close()

            return {
                "error": "This order does not belong to this customer."
            }

    cursor.execute("""
        INSERT INTO tickets (
            customer_id,
            order_id,
            subject,
            description,
            status,
            priority
        )
        VALUES (?, ?, ?, ?, 'Open', 'Normal')
    """, (
        customer_id,
        order_id,
        subject.strip(),
        description.strip()
    ))

    ticket_id = cursor.lastrowid

    connection.commit()
    connection.close()

    log_activity(
        "Ticket Created",
        f"Ticket #{ticket_id}: {subject}",
        "Success"
    )

    return {
        "success": True,
        "ticket_id": ticket_id,
        "status": "Open",
        "message": "Your support ticket has been created."
    }


def get_ticket_status(ticket_id, email):

    if not valid_email(email):
        return {"error": "A valid email is required."}

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            t.ticket_id,
            t.subject,
            t.description,
            t.status,
            t.priority

        FROM tickets t

        JOIN customers c
        ON t.customer_id = c.customer_id

        WHERE t.ticket_id = ?
        AND LOWER(c.email) = LOWER(?)
    """, (ticket_id, email.strip()))

    ticket = cursor.fetchone()

    connection.close()

    if not ticket:

        log_activity(
            "Ticket Lookup",
            f"Ticket #{ticket_id}",
            "Not found"
        )

        return {
            "error": "Ticket not found for this customer."
        }

    log_activity(
        "Ticket Lookup",
        f"Ticket #{ticket_id}",
        "Success"
    )

    return dict(ticket)


def get_recent_activity(limit=20):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM activity_logs
        ORDER BY log_id DESC
        LIMIT ?
    """, (limit,))

    results = [dict(row) for row in cursor.fetchall()]

    connection.close()

    return results
