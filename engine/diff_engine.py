class VersionDiffEngine:
    SIGNIFICANCE_THRESHOLD = 0.25

    @classmethod
    def compare_versions(cls, old_wp: dict, new_wp: dict):
        is_significant = False
        deltas = {}

        all_ops = set(old_wp.keys()).union(set(new_wp.keys()))
        for op in all_ops:
            old_v = old_wp.get(op, 0.0)
            new_v = new_wp.get(op, 0.0)
            diff = round(new_v - old_v, 4)
            deltas[op] = diff

            if abs(diff) >= cls.SIGNIFICANCE_THRESHOLD:
                is_significant = True

        return is_significant, deltas