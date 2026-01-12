import random
import math
import statistics
from dataclasses import dataclass
from typing import List, Tuple, Set
import matplotlib.pyplot as plt

Y_MIN = 1
Y_MAX = 15
CHUNK = 16

VEIN_SIZE_MIN = 3
VEIN_SIZE_MAX = 8
P_VEIN_PER_CHUNK = 1

Z_TUNNEL = 8

Pos3D = Tuple[int, int, int]

DIAMONDS_PER_100K_BY_Y = {
    1: 40,
    2: 85,
    3: 115,
    4: 155,
    5: 180,
    6: 165,
    7: 185,
    8: 190,
    9: 185,
    10: 192,
    11: 180,
    12: 170,
    13: 150,
    14: 80,
    15: 10,
}

DEPTH_LEVELS = list(range(Y_MIN, Y_MAX + 1))
DEPTH_WEIGHTS = [DIAMONDS_PER_100K_BY_Y[y] for y in DEPTH_LEVELS]


def hoeffding_required_n(eps: float, delta: float) -> int:
    return math.ceil(math.log(2.0 / delta) / (2.0 * eps * eps))


def hoeffding_eps(n: int, delta: float) -> float:
    return math.sqrt(math.log(2.0 / delta) / (2.0 * n))


def choose_center_y_weighted(rng: random.Random) -> int:
    return rng.choices(DEPTH_LEVELS, weights=DEPTH_WEIGHTS, k=1)[0]


def random_neighbor_3d(p: Pos3D, rng: random.Random) -> Pos3D:
    x, y, z = p
    dx, dy, dz = rng.choice([
        (1, 0, 0), (-1, 0, 0),
        (0, 1, 0), (0, -1, 0),
        (0, 0, 1), (0, 0, -1),
    ])
    return x + dx, y + dy, z + dz


def generate_vein_in_chunk_3d(chunk_x: int, chunk_z: int, rng: random.Random) -> Set[Pos3D]:
    if rng.random() > P_VEIN_PER_CHUNK:
        return set()

    base_x = chunk_x * CHUNK
    base_z = chunk_z * CHUNK

    cx = base_x + rng.randrange(CHUNK)
    cz = base_z + rng.randrange(CHUNK)

    center_y = choose_center_y_weighted(rng)
    size = rng.randint(VEIN_SIZE_MIN, VEIN_SIZE_MAX)

    vein: Set[Pos3D] = {(cx, center_y, cz)}

    while len(vein) < size:
        seed = rng.choice(tuple(vein))
        x, y, z = random_neighbor_3d(seed, rng)

        if not (base_x <= x < base_x + CHUNK):
            continue
        if not (base_z <= z < base_z + CHUNK):
            continue
        if not (Y_MIN <= y <= Y_MAX):
            continue

        vein.add((x, y, z))

    return vein


def connected_components_3d(positions: Set[Pos3D]) -> List[Set[Pos3D]]:
    pos_set = set(positions)
    comps: List[Set[Pos3D]] = []
    visited: Set[Pos3D] = set()

    def neigh(p: Pos3D) -> List[Pos3D]:
        x, y, z = p
        return [
            (x + 1, y, z), (x - 1, y, z),
            (x, y + 1, z), (x, y - 1, z),
            (x, y, z + 1), (x, y, z - 1)
        ]

    for p in pos_set:
        if p in visited:
            continue
        stack = [p]
        comp: Set[Pos3D] = set()
        visited.add(p)
        while stack:
            cur = stack.pop()
            comp.add(cur)
            for nb in neigh(cur):
                if nb in pos_set and nb not in visited:
                    visited.add(nb)
                    stack.append(nb)
        comps.append(comp)

    return comps


@dataclass(frozen=True)
class Tunnel:
    length: int
    floor_y: int
    z: int = Z_TUNNEL


def is_visible_from_tunnel_3d(ore: Pos3D, t: Tunnel) -> bool:
    x, y, z = ore
    L = t.length
    y0 = t.floor_y
    zt = t.z

    if not (0 <= x < L):
        return False

    if y in (y0, y0 + 1) and (zt - 2) <= z <= (zt + 2):
        return True

    if z == zt and y in (y0 - 1, y0 + 2):
        return True

    return False


@dataclass
class RunResult:
    found_any: bool
    diamonds_found: int
    veins_hit: int


def simulate_one_run(t: Tunnel, rng: random.Random) -> RunResult:
    if t.length <= 0:
        return RunResult(False, 0, 0)

    chunk_x0 = 0 // CHUNK
    chunk_x1 = (t.length - 1) // CHUNK
    chunk_z = t.z // CHUNK  # with z=8, this is 0

    total_diamonds = 0
    veins_hit = 0

    for cx in range(chunk_x0, chunk_x1 + 1):
        vein = generate_vein_in_chunk_3d(cx, chunk_z, rng)
        if not vein:
            continue

        if any(is_visible_from_tunnel_3d(p, t) for p in vein):
            comps = connected_components_3d(vein)
            for comp in comps:
                if any(is_visible_from_tunnel_3d(p, t) for p in comp):
                    total_diamonds += len(comp)
                    veins_hit += 1

    return RunResult(total_diamonds > 0, total_diamonds, veins_hit)


