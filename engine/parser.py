import ast
import os
import re

class CodeAnalyzer:
    def __init__(self, extract_path: str):
        self.extract_path = extract_path
        self.ops_count = {
            "search": 0,
            "insert": 0,
            "delete": 0,
            "update": 0,
            "range_query": 0,
            "priority": 0
        }
        self.detected_ds = set()
        self.detected_language = "Unknown"
        self._lang_counts = {}
        self.file_analysis = []

    def analyze(self):
        aggregate_ds = set()
        for root, _, files in os.walk(self.extract_path):
            for file in files:
                ext = os.path.splitext(file)[1].lower()
                file_path = os.path.join(root, file)
                previous_ops = dict(self.ops_count)
                self.detected_ds = set()

                if ext == '.py':
                    self._lang_counts['Python'] = self._lang_counts.get('Python', 0) + 1
                    self._parse_python(file_path)
                elif ext in ['.java', '.cpp', '.hpp', '.c', '.h', '.js', '.ts']:
                    lang_map = {
                        '.java': 'Java',
                        '.cpp': 'C++',
                        '.hpp': 'C++',
                        '.js': 'JavaScript',
                        '.ts': 'TypeScript'
                    }
                    lang_name = lang_map.get(ext, 'C/C++')
                    self._lang_counts[lang_name] = self._lang_counts.get(lang_name, 0) + 1
                    self._parse_generic_regex(file_path)

                if ext in ['.py', '.java', '.cpp', '.hpp', '.c', '.h', '.js', '.ts']:
                    relative_path = os.path.relpath(file_path, self.extract_path).replace(os.sep, '/')
                    file_data_structures = set(self.detected_ds)
                    aggregate_ds.update(file_data_structures)
                    self.detected_ds = aggregate_ds
                    self.file_analysis.append({
                        "path": relative_path,
                        "data_structures": sorted(file_data_structures),
                        "operations": {
                            operation: self.ops_count[operation] - previous_ops[operation]
                            for operation in self.ops_count
                        },
                    })

        if self._lang_counts:
            self.detected_language = max(self._lang_counts, key=self._lang_counts.get)

        self.detected_ds = aggregate_ds
        return self.ops_count, list(self.detected_ds), self.detected_language

    def _parse_python(self, file_path: str):
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            code = f.read()

        if "dict(" in code or "{" in code: self.detected_ds.add("HashTable/Dict")
        if "list(" in code or "[" in code: self.detected_ds.add("Array/List")
        if "set(" in code: self.detected_ds.add("HashSet")
        if "heapq" in code: self.detected_ds.add("Min/Max Heap")

        try:
            tree = ast.parse(code)
            for node in ast.walk(tree):
                if isinstance(node, (ast.For, ast.While)):
                    self.ops_count["search"] += 1
                elif isinstance(node, ast.Subscript):
                    self.ops_count["search"] += 1
                elif isinstance(node, ast.Call):
                    if isinstance(node.func, ast.Attribute):
                        attr = node.func.attr.lower()
                        if attr in ['append', 'add', 'insert', 'push']:
                            self.ops_count["insert"] += 1
                        elif attr in ['remove', 'pop', 'delete', 'discard']:
                            self.ops_count["delete"] += 1
                        elif attr in ['sort', 'sorted']:
                            self.ops_count["range_query"] += 1
                        elif attr in ['heappush', 'heappop']:
                            self.ops_count["priority"] += 1
        except Exception:
            pass

    def _parse_generic_regex(self, file_path: str):
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            text = f.read()

            # Data structure detection
            if re.search(r'\b(std::map|HashMap|Map|dict)\b', text): self.detected_ds.add("HashTable/Map")
            if re.search(r'\b(std::vector|ArrayList|List)\b', text): self.detected_ds.add("Array/Vector")
            if re.search(r'\b(std::set|HashSet|Set)\b', text): self.detected_ds.add("Set")
            if re.search(r'\b(PriorityQueue|std::priority_queue)\b', text): self.detected_ds.add("PriorityQueue/Heap")

            # Operations count pattern matching
            self.ops_count["search"] += len(re.findall(r'\.find|\.get|\.contains|for\s*\(', text))
            self.ops_count["insert"] += len(re.findall(r'\.add|\.insert|\.put|\.push|\.push_back', text))
            self.ops_count["delete"] += len(re.findall(r'\.remove|\.delete|\.pop|\.erase', text))
            self.ops_count["update"] += len(re.findall(r'\b(update\w*|set\w*)\s*\(|\b(status|price|quantity)\s*=', text, re.IGNORECASE))
            self.ops_count["range_query"] += len(re.findall(r'\.subList|\.between|WHERE|\.sort', text, re.IGNORECASE))
            self.ops_count["priority"] += len(re.findall(r'\.peek|\.poll|\.top', text))