"""Charts of the PackPro notebooks.

The notebooks hold the data, the models and the decisions. This module only draws.
Every function takes results that are already computed and shows one figure.
"""

import matplotlib.pyplot as plt
import numpy as np

KRAFT, BLUE, PINK, GREY = "#b8702e", "#0b7fa8", "#c2457a", "#8a8a8a"
GROUPS = {1: ("Loyal", PINK), 0: ("Not loyal", BLUE)}  # value of loyalty_member, then name and colour

plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 110})


# Stage 1


def city_map(clients, sites):
    """Map of the potential clients and the candidate sites."""
    _, ax = plt.subplots(figsize=(6.5, 6.5))
    ax.scatter(clients.x, clients.y, s=22, color=BLUE, alpha=0.7, label="Potential client")
    ax.scatter(sites.x, sites.y, s=90, marker="s", color=KRAFT, edgecolor="white", label="Candidate site")
    for s in sites.itertuples():
        ax.annotate(s.site_id, (s.x, s.y), xytext=(0, 8), textcoords="offset points", ha="center", weight="bold")
    ax.set(title="150 clients and 12 possible addresses", xlabel="x", ylabel="y", aspect="equal")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=2, frameon=False)
    plt.show()


def demand_against_distance(history):
    """Weekly demand of past clients against the distance to their store."""
    _, ax = plt.subplots(figsize=(8, 4.5))
    ax.scatter(history.distance_to_store, history.weekly_demand, s=12, color=BLUE, alpha=0.4)
    ax.set(title="Weekly demand against distance, 1,400 past clients", xlabel="Distance to store", ylabel="Units per week")
    plt.show()


def demand_drivers(effect):
    """Bars of the units gained or lost when each feature rises by one standard deviation."""
    effect = effect.sort_values()
    _, ax = plt.subplots(figsize=(8, 3.2))
    bars = ax.barh(effect.index.str.replace("_", " "), effect, height=0.6, color=np.where(effect > 0, BLUE, KRAFT))
    ax.bar_label(bars, fmt="%+.1f", padding=4)
    ax.axvline(0, color=GREY, lw=0.8)
    ax.margins(x=0.12)
    ax.set(title="Effect of one standard deviation on weekly demand", xlabel="Units per week")
    plt.show()


def network(clients, sites, opened, assigned):
    """Map of one plan, with a line from each served client to its store."""
    served = assigned.any(axis=1)
    _, ax = plt.subplots(figsize=(7, 7))
    _draw_network(ax, clients, sites, opened, assigned, [("Served client", BLUE, served)])
    ax.set(title="Stage 1 plan, three small stores and one large", ylabel="y")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.09), ncol=3, frameon=False)
    plt.show()


def budget_curve(curve, budget, captured):
    """Captured demand for each budget, with the budget of PackPro highlighted."""
    _, ax = plt.subplots(figsize=(8, 4.2))
    ax.plot(curve.budget / 1e6, curve["units per week"], color=BLUE, lw=2, marker="o", ms=6)
    ax.scatter(budget / 1e6, captured, s=130, color=KRAFT, zorder=3)
    ax.annotate("PackPro budget", (budget / 1e6, captured), xytext=(0, -22), textcoords="offset points", ha="center")
    ax.set(title="Captured demand for each budget", xlabel="Budget in million euros", ylabel="Units per week", ylim=(0, 13_500))
    ax.yaxis.set_major_formatter("{x:,.0f}")
    plt.show()


# Stage 2


def two_groups(history):
    """Demand against distance for loyal and other clients, with the trend of each group."""
    _, ax = plt.subplots(figsize=(8, 4.8))
    for k, (name, color) in GROUPS.items():
        g = history[history.loyalty_member == k]
        trend = np.poly1d(np.polyfit(g.distance_to_store, g.weekly_demand, 1))
        ax.scatter(g.distance_to_store, g.weekly_demand, s=12, color=color, alpha=0.4, label=name)
        ax.plot([0, 145], trend([0, 145]), color=color, lw=2)
    ax.set(title="The two clouds have a name", xlabel="Distance to store", ylabel="Units per week", ylim=(-5, 205))
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=2, frameon=False, markerscale=2)
    plt.show()


