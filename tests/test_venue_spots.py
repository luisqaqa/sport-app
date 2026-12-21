from utils.venue_spots import can_reserve, spots_left
def test_open(): assert can_reserve(10, 3)
def test_full(): assert not can_reserve(10, 10)
def test_left(): assert spots_left(10, 12) == 0
