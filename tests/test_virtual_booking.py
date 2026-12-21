from utils.virtual_booking import VirtualBookingSystem, verify_receipt, mm_points
def test_receipt_signed_and_verified():
    s=VirtualBookingSystem(); r=s.book("s000000","Demo Student","Half Basketball Court A")
    assert verify_receipt(r, s.public_key)
    r2=dict(r, fee=0); assert not verify_receipt(r2, s.public_key)
def test_points_cap_and_duplicate():
    s=VirtualBookingSystem(); r=s.book("s1","A","Badminton Court 1",hours=2)
    assert mm_points(r,set())==1.0
    assert mm_points(r,{r["booking_id"]})==0.0
    assert abs(mm_points(r,set(),daily_total=1.8)-0.2)<1e-9
from utils.virtual_booking import check_in
def test_check_in_once_per_student():
    s=VirtualBookingSystem(); r=s.book("s1","A","Badminton Court 1",hours=2)
    seen=set(); assert check_in(r,"s1",seen)[0]==1.0
    assert check_in(r,"s1",seen)[0]==0.0
    assert check_in(r,"s2",seen)[0]==1.0