def distance_cutoff(history, cutoff):
    """Clients without the card, seen with a straight line and with a distance that stops at the cutoff."""
    others = history[history.loyalty_member == 0]
    far = np.array([0, cutoff, 145])
    _, ax = plt.subplots(figsize=(8, 4.2))
    ax.scatter(others.distance_to_store, others.weekly_demand, s=12, color=BLUE, alpha=0.3)
    for label, c, style in (("Straight line", np.inf, "--"), (f"Distance stops at {cutoff}", cutoff, "-")):
        slope, start = np.polyfit(others.distance_to_store.clip(upper=c), others.weekly_demand, 1)
        ax.plot(far, start + slope * far.clip(max=c), color="black", lw=2, ls=style, label=label)
    ax.set(title="Clients without the card, two ways to see distance", xlabel="Distance to store", ylabel="Units per week", ylim=(-30, 85))
    ax.legend(frameon=False)
    plt.show()


def same_clients_twice(before, after, card):
    """Demand predicted for each client in Stage 1 and in Stage 2. The dashed line means no change."""
    _, ax = plt.subplots(figsize=(6.5, 5.5))
    ax.plot([0, 200], [0, 200], color=GREY, lw=1, ls="--")
    ax.annotate("same prediction", (59, 63), rotation=45, rotation_mode="anchor", color="#555555")
    for k, (name, color) in GROUPS.items():
        ax.scatter(before[card == k], after[card == k], s=28, color=color, alpha=0.75, label=f"{name} (predicted)")
    ax.set(title="Predicted units per week for the 150 clients", xlabel="Stage 1", ylabel="Stage 2", aspect="equal", xlim=(-5, 205), ylim=(-5, 205))
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=2, frameon=False)
    plt.show()


def compare_networks(clients, sites, loyal, plans):
    """Maps of several plans side by side. Plans maps a title to its opened stores and assigned clients."""
    fig, axes = plt.subplots(1, len(plans), figsize=(13, 6.6), sharey=True)
    for ax, (title, (opened, assigned)) in zip(axes, plans.items()):
        groups = [(name, color, (assigned & (loyal == k)).any(axis=1)) for k, (name, color) in GROUPS.items()]
        _draw_network(ax, clients, sites, opened, assigned, groups)
        ax.set_title(title)
    axes[0].set_ylabel("y")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="lower center", ncol=6, frameon=False)
    plt.show()


def gain_by_decision(value):
    """Extra demand brought by each type of decision, from the first plan of value to the last one."""
    gain = value.diff().iloc[1:]
    start = value.iloc[:-1].to_numpy() - value.iloc[0]
    _, ax = plt.subplots(figsize=(8, 2.8))
    ax.barh([*gain.index, "Total gain"], [*gain, gain.sum()], left=[*start, 0], height=0.6, color=[KRAFT] * len(gain) + [GREY])
    for row, (left, width) in enumerate(zip([*start, 0], [*gain, gain.sum()])):
        ax.text(left + width + 4, row, f"+{width:.0f}", va="center")
    ax.invert_yaxis()
    ax.set(title="From the Stage 1 plan to the Stage 2 plan", xlabel="Extra units per week", xlim=(0, 1.12 * gain.sum()))
    plt.show()


# Shared by both stages


def _draw_network(ax, clients, sites, opened, assigned, groups):
    """Draw one plan on ax. Groups lists the label, the colour and the clients of each kind of served client."""
    for i, j in np.argwhere(assigned):
        ax.plot([clients.x[i], sites.x[j]], [clients.y[i], sites.y[j]], color=GREY, lw=0.6, alpha=0.5, zorder=1)
    for label, color, members in groups:
        ax.scatter(clients.x[members], clients.y[members], s=22, color=color, label=label)
    unserved = ~assigned.any(axis=1)
    ax.scatter(clients.x[unserved], clients.y[unserved], s=30, marker="x", color="black", label="Unserved client")

    ax.scatter(sites.x, sites.y, s=40, marker="s", facecolor="white", edgecolor=GREY, label="Closed site")
    for k, (label, size) in enumerate([("Small store", 110), ("Large store", 340)]):
        ax.scatter(sites.x[opened[:, k]], sites.y[opened[:, k]], s=size, marker="s", color=KRAFT, edgecolor="white", label=label, zorder=3)
    for j in np.flatnonzero(opened.any(axis=1)):
        ax.annotate(sites.site_id[j], (sites.x[j], sites.y[j]), xytext=(0, 11), textcoords="offset points", ha="center",
                    weight="bold", bbox={"fc": "white", "ec": "none", "alpha": 0.8, "pad": 1})
    ax.set(xlabel="x", aspect="equal")
