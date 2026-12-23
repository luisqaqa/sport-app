from utils.virtual_booking import VirtualBookingSystem, check_in, mm_points, verify_receipt


def test_receipt_signed_and_verified():
    system = VirtualBookingSystem()
    receipt = system.book("s000000", "Demo Student", "Half Basketball Court A")
    assert verify_receipt(receipt, system.public_key)
    tampered = dict(receipt, fee=0)
    assert not verify_receipt(tampered, system.public_key)


def test_points_require_verification_and_block_duplicates():
    system = VirtualBookingSystem()
    receipt = system.book("s1", "A", "Badminton Court 1", hours=2)
    assert mm_points(receipt, set(), verified=False) == 0.0
    assert mm_points(receipt, set(), role="participant", verified=True) == 1.0
    assert mm_points(receipt, set(), role="leader", verified=True) == 2.0
    assert mm_points(receipt, {receipt["booking_id"]}, verified=True) == 0.0


def test_check_in_once_per_student():
    system = VirtualBookingSystem()
    receipt = system.book("s1", "A", "Badminton Court 1", hours=2)
    seen = set()
    assert check_in(receipt, "s1", seen, public_key=system.public_key)[0] == 1.0
    assert check_in(receipt, "s1", seen, public_key=system.public_key)[0] == 0.0
    assert check_in(receipt, "s2", seen, public_key=system.public_key)[0] == 1.0
    tampered = dict(receipt, hours=4)
    assert check_in(tampered, "s3", set(), public_key=system.public_key)[0] == 0.0
