import logging

log = logging.getLogger(__name__)


# API handler
def handle_quote(request, rates, saved_rates):
    try:
        price = quote(request["amount"], request["currency"], rates, saved_rates)
    except Exception:
        log.exception("Quote failed for currency %s", request["currency"])
        return {"status": 503}
    return {"status": 200, "price": price}


# Business rule
def quote(amount, currency, rates, saved_rates):
    return round(amount * find_rate(currency, rates, saved_rates), 2)


# rates.get raises ConnectionError when the rate service is down.
# saved_rates is a dict of the last known rate for each currency.
def find_rate(currency, rates, saved_rates):
    return rates.get(currency)
