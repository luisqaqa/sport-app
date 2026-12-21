from utils.mm_points import points_for_role, total_points, points_from_receipt
def test_participant(): assert points_for_role("participant") == 1
def test_enabler(): assert points_for_role("enabler") == 2
def test_leader(): assert points_for_role("leader") == 2
def test_total(): assert total_points(["participant","participant","leader"]) == 4
def test_unknown(): assert points_for_role("guest") == 0
def test_receipt_verified(): assert points_from_receipt("participant", True) == 1
def test_receipt_unverified(): assert points_from_receipt("leader", False) == 0
def test_receipt_double_claim(): assert points_from_receipt("leader", True, True) == 0
