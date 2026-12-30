"""Reminds people about parcels that have waited two days."""

from datetime import timedelta


def remind(parcels, now, sms, reminders):
    """Runs once an hour. `reminders` remembers which parcels were handled."""
    for parcel in parcels.waiting():
        if now - parcel.arrived < timedelta(days=2):
            continue
        if not reminders.claim(parcel.id):
            continue
        sms.send(parcel.recipient_phone, "Your parcel is waiting in the locker.")
