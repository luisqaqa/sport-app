ROLE_POINTS = {"leader": 2, "enabler": 2, "participant": 1}
def points_for_role(role):
    return ROLE_POINTS.get(role.lower(), 0)
def total_points(activities):
    return sum(points_for_role(r) for r in activities)
def points_from_receipt(role, verified, already_claimed=False):
    if not verified or already_claimed:
        return 0
    return points_for_role(role)
