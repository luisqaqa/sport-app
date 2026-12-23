"""Award MM Points only after a booking receipt signature is verified."""
from utils.mm_points import points_from_receipt
from utils.virtual_booking import verify_receipt


def receipt_booking_id(receipt):
    if not receipt:
        return ""
    return str(receipt.get("booking_id") or receipt.get("receipt_ref") or "").strip()


def award_points_for_signed_receipt(
    receipt,
    public_key,
    role="participant",
    claimed_ids=None,
    expected_user_id=None,
):
    """Verify the Ed25519 signature, then apply the MM Points rules.

    Returns ``(points, verified)``. Unverified, tampered, mismatched, or
    already-claimed receipts earn 0. ``verified=True`` is never assumed.
    """
    claimed_ids = claimed_ids or set()
    booking_id = receipt_booking_id(receipt)
    already_claimed = bool(booking_id) and booking_id in claimed_ids
    verified = bool(receipt) and verify_receipt(receipt, public_key)
    if verified and expected_user_id is not None:
        receipt_user = str(receipt.get("user_id") or "").strip().lower()
        verified = receipt_user == str(expected_user_id).strip().lower()
    points = points_from_receipt(role, verified=verified, already_claimed=already_claimed)
    return points, verified
