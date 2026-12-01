import heapq
import time
# Sample parcels: (id, destination, weight, value, deadline)
parcels = [
    ("P1", "A", 6, 50, 2),
    ("P2", "B", 8, 70, 1),
    ("P3", "C", 5, 40, 3),
    ("P4", "D", 7, 60, 2),
]

# Delivery graph: node -> {neighbor: distance_km}
graph = {
    "Hub": {"A": 4, "B": 7, "C": 6},
    "A": {"Hub": 4, "B": 3, "D": 5},
    "B": {"Hub": 7, "A": 3, "D": 2},
    "C": {"Hub": 6, "D": 4},
    "D": {"A": 5, "B": 2, "C": 4},
}

van_capacity = 15

print("Parcels loaded:", len(parcels))
for p in parcels:
    print(" ", p)

print("\nDelivery points:", list(graph.keys()))
print("Van capacity:", van_capacity)

def sort_parcels(parcel_list):
    # Sort by deadline ascending (index 4), then value descending (-index 3)
    return sorted(parcel_list, key=lambda p: (p[4], -p[3]))


def knapsack_dp(parcel_list, capacity):
    n = len(parcel_list)
    # dp[i][w] = max value using first i parcels with weight limit w
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        _, _, weight, value, _ = parcel_list[i - 1]
        for w in range(capacity + 1):
            if weight <= w:
                dp[i][w] = max(dp[i - 1][w], value + dp[i - 1][w - weight])
            else:
                dp[i][w] = dp[i - 1][w]

    # Backtrack to find selected parcels
    selected = []
    w = capacity
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            parcel = parcel_list[i - 1]
            selected.append(parcel)
            w -= parcel[2]

    selected.reverse()
    return dp[n][capacity], selected


sorted_parcels = sort_parcels(parcels)
print("\n--- Sorted Parcels (by deadline, then value) ---")
for p in sorted_parcels:
    print(" ", p)

max_val, selected_parcels = knapsack_dp(sorted_parcels, van_capacity)
total_wt = sum(p[2] for p in selected_parcels)

print("\n--- Selected Parcels for Van (DP Knapsack) ---")
for p in selected_parcels:
    print(" ", p)
print(f"Total Weight: {total_wt}/{van_capacity} | Max Value: {max_val}")

def dijkstra(g, start):
    dist = {node: float("inf") for node in g}
    parent = {node: None for node in g}
    dist[start] = 0
    pq = [(0, start)]

    while pq:
        curr_d, u = heapq.heappop(pq)
        if curr_d > dist[u]:
            continue
        for v, w in g[u].items():
            nd = curr_d + w
            if nd < dist[v]:
                dist[v] = nd
                parent[v] = u
                heapq.heappush(pq, (nd, v))

    return dist, parent


def get_path(parent, start, target):
    path = []
    curr = target
    while curr is not None:
        path.append(curr)
        curr = parent[curr]
    path.reverse()
    return path if path and path[0] == start else []


def nearest_neighbor_route(g, start, targets):
    unvisited = list(dict.fromkeys(targets))
    curr = start
    route_stops = [start]
    full_path = [start]
    total_distance = 0

    while unvisited:
        dist, parent = dijkstra(g, curr)
        nearest = min(unvisited, key=lambda node: dist[node])
        leg_path = get_path(parent, curr, nearest)
        total_distance += dist[nearest]
        route_stops.append(nearest)
        full_path.extend(leg_path[1:])
        unvisited.remove(nearest)
        curr = nearest

    # Return to start hub
    dist, parent = dijkstra(g, curr)
    back_path = get_path(parent, curr, start)
    total_distance += dist[start]
    route_stops.append(start)
    full_path.extend(back_path[1:])

    return route_stops, full_path, total_distance


target_cities = [p[1] for p in selected_parcels]
stops, full_path, total_dist = nearest_neighbor_route(graph, "Hub", target_cities)

print("\n--- Delivery Route (Dijkstra + Nearest Neighbor) ---")
print("Stop sequence:", " -> ".join(stops))
print("Full graph path:", " -> ".join(full_path))
print("Total distance:", total_dist, "km")

import random


def generate_test_case(n_parcels, n_nodes, seed=42):
    rng = random.Random(seed)
    nodes = ["Hub"] + [f"N{i}" for i in range(1, n_nodes)]
    g = {node: {} for node in nodes}

    # Ensure connectivity with a spanning backbone + extra random edges
    for i in range(1, len(nodes)):
        prev = nodes[rng.randint(0, i - 1)]
        curr = nodes[i]
        d = rng.randint(2, 15)
        g[prev][curr] = d
        g[curr][prev] = d

    extra_edges = n_nodes * 2
    for _ in range(extra_edges):
        u = rng.choice(nodes)
        v = rng.choice(nodes)
        if u != v and v not in g[u]:
            d = rng.randint(2, 20)
            g[u][v] = d
            g[v][u] = d

    test_parcels = []
    for idx in range(1, n_parcels + 1):
        dest = rng.choice(nodes[1:])
        wt = rng.randint(1, 10)
        val = rng.randint(10, 100)
        dl = rng.randint(1, 10)
        test_parcels.append((f"P{idx}", dest, wt, val, dl))

    return test_parcels, g, 30


print("\n--- Performance / Runtime Testing ---")
for n in [5, 15, 30, 60]:
    p_test, g_test, cap_test = generate_test_case(n, max(6, n // 2 + 2))

    t0 = time.perf_counter()
    s_p = sort_parcels(p_test)
    t1 = time.perf_counter()

    _, sel_p = knapsack_dp(s_p, cap_test)
    t2 = time.perf_counter()

    dests = [p[1] for p in sel_p]
    nearest_neighbor_route(g_test, "Hub", dests)
    t3 = time.perf_counter()

    print(
        f"N={n:2d} | Sort: {(t1-t0)*1000:6.3f} ms | "
        f"DP Knapsack: {(t2-t1)*1000:6.3f} ms | "
        f"Route: {(t3-t2)*1000:6.3f} ms"
    )

import matplotlib.pyplot as plt

sizes = [5, 15, 30, 60]
sort_ms, dp_ms, route_ms = [], [], []

for n in sizes:
    p_test, g_test, cap_test = generate_test_case(n, max(6, n // 2 + 2))

    t0 = time.perf_counter()
    s_p = sort_parcels(p_test)
    t1 = time.perf_counter()

    _, sel_p = knapsack_dp(s_p, cap_test)
    t2 = time.perf_counter()

    dests = [p[1] for p in sel_p]
    nearest_neighbor_route(g_test, "Hub", dests)
    t3 = time.perf_counter()

    sort_ms.append((t1 - t0) * 1000)
    dp_ms.append((t2 - t1) * 1000)
    route_ms.append((t3 - t2) * 1000)

plt.figure(figsize=(8, 5))
plt.plot(sizes, sort_ms, marker="o", label="Sorting")
plt.plot(sizes, dp_ms, marker="s", label="0/1 Knapsack (DP)")
plt.plot(sizes, route_ms, marker="^", label="Dijkstra + Nearest Neighbor")
plt.title("Mini-Courier Planner: Runtime vs Input Size")
plt.xlabel("Number of Parcels (N)")
plt.ylabel("Execution Time (ms)")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig("runtime_chart.png")
print("\nSaved chart: runtime_chart.png")    