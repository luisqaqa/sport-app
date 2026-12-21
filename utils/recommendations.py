"""Rule-based fitness recommendations (transparent, not AI)."""


def generate_fitness_advice(fitness_level):
    """Return (level_label, advice) for a 1-10 fitness level."""
    if not 1 <= fitness_level <= 10:
        raise ValueError("fitness_level must be between 1 and 10")
    if fitness_level <= 3:
        return "初階", "建議由輕量運動開始，例如散步、伸展或瑜伽體驗班，逐步提升強度，加油！"
    if fitness_level <= 7:
        return "中階", "可以嘗試團體運動、晨跑小組或游泳訓練，保持恆常運動習慣！"
    return "進階", "你體能好好，可以挑戰登山遠足、戶外單車團或社區籃球比賽。記得注意安全同休息！"
