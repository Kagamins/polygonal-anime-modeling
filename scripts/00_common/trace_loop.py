"""Trace intended interior edge loops on an authored polygon cage, before tessellation."""
from collections import Counter, defaultdict


class CageLoops:
    """Index ordered face corners once. Use vertex indices from the same mesh stage."""

    def __init__(self, faces):
        self.fans = defaultdict(list)
        for face in faces:
            face = tuple(map(int, face))
            if len(face) < 3 or len(set(face)) != len(face):
                raise ValueError(f"Invalid polygon {face}")
            for i, v in enumerate(face):
                self.fans[v].append((face[i-1], face[(i+1) % len(face)], len(face)))

    def _next(self, previous, v):
        # The continuing edge shares no face at v with the incoming edge.
        fan = self.fans.get(v, ())
        counts = Counter(n for a, b, _ in fan for n in (a, b))
        if previous not in counts:
            raise ValueError(f"No edge {previous} -> {v}")
        if any(c != 2 for c in counts.values()):
            raise ValueError(f"Boundary or non-manifold edge at vertex {v}")
        if len(counts) != 4:
            raise ValueError(f"Pole at vertex {v}, valence {len(counts)}")
        if any(size != 4 for _, _, size in fan):
            raise ValueError(f"Non-quad at vertex {v}")
        if len({frozenset((a, b)) for a, b, _ in fan}) != 4:
            raise ValueError(f"Disconnected or repeated fan at vertex {v}")
        if Counter(a for a, _, _ in fan) != Counter(b for _, b, _ in fan):
            raise ValueError(f"Inconsistent winding at vertex {v}")
        adjacent = {n for a, b, _ in fan if previous in (a, b) for n in (a, b)}
        opposite, = set(counts) - adjacent
        return opposite

    def trace(self, start, second):
        """Return the ordered loop without a repeated start, or identify the first stop."""
        path = [start]
        seen = {start}
        v = second
        while v != start:
            if v in seen:
                raise ValueError(f"Loop revisits vertex {v} before returning to {start}")
            seen.add(v)
            following = self._next(path[-1], v)
            path.append(v)
            v = following
        if len(path) < 3 or self._next(path[-1], start) != second:
            raise ValueError(f"Loop does not close through the starting edge {start} -> {second}")
        return path

    def check(self, intended):
        """Require the same ordered path the builder planned, including through the seam."""
        ring = list(map(int, intended))
        if len(ring) < 3 or len(set(ring)) != len(ring):
            raise ValueError("Supply a simple ring without repeating its start")
        actual = self.trace(*ring[:2])
        if actual != ring:
            raise ValueError(f"Expected loop {ring}, traced {actual}")
        return actual
