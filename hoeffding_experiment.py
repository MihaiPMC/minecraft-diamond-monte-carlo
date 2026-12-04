"""Compare the tunnel simulation's repeated estimates with a reference run."""

import argparse
import random
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from main import Tunnel, hoeffding_eps, hoeffding_required_n, simulate_one_run


def estimate_probability(tunnel, runs, rng):
    return sum(simulate_one_run(tunnel, rng).found_any for _ in range(runs)) / runs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--length", type=int, default=64)
    parser.add_argument("--floor-y", type=int, default=8)
    parser.add_argument("--epsilon", type=float, default=0.1)
    parser.add_argument("--delta", type=float, default=0.05)
    parser.add_argument("--repeats", type=int, default=100)
    parser.add_argument("--reference-runs", type=int, default=5000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", type=Path, default=Path("hoeffding-experiment.png"))
    args = parser.parse_args()
    if args.length < 1 or not 1 <= args.floor_y <= 15:
        parser.error("length must be positive and floor-y must be in [1, 15]")
    if not 0 < args.epsilon < 1 or not 0 < args.delta < 1:
        parser.error("epsilon and delta must be between zero and one")
    if min(args.repeats, args.reference_runs) < 1:
        parser.error("repeats and reference-runs must be positive")

    tunnel = Tunnel(length=args.length, floor_y=args.floor_y)
    sample_size = hoeffding_required_n(args.epsilon, args.delta)
    reference = estimate_probability(tunnel, args.reference_runs, random.Random(args.seed))
    rng = random.Random(args.seed + 1)
    estimates = [
        estimate_probability(tunnel, sample_size, rng) for _ in range(args.repeats)
    ]
    errors = [abs(estimate - reference) for estimate in estimates]
    exceedances = sum(error > args.epsilon for error in errors)

    print(f"Reference estimate: {reference:.4f} ({args.reference_runs} runs)")
    print(f"Reference Hoeffding radius at 95% confidence: {hoeffding_eps(args.reference_runs, 0.05):.4f}")
    print(f"Runs per repeat: {sample_size}")
    print(f"Errors against reference above epsilon: {exceedances}/{args.repeats}")
    print(f"Theoretical upper bound against the true probability: {args.delta:.2%}")

    fig, ax = plt.subplots(figsize=(7.4, 4.2), layout="constrained")
    ax.hist(errors, bins=15, color="#286481", edgecolor="white")
    ax.axvline(args.epsilon, color="#9b361e", linestyle="--", label=f"ε = {args.epsilon:g}")
    ax.set(title="Repeated estimates of diamond discovery probability",
           xlabel="Absolute error against the simulated reference", ylabel="Repeats")
    ax.legend()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.output, dpi=155)
    plt.close(fig)


if __name__ == "__main__":
    main()
