# Minecraft Diamond Strip-Mining Monte Carlo

A Monte Carlo simulation that estimates the probability of finding diamonds when **strip-mining** in **Minecraft 1.17 (pre-1.18)**, using a **full 3D vein model** and a **depth-calibrated distribution**.

---

## What this project estimates

### 1) Probability of finding at least one diamond with a tunnel

We simulate mining a **1×2 tunnel** (height 2 blocks) of length **B**, along the **X axis**, at depth **Y = y₀**, with a fixed **Z = 8**.

Define a Bernoulli random variable for one simulation run:

- **X = 1** if the tunnel reveals **≥ 1** diamond
- **X = 0** otherwise

Quantity of interest:

- **p = P(X = 1)**

Monte Carlo estimator:

- **p̂ = (1/n) · Σ Xᵢ**

### 2) Per-block probability of diamond ore by depth

We also estimate:

- **q(y) = P(a random block at height y is diamond ore)**

by sampling many chunks, counting how many diamond blocks appear at each Y level, and dividing by the total number of blocks per layer.

---

## Tunnel “reveal” rule (what counts as found)

A diamond is considered **found** if it lies inside the mined / revealed neighborhood of the tunnel:

- inside the **1×2 tunnel** itself, **or**
- up to **2 blocks left/right** (in the Z direction) at tunnel heights, **or**
- **1 block below** / **1 block above** (in the Y direction) at the tunnel center Z.

This is implemented in:

- `is_visible_from_tunnel_3d(...)`

---

## Diamond generation model (3D veins)

- The world is split into **chunks of 16×16×16**.
- Each chunk spawns a diamond vein with probability `P_VEIN_PER_CHUNK`.
- A vein is a **3D blob** grown by a 6-neighborhood **random walk**.
- The **Y level of the vein center** is sampled using a depth-weight table (`DIAMONDS_PER_100K_BY_Y`) chosen to match the Minecraft 1.17-style chart shape.

> Note: This is a **model** (not Mojang’s exact generator). The goal is a consistent 3D simulation with a realistic depth profile.

---

## Error guarantee (Hoeffding)

Each run produces a Bernoulli variable X ∈ {0,1}. Hoeffding’s inequality gives:

P(|p̂ − p| ≥ ε) ≤ 2 · exp(−2 n ε²)

Given:
- **ε** = target absolute error for p̂
- **δ** = risk level (confidence is 1 − δ)

we choose:

n ≥ ln(2/δ) / (2 ε²)

The program computes **n automatically** from your ε and δ.

---

## Requirements

- Python **3.9+**
- `matplotlib`

Install:

```bash
python3 -m pip install -r requirements.txt
```

---

## How to run

```bash
python main.py
```

You will be prompted for:

- `Tunnel length B` (e.g. 200)
- `Tunnel floor Y` (recommended 5..12)
- `Target abs error epsilon for p` (e.g. 0.05)
- `Delta` (e.g. 0.05 for 95% confidence)
- `Random seed` (e.g. 42)

After that, the program prints the Hoeffding-required number of simulations and the results, and then optionally plots the depth distribution.

---

## Example run (sample output)

Below is one real run (B=200, Y=11, ε=0.01, δ=0.01, seed=1):

```text
Minecraft Diamond Strip-Mining Monte Carlo
Tunnel length B (blocks, e.g. 200): 200
Tunnel floor Y (recommended 5..12): 11
Target abs error epsilon for p (e.g. 0.05): 0.01
Delta (e.g. 0.05 for 95% confidence): 0.01
Random seed (e.g. 42): 1

Hoeffding: need n >= 26492 simulations for |p_hat - p| <= 0.01 with confidence >= 0.990.

=== Tunnel Monte Carlo (3D) ===
Tunnel: length=200, height=2, floor_y=11, z=8
Runs (n): 26492, seed: 1
Estimated p = P(find >=1 diamond): 0.7908
Hoeffding: eps <= 0.0100 with delta=0.01 (confidence 0.990)
Mean diamonds per tunnel E[X] (sample mean): 8.390
Share of runs with 0 diamonds: 0.2092

Plot diamond distribution vs depth (like chart)? (y/n): y
How many chunks to sample (e.g. 50000): 50000

=== Per-block diamond probability by Y (3D) ===
Sampled chunks: 50000
Y  q(y)=P(block is diamond ore)   diamonds per 100k blocks
 1 0.0004758594                    47.59
 2 0.0008850000                    88.50
 3 0.0012315625                   123.16
 4 0.0015558594                   155.59
 5 0.0017412500                   174.12
 6 0.0017566406                   175.66
 7 0.0018730469                   187.30
 8 0.0019472656                   194.73
 9 0.0019413281                   194.13
10 0.0019161719                   191.62
11 0.0018735938                   187.36
12 0.0017186719                   171.87
13 0.0014407813                   144.08
14 0.0008516406                    85.16
15 0.0002847656                    28.48
```

---

## Plots (optional)

If you chose `y` at the end, the program displays plots like:

- Convergence of probability estimate
- Distribution of diamonds found per tunnel
- Diamond distribution vs depth
- Per-block probability vs depth


![Convergence](docs/charts/convergence.png)
![Diamond distribution vs depth](docs/charts/diamonds-by-depth.png)
![Diamonds per tunnel](docs/charts/diamonds-per-tunnel.png)
![Per-block probability vs depth](docs/charts/per-block-probability-by-depth.png)

---

## Authors

- Baciu Roberto-Cristian
- Oprescu Andrei
- Pătru Mihai-Cosmin

---

## References

- https://en.wikipedia.org/wiki/Monte_Carlo_method
- https://en.wikipedia.org/wiki/Central_limit_theorem
- Course / lab materials: Monte Carlo methods, Hoeffding inequality

## Project resources

- [Demo video](https://youtu.be/CEpO1dZ1Rio)
- [Simulation report](docs/simulation-report.pdf)
