
from typing import List, Tuple
import math


def _pad_matrix(matrix: List[List[float]], pad_value: float = 0.0) -> Tuple[List[List[float]], int, int]: 
    rows = len(matrix)
    cols = len(matrix[0]) if rows else 0
    n = max(rows, cols)
    square = [row + [pad_value]*(n - cols) for row in matrix]
    for _ in range(n - rows):
        square.append([pad_value]*n)
    return square, rows, cols

def _hungarian(cost: List[List[float]]):
    n = len(cost)
    u = [0.0]*(n+1)
    v = [0.0]*(n+1)
    p = [0]*(n+1)
    way = [0]*(n+1)
    for i in range(1, n+1):
        p[0] = i
        j0 = 0
        minv = [float("inf")]*(n+1)
        used = [False]*(n+1)
        while True:
            used[j0] = True
            i0 = p[j0]
            delta = float("inf")
            j1 = 0
            for j in range(1, n+1):
                if not used[j]:
                    cur = cost[i0-1][j-1] - u[i0] - v[j]
                    if cur < minv[j]:
                        minv[j] = cur
                        way[j] = j0
                    if minv[j] < delta:
                        delta = minv[j]
                        j1 = j
            for j in range(0, n+1):
                if used[j]:
                    u[p[j]] += delta
                    v[j] -= delta
                else:
                    minv[j] -= delta
            j0 = j1
            if p[j0] == 0:
                break
        while True:
            j1 = way[j0]
            p[j0] = p[j1]
            j0 = j1
            if j0 == 0:
                break
    assignment = [-1]*n
    for j in range(1, n+1):
        if p[j] > 0:
            assignment[p[j]-1] = j-1
    total_cost = sum(cost[i][assignment[i]] for i in range(n))
    return assignment, total_cost

def solve_assignment(matrix: List[List[float]], mode: str = "min"):
    if not matrix or not matrix[0]:
        return {"assignment": [], "objective": 0.0, "rows": 0, "cols": 0, "mode": mode}
    rows, cols = len(matrix), len(matrix[0])
    if mode.lower().startswith("max"):
        max_val = max(max(row) for row in matrix)
        cost_rect = [[max_val - x for x in row] for row in matrix]
    else:
        cost_rect = [row[:] for row in matrix]
    square, r0, c0 = _pad_matrix(cost_rect, pad_value=0.0)
    ass_sq, _ = _hungarian(square)
    pairs = []
    objective = 0.0
    for i in range(r0):
        j = ass_sq[i]
        if j < c0:
            pairs.append((i, j, matrix[i][j]))
            objective += matrix[i][j]
    return {"assignment": pairs, "objective": objective, "rows": rows, "cols": cols, "mode": mode.lower()}
