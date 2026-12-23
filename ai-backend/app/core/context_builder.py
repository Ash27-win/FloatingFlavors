def orders_to_documents(orders):
    docs = []
    for o in orders:
        text = (
            f"Order {o['id']} is {o['status']}. "
            f"Distance {o['distance']} km. "
            f"Amount ₹{o['amount']}. "
            f"Placed on {o['created_at']}."
        )
        docs.append({"id": o["id"], "content": text})
    return docs


def events_to_documents(events):
    docs = []

    for e in events:
        text = (
            f"Event {e['event_name']} ({e['event_type']}) "
            f"for {e['people_count']} people "
            f"on {e['event_date']} is {e['status']}."
        )
        docs.append({
            "id": e["booking_id"],
            "content": text
        })

    return docs


def corporate_to_documents(bookings):
    docs = []

    for b in bookings:
        text = (
            f"Corporate booking for {b['company_name']} "
            f"serving {b['employee_count']} employees. "
            f"Contract {b['contract_duration']} "
            f"({b['service_frequency']}). "
            f"Status {b['status']}."
        )
        docs.append({
            "id": b["booking_id"],
            "content": text
        })

    return docs
