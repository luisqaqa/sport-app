def can_reserve(capacity, reserved_count):
    return reserved_count < capacity
def spots_left(capacity, reserved_count):
    return max(capacity - reserved_count, 0)
