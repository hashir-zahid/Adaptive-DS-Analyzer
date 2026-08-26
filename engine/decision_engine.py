class DSRecommendationEngine:
    def __init__(self, ops_count: dict):
        self.ops_count = ops_count
        self.total_ops = sum(ops_count.values()) or 1
        self.workload_profile = {
            k: round(v / self.total_ops, 4) for k, v in ops_count.items()
        }

    def evaluate_recommendations(self):
        recommendations = {}
        wp = self.workload_profile

        if wp.get("search", 0) >= 0.40 and wp.get("range_query", 0) < 0.15:
            recommendations["Direct Lookup / Key-Value"] = {
                "recommended": "Hash Table / Dictionary",
                "time_complexity": "Average O(1), Worst O(n)",
                "space_complexity": "O(n)",
                "rationale": f"High search volume ({int(wp.get('search', 0)*100)}% of operations) favors constant-time lookups.",
                "alternatives": ["Balanced Binary Search Tree", "Trie"]
            }

        if wp.get("range_query", 0) >= 0.15 or (wp.get("search", 0) >= 0.25 and wp.get("range_query", 0) >= 0.10):
            recommendations["Ordered Data & Range Queries"] = {
                "recommended": "B-Tree / Red-Black Tree",
                "time_complexity": "O(log n) Search, Insert, and Range Scan",
                "space_complexity": "O(n)",
                "rationale": "Noticeable range/sort query workload requires key order, which Hash Tables do not support.",
                "alternatives": ["SkipList", "Sorted Array"]
            }

        if wp.get("priority", 0) >= 0.10:
            recommendations["Priority Processing"] = {
                "recommended": "Min/Max Binary Heap",
                "time_complexity": "O(1) Top Read, O(log n) Insert/Delete",
                "space_complexity": "O(n)",
                "rationale": "Priority-focused workload pattern detected in call signatures.",
                "alternatives": ["Fibonacci Heap", "Ordered Vector"]
            }

        if not recommendations:
            recommendations["General Storage"] = {
                "recommended": "Dynamic Array / Vector",
                "time_complexity": "O(1) Random Index Access, O(n) Linear Search",
                "space_complexity": "O(n)",
                "rationale": "Balanced or low-intensity operation distribution defaults to linear dynamic arrays.",
                "alternatives": ["Doubly Linked List"]
            }

        return self.workload_profile, recommendations