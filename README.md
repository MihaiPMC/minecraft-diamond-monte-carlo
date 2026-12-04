# Minecraft Diamond Strip-Mining Monte Carlo

A Monte Carlo simulation of diamond discovery while strip-mining in Minecraft 1.17. It estimates the chance of uncovering at least one diamond from a tunnel using a 3D vein model weighted by depth.

![Estimated diamond frequency by depth in the simulated vein model](docs/charts/per-block-probability-by-depth.png)

[Demo video](https://youtu.be/CEpO1dZ1Rio) · [Simulation report](docs/simulation-report.pdf)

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

## Example result

A recorded run used a 200-block tunnel at Y=11 with seed 1 and a 99% confidence target.

```text
=== Tunnel Monte Carlo (3D) ===
Tunnel: length=200, height=2, floor_y=11, z=8
Runs (n): 26492, seed: 1
Estimated p = P(find >=1 diamond): 0.7908
Hoeffding: eps <= 0.0100 with delta=0.01 (confidence 0.990)
Mean diamonds per tunnel E[X] (sample mean): 8.390
Share of runs with 0 diamonds: 0.2092
```

## More plots

- [Probability estimate convergence](docs/charts/convergence.png)
- [Diamond distribution by depth](docs/charts/diamonds-by-depth.png)
- [Diamonds found per tunnel](docs/charts/diamonds-per-tunnel.png)

The simulation plots the convergence and tunnel results. Respond `y` to the final prompt to sample chunks and plot diamond frequency by depth.

## Authors

- Baciu Roberto-Cristian
- Oprescu Andrei
- Pătru Mihai-Cosmin

---

## References

- https://en.wikipedia.org/wiki/Monte_Carlo_method
- https://en.wikipedia.org/wiki/Central_limit_theorem
- Course / lab materials: Monte Carlo methods, Hoeffding inequality

## Empirical Hoeffding check

Run the optional experiment from the repository root:

```sh
python hoeffding_experiment.py --output docs/charts/hoeffding-empirical.png
```

With the default seed and a tunnel of 64 blocks at Y=8, the reference estimate is 0.4064 from 5,000 simulations. The experiment then makes 100 repeated estimates with 185 simulations each. One of the 100 differs from the reference by more than 0.10.

![Histogram of absolute errors against the reference estimate](docs/charts/hoeffding-empirical.png)

Hoeffding's 5% bound concerns the unknown true probability. The plotted errors use a Monte Carlo reference with its own uncertainty, so this is an illustration of the bound under the simulator's assumptions. Run `python hoeffding_experiment.py --help` to change the parameters.
