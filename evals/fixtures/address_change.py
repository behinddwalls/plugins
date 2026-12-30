import logging

log = logging.getLogger(__name__)


# API handler
def handle_change_address(request, store):
    change_address(request["customer_id"], request["address"], store)
    return {"status": 200}


# Business rule
def change_address(customer_id, address, store):
    save_address(customer_id, address.strip(), store)


# Storage: store.put raises ConnectionError when the database is down
def save_address(customer_id, address, store):
    store.put(f"address/{customer_id}", address)
