"""Activities table: common and joint activities, name unique."""
COMMON_ACTIVITIES = ["社區籃球比賽","晨跑小組","瑜伽體驗班","羽毛球友誼賽",
                     "戶外單車團","游泳訓練班","登山遠足"]

def classify(name, joint_names=()):
    return "joint" if name in joint_names else "common"

def dedupe(names):
    """Remove duplicates, keep order, strip whitespace."""
    seen, out = set(), []
    for n in names:
        k = n.strip()
        if k and k not in seen:
            seen.add(k); out.append(k)
    return out
