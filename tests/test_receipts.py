from utils.receipts import award_points_for_signed_receipt
from utils.virtual_booking import VirtualBookingSystem


def test_signed_receipt_awards_role_points():
    system = VirtualBookingSystem()
    receipt = system.book("user001", "Demo", "Half Basketball Court A")
    points, verified = award_points_for_signed_receipt(
        receipt, system.public_key, role="participant", expected_user_id="user001"
    )
    assert verified is True
    assert points == 1

    leader_points, leader_ok = award_points_for_signed_receipt(
        receipt, system.public_key, role="leader", expected_user_id="user001"
    )
    assert leader_ok is True
    assert leader_points == 2


def test_tampered_or_unsigned_receipt_earns_nothing():
    system = VirtualBookingSystem()
    receipt = system.book("user001", "Demo", "Badminton Court 1")

    tampered = dict(receipt, fee=0)
    points, verified = award_points_for_signed_receipt(
        tampered, system.public_key, role="leader", expected_user_id="user001"
    )
    assert verified is False
    assert points == 0

    unsigned = dict(receipt)
    unsigned.pop("signature")
    points, verified = award_points_for_signed_receipt(
        unsigned, system.public_key, role="participant", expected_user_id="user001"
    )
    assert verified is False
    assert points == 0


def test_wrong_key_or_user_mismatch_is_rejected():
    issuer = VirtualBookingSystem()
    other = VirtualBookingSystem()
    receipt = issuer.book("user001", "Demo", "Volleyball Court")

    points, verified = award_points_for_signed_receipt(
        receipt, other.public_key, role="participant", expected_user_id="user001"
    )
    assert verified is False
    assert points == 0

    points, verified = award_points_for_signed_receipt(
        receipt, issuer.public_key, role="participant", expected_user_id="user999"
    )
    assert verified is False
    assert points == 0


def test_duplicate_claim_earns_nothing():
    system = VirtualBookingSystem()
    receipt = system.book("user001", "Demo", "Pickleball Court")
    points, verified = award_points_for_signed_receipt(
        receipt,
        system.public_key,
        role="enabler",
        claimed_ids={receipt["booking_id"]},
        expected_user_id="user001",
    )
    assert verified is True
    assert points == 0
