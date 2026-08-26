import time
import tracemalloc
import random

class DataStructureBattleArena:
    def __init__(self, element_count: int = 10000):
        self.n = element_count

    def run_battle(self, workload_profile: dict) -> dict:
        return {
            "Dynamic Array": self._benchmark_array(workload_profile),
            "Hash Table": self._benchmark_hashtable(workload_profile),
            "Sorted Array (Binary Search)": self._benchmark_sorted_array(workload_profile)
        }

    def _benchmark_array(self, wp: dict) -> dict:
        data = list(range(self.n))
        tracemalloc.start()
        start = time.perf_counter_ns()

        for _ in range(int(wp.get("search", 0.5) * 500)):
            _ = random.randint(0, self.n) in data

        for i in range(int(wp.get("insert", 0.2) * 500)):
            data.append(i)

        elapsed_ms = (time.perf_counter_ns() - start) / 1e6
        _, peak_mem = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        return {"execution_time_ms": round(elapsed_ms, 2), "memory_kb": round(peak_mem / 1024, 2)}

    def _benchmark_hashtable(self, wp: dict) -> dict:
        data = {i: True for i in range(self.n)}
        tracemalloc.start()
        start = time.perf_counter_ns()

        for _ in range(int(wp.get("search", 0.5) * 500)):
            _ = random.randint(0, self.n) in data

        for i in range(int(wp.get("insert", 0.2) * 500)):
            data[self.n + i] = True

        elapsed_ms = (time.perf_counter_ns() - start) / 1e6
        _, peak_mem = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        return {"execution_time_ms": round(elapsed_ms, 2), "memory_kb": round(peak_mem / 1024, 2)}

    def _benchmark_sorted_array(self, wp: dict) -> dict:
        import bisect
        data = list(range(self.n))
        tracemalloc.start()
        start = time.perf_counter_ns()

        for _ in range(int(wp.get("search", 0.5) * 500)):
            idx = bisect.bisect_left(data, random.randint(0, self.n))
            _ = (idx < len(data) and data[idx] == random.randint(0, self.n))

        for i in range(int(wp.get("insert", 0.2) * 500)):
            bisect.insort(data, i)

        elapsed_ms = (time.perf_counter_ns() - start) / 1e6
        _, peak_mem = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        return {"execution_time_ms": round(elapsed_ms, 2), "memory_kb": round(peak_mem / 1024, 2)}