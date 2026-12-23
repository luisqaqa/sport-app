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

def mm_points(receipt, claimed_ids, role="participant", verified=False):
    """MM Points for a booking receipt.

    Same rule as the rest of MoveMate: participant 1 point, enabler or
    leader 2 points per verified session. Unverified or duplicate
    receipts earn 0. Callers must pass the result of signature
    verification; this function does not assume the receipt is valid.
    """
    from utils.mm_points import points_from_receipt

    booking_id = str((receipt or {}).get("booking_id") or "")
    already_claimed = bool(booking_id) and booking_id in (claimed_ids or set())
    return float(points_from_receipt(role, verified=verified, already_claimed=already_claimed))


def check_in(receipt, student_id, checked_in, public_key=None, role="participant"):
    """Each teammate checks in individually; points only after a verified receipt."""
    if not verify_receipt(receipt, public_key):
        return 0.0, "receipt signature invalid"
    key = (receipt["booking_id"], student_id.strip().lower())
    if key in checked_in:
        return 0.0, "already checked in"
    checked_in.add(key)
    return mm_points(receipt, set(), role=role, verified=True), "checked in"
