"""Virtual university-style booking system simulation (not a real university system).
Generates booking receipts with barcode data, signed asymmetrically
(Ed25519): booking system signs with private key, MoveMate verifies
with public key via API-style payload."""
import json, secrets
from datetime import datetime, timedelta

try:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.exceptions import InvalidSignature
except ImportError:
    Ed25519PrivateKey = None

FACILITIES = [
    "Basketball Court (Full)", "Half Basketball Court A", "Half Basketball Court B",
    "Volleyball Court", "Badminton Court 1", "Badminton Court 2",
    "Badminton Court 3", "Badminton Court 4", "Pickleball Court",
    "Padel Tennis Court", "Soft Tennis Court", "Fitness Centre (Gym)",
    "Dance Studio", "Table Tennis Room", "Indoor Swimming Pool",
    "Outdoor Tennis Court", "Outdoor Half Basketball Court",
    "Five-a-side Football Ground", "Multi-Purpose Room", "Music Room",
]

class VirtualBookingSystem:
    def __init__(self):
        self._key = Ed25519PrivateKey.generate() if Ed25519PrivateKey else None
        self.receipts = {}
    @property
    def public_key(self):
        return self._key.public_key() if self._key else None
    def book(self, user_id, user_name, facility, hours=1, fee=20):
        bid = str(secrets.randbelow(90000000)+10000000)
        start = datetime.now().replace(minute=0, second=0, microsecond=0)
        receipt = {"booking_id": bid, "user_id": user_id, "user_name": user_name,
            "title": "Sport & Exercise", "facility": facility, "hours": hours,
            "fee": fee, "paid_by": "PE Coupon",
            "start": start.isoformat(), "end": (start+timedelta(hours=hours)).isoformat(),
            "barcode": bid}
        payload = json.dumps(receipt, sort_keys=True).encode()
        receipt["signature"] = self._key.sign(payload).hex() if self._key else ""
        self.receipts[bid] = receipt
        return receipt

def verify_receipt(receipt, public_key):
    if public_key is None or not receipt.get("signature"):
        return False
    body = {k: v for k, v in receipt.items() if k != "signature"}
    try:
        public_key.verify(bytes.fromhex(receipt["signature"]),
                          json.dumps(body, sort_keys=True).encode())
        return True
    except Exception:
        return False

def mm_points(receipt, claimed_ids, daily_total=0.0):
    """0.5 point per hour, daily cap 2, once per booking ID."""
    if receipt["booking_id"] in claimed_ids:
        return 0.0
    return max(0.0, min(0.5 * receipt.get("hours", 1), 2.0 - daily_total))


def check_in(receipt, student_id, checked_in):
    """Each teammate checks in individually; points only after check-in."""
    key = (receipt["booking_id"], student_id.strip().lower())
    if key in checked_in:
        return 0.0, "already checked in"
    checked_in.add(key)
    return mm_points(receipt, set()), "checked in"