def run_monte_carlo(t: Tunnel, runs: int, seed: int, delta: float) -> None:
    rng = random.Random(seed)

    found = 0
    diamonds_list: List[int] = []
    p_running: List[float] = []

    for i in range(1, runs + 1):
        res = simulate_one_run(t, rng)
        if res.found_any:
            found += 1
        diamonds_list.append(res.diamonds_found)
        p_running.append(found / i)

    p_hat = found / runs
    eps_bound = hoeffding_eps(runs, delta)

    mean_d = statistics.mean(diamonds_list)

    print("\n=== Tunnel Monte Carlo (3D) ===")
    print(f"Tunnel: length={t.length}, height=2, floor_y={t.floor_y}, z={t.z}")
    print(f"Runs (n): {runs}, seed: {seed}")
    print(f"Estimated p = P(find >=1 diamond): {p_hat:.4f}")
    print(f"Hoeffding: eps <= {eps_bound:.4f} with delta={delta} (confidence {1 - delta:.3f})")
    print(f"Mean diamonds per tunnel E[X] (sample mean): {mean_d:.3f}")
    print(f"Share of runs with 0 diamonds: {diamonds_list.count(0) / runs:.4f}")

    plt.figure()
    plt.plot(range(1, runs + 1), p_running)
    plt.xlabel("Simulation count")
    plt.ylabel("Running estimate of P(find >=1)")
    plt.title("Convergence of probability estimate (3D)")
    plt.tight_layout()
    plt.show()

    plt.figure()
    plt.hist(diamonds_list, bins=range(0, max(diamonds_list) + 2), align="left", rwidth=0.9)
    plt.xlabel("Diamonds found in one tunnel")
    plt.ylabel("Frequency")
    plt.title("Distribution of diamonds found per tunnel (3D)")
    plt.tight_layout()
    plt.show()


def plot_per_block_probability_by_depth(num_chunks: int, seed: int) -> None:
    rng = random.Random(seed)
    diamonds_per_y = {y: 0 for y in range(Y_MIN, Y_MAX + 1)}

    blocks_per_layer_per_chunk = CHUNK * CHUNK
    side = int(math.ceil(math.sqrt(num_chunks)))
    sampled = 0

    for cx in range(side):
        for cz in range(side):
            if sampled >= num_chunks:
                break
            vein = generate_vein_in_chunk_3d(cx, cz, rng)
            for (_, y, _) in vein:
                if Y_MIN <= y <= Y_MAX:
                    diamonds_per_y[y] += 1
            sampled += 1
        if sampled >= num_chunks:
            break

    probs = {y: diamonds_per_y[y] / (sampled * blocks_per_layer_per_chunk) for y in range(Y_MIN, Y_MAX + 1)}
    per_100k = {y: probs[y] * 100000.0 for y in range(Y_MIN, Y_MAX + 1)}

    print("\n=== Per-block diamond probability by Y (3D) ===")
    print(f"Sampled chunks: {sampled}")
    print("Y  q(y)=P(block is diamond ore)   diamonds per 100k blocks")
    for y in range(Y_MIN, Y_MAX + 1):
        print(f"{y:2d} {probs[y]:.10f}                 {per_100k[y]:8.2f}")

    ys = list(range(Y_MIN, Y_MAX + 1))

    plt.figure()
    plt.bar(ys, [per_100k[y] for y in ys])
    plt.xlabel("Y level")
    plt.ylabel("Diamonds per 100,000 blocks")
    plt.title(f"Diamond distribution vs depth (simulation), chunks={sampled}")
    plt.tight_layout()
    plt.show()

    plt.figure()
    plt.plot(ys, [probs[y] for y in ys], marker="o")
    plt.xlabel("Y level")
    plt.ylabel("P(block is diamond ore)")
    plt.title(f"Per-block probability vs depth (simulation), chunks={sampled}")
    plt.tight_layout()
    plt.show()


def read_int(prompt: str, lo: int = None, hi: int = None):
    while True:
        s = input(prompt).strip()
        try:
            v = int(s)
            if lo is not None and v < lo:
                print(f"Value must be >= {lo}")
                continue
            if hi is not None and v > hi:
                print(f"Value must be <= {hi}")
                continue
            return v
        except ValueError:
            print("Please enter an integer.")


def read_float(prompt: str, lo: float = None, hi: float = None):
    while True:
        s = input(prompt).strip()
        try:
            v = float(s)
            if lo is not None and v < lo:
                print(f"Value must be >= {lo}")
                continue
            if hi is not None and v > hi:
                print(f"Value must be <= {hi}")
                continue
            return v
        except ValueError:
            print("Please enter a number.")


def main():
    print("Minecraft Diamond Strip-Mining Monte Carlo")

    length = read_int("Tunnel length B (blocks, e.g. 200): ", lo=1, hi=100000)
    floor_y = read_int("Tunnel floor Y (recommended 5..12): ", lo=1, hi=15)

    eps_target = read_float("Target abs error epsilon for p (e.g. 0.05): ", lo=1e-6, hi=1.0)
    delta = read_float("Delta (e.g. 0.05 for 95% confidence): ", lo=1e-9, hi=0.5)
    seed = read_int("Random seed (e.g. 42): ", lo=0, hi=10 ** 9)

    runs = hoeffding_required_n(eps_target, delta)
    print(
        f"\nHoeffding: need n >= {runs} simulations for |p_hat - p| <= {eps_target} with confidence >= {1 - delta:.3f}.\n")

    t = Tunnel(length=length, floor_y=floor_y, z=Z_TUNNEL)
    run_monte_carlo(t, runs=runs, seed=seed, delta=delta)

    do_block = input("\nPlot diamond distribution vs depth (like chart)? (y/n): ").strip().lower()
    if do_block == "y":
        chunks = read_int("How many chunks to sample (e.g. 50000): ", lo=100, hi=2000000)
        plot_per_block_probability_by_depth(num_chunks=chunks, seed=seed)


if __name__ == "__main__":
    main()
