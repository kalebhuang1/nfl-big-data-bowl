"""Presentation figures (run after 01-05). Each figure is meant to stand alone: the headline states the takeaway,
the subtitle says what is plotted, and the footnote defines terms and the sample. Writes eda/fig/fig01-fig09."""
import textwrap

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

from common import FIG, KEY, OUT, POCKET_DEPTH, POCKET_INSIDE, load

BLUE, ORANGE, AQUA, YELLOW = "#2a78d6", "#eb6834", "#1baf7a", "#eda100"
INK, INK2, MUTED, GRID, SURF = "#0b0b0b", "#52514e", "#8a8984", "#e4e3df", "#fcfcfb"
SEQ = LinearSegmentedColormap.from_list("seq", ["#cde2fb", "#3987e5", "#104281"])
plt.rcParams.update({"figure.facecolor": SURF, "axes.facecolor": SURF, "axes.edgecolor": MUTED,
                     "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2, "text.color": INK,
                     "axes.spines.top": False, "axes.spines.right": False, "font.size": 10,
                     "axes.titlesize": 10.5, "axes.titleweight": "bold", "axes.titlelocation": "left",
                     "lines.linewidth": 2})
SAMPLE = "Sample: regular-season pass rushes by DE/OLB lined up on the edge, 2023–25 (13,966 rushes, 56 players)."
XP_DEF = ("Expected pressure (xP) = a model's estimated chance that the rusher creates a pressure within the next "
          "1 second, based on his position and movement relative to where the QB usually stands (the QB isn't "
          "tracked).")


def canvas(w, h, top, bottom, gridspec_kw=None, **kw):
    fig = plt.figure(figsize=(w, h))
    gs = {"top": top, "bottom": bottom, "left": 0.09, "right": 0.97, **(gridspec_kw or {})}
    return fig, fig.subplots(**kw, gridspec_kw=gs)


def frame(fig, title, subtitle, note, name):
    w = fig.get_figwidth()
    fig.text(0.02, 0.985, title, fontsize=14, weight="bold", va="top")
    fig.text(0.02, 0.985 - 0.38 / fig.get_figheight(), textwrap.fill(subtitle, int(w * 11.8)), fontsize=10,
             color=INK2, va="top")
    fig.text(0.02, 0.012, textwrap.fill(note, int(w * 15.5)), fontsize=8, color=MUTED, va="bottom")
    fig.savefig(FIG / name, dpi=160)
    plt.close(fig)


S = load("eda_snaps")
F = load("eda_frames")
X = load("eda_xp")
P = pd.read_csv(OUT / "players.csv", index_col=0)
T = "L2.0_"

# --- fig01: pocket proxy ------------------------------------------------------------------------------------------
pp_ = F[F.time_to_pressure.notna() & ((F.t - F.time_to_pressure).abs() < 0.05)]
fig, ax = canvas(7.5, 7, top=0.84, bottom=0.17)
ax.scatter(pp_.inside, pp_.d, s=5, alpha=0.35, color=BLUE, lw=0)
ax.scatter([0], [-0.5], marker="^", s=110, color=INK, zorder=3)
ax.annotate("where the rusher\nlined up", (0, -0.5), xytext=(-62, -6), textcoords="offset points", fontsize=9,
            ha="center", va="center")
ax.scatter([POCKET_INSIDE], [POCKET_DEPTH], marker="*", s=380, color=ORANGE, edgecolor=SURF, lw=1.5, zorder=4)
ax.annotate("our stand-in QB spot:\n7.25 yd deep, 3.7 yd inside", (POCKET_INSIDE, POCKET_DEPTH),
            xytext=(55, 50), textcoords="offset points", fontsize=9.5, weight="bold",
            arrowprops=dict(arrowstyle="-", color=INK2, lw=1))
ax.axhline(0, color=INK2, lw=1)
ax.text(13.8, 0.2, "line of scrimmage", fontsize=8.5, color=INK2, ha="right")
ax.set_xlim(-8, 14)
ax.set_ylim(-2, 14)
ax.set_aspect("equal")
ax.set_xlabel("yards sideways from where he lined up   (← toward the sideline  |  toward the ball →)")
ax.set_ylabel("yards past the line of scrimmage (toward the QB)")
ax.grid(color=GRID, lw=0.6)
frame(fig, "We can't see the QB, but pressures happen in a predictable spot",
      f"Each dot is where the edge rusher was at the moment one of {len(pp_):,} pressures was recorded. Pressure is "
      "logged when the rusher is about 2 yd from the QB, so the cloud shows roughly where QBs stand.",
      "The star is the median of the cloud. We use it as a fixed stand-in for the QB on every rush; on average it "
      "is within about 2 yd of the real pressure point sideways. It does not move if the QB climbs or scrambles. "
      + SAMPLE, "fig01_pocket_proxy.png")

# --- fig02: speed vs tightness ------------------------------------------------------------------------------------
t = S[S[T + "dist_p"].notna() & (S[T + "turn_frames"] >= 3)].copy()
fig, ax = canvas(9, 5.6, top=0.80, bottom=0.22)
for col, label, color in [(T + "turn_speed", "Speed through the turn", BLUE),
                          (T + "tight_kappa", "Tightness of the turn", ORANGE)]:
    t["dec"] = pd.qcut(t[col].rank(method="first"), 10, labels=False) + 1
    g = t.groupby("dec").pressure.agg(["mean", "size"])
    se = np.sqrt(g["mean"] * (1 - g["mean"]) / g["size"])
    ax.fill_between(g.index, 100 * (g["mean"] - 1.96 * se), 100 * (g["mean"] + 1.96 * se), color=color,
                    alpha=0.13, lw=0)
    ax.plot(g.index, 100 * g["mean"], color=color, marker="o", ms=6)
    ax.annotate(f"{label}\n({100 * g['mean'].iloc[0]:.0f}% → {100 * g['mean'].iloc[-1]:.0f}%)",
                (10, 100 * g["mean"].iloc[-1]), xytext=(10, 0), textcoords="offset points", va="center",
                fontsize=9.5, weight="bold", color=color)
avg = 100 * t.pressure.mean()
ax.axhline(avg, color=MUTED, lw=1, ls=":")
ax.text(1, avg + 0.35, f"average: {avg:.0f}%", color=INK2, fontsize=8.5)
ax.set_xticks(range(1, 11), ["lowest\n10%"] + [""] * 8 + ["highest\n10%"])
ax.set_xlabel("rushes sorted into 10 equal-size groups by each measure")
ax.set_ylabel("% of rushes that end in a pressure")
ax.set_xlim(0.7, 13.6)
ax.grid(axis="y", color=GRID, lw=0.8)
frame(fig, "Carrying speed through the turn goes with pressure. Turning tighter doesn't.",
      f"Pressure rate across {len(t):,} rushes, grouped by how fast (blue) or how tightly (orange) the rusher "
      "turned toward the QB in the first 2 seconds. Shaded bands are 95% confidence intervals.",
      "Only rushes still going at 2.0 s with an inside turn by then. Turn measures use the first 2.0 s; pressure is "
      "counted only after 2.0 s, so a turn can't 'contain' the pressure it's being credited with. Tightness = "
      "curvature of the path (1 / turn radius). " + SAMPLE, "fig02_speed_vs_tightness.png")

# --- fig03: example rushes ----------------------------------------------------------------------------------------
k, v = t[T + "tight_kappa"], t[T + "turn_speed"]
groups = {"Tight but slow": (t[(k >= k.quantile(.75)) & (v <= v.quantile(.25))], ORANGE),
          "Wide but fast": (t[(k <= k.quantile(.25)) & (v >= v.quantile(.75))], BLUE)}
rng = np.random.default_rng(7)
fig, axs = canvas(10, 5.9, top=0.76, bottom=0.17, ncols=2, sharey=True)
for ax, (name, (gr, color)) in zip(axs, groups.items()):
    pick = gr.iloc[rng.choice(len(gr), size=min(25, len(gr)), replace=False)]
    fr = F.merge(pick[KEY], on=KEY)
    fr = fr[fr.t <= np.minimum(fr.t_stop, 2.5)]
    for _, p in fr.groupby(KEY):
        ax.plot(p.inside, p.d, color=color, alpha=0.5, lw=1.2)
    ax.scatter([POCKET_INSIDE], [POCKET_DEPTH], marker="*", s=260, color=INK, zorder=3)
    ax.annotate("stand-in QB", (POCKET_INSIDE, POCKET_DEPTH), xytext=(9, 4), textcoords="offset points", fontsize=8.5)
    ax.axhline(0, color=INK2, lw=1)
    ax.text(-5.8, 0.15, "line of scrimmage", fontsize=8, color=INK2)
    ax.set_xlim(-6, 8)
    ax.set_ylim(-1.5, 9)
    ax.set_aspect("equal")
    ax.set_xlabel("yards sideways (toward the ball →)")
    ax.set_title(f"{name}: {100 * gr.pressure.mean():.0f}% end in pressure\n"
                 f"{len(gr):,} rushes; average {gr[T + 'turn_speed'].mean():.1f} yd/s through the turn",
                 color=color)
axs[0].set_ylabel("yards past the line of scrimmage")
frame(fig, "Wide, fast arcs reach the QB more often than tight, slow turns",
      "25 randomly chosen rushes from each group, first 2.5 seconds after the snap. Every path starts at the "
      "rusher's own alignment (0, 0) and heads upfield.",
      "Tight but slow = top 25% for tightness and bottom 25% for speed through the turn; wide but fast = the "
      "reverse. Pressure rates are for the whole group, counting only pressures after 2.0 s. " + SAMPLE,
      "fig03_example_rushes.png")

# --- fig04: one rush, frame by frame ------------------------------------------------------------------------------
cand = S[S.pressure & (S[T + "turn_frames"] >= 3) & S.time_to_pressure.between(2.5, 3.5)]
cand = cand.merge(pp_[KEY + ["dist_p"]], on=KEY)
cand = cand[cand.dist_p < 1.5]
ex = cand.sort_values(T + "turn_speed").iloc[-len(cand) // 10]
fr = F.merge(pd.DataFrame([ex[KEY]]), on=KEY)
fr = fr[fr.t <= ex.time_to_pressure].merge(X, on=KEY + ["t"], how="left")
turning = (fr.d > 0) & (fr.s >= 3) & (fr.w >= 20)
spans = list(zip(fr.t[turning & ~turning.shift(1, fill_value=False)],
                 fr.t[turning & ~turning.shift(-1, fill_value=False)]))
fig = plt.figure(figsize=(12, 6.4))
gs = fig.add_gridspec(2, 2, width_ratios=[1, 1.35], height_ratios=[1.4, 1], top=0.80, bottom=0.17, left=0.07,
                      right=0.97, hspace=0.35, wspace=0.18)
ax = fig.add_subplot(gs[:, 0])
sc = ax.scatter(fr.inside, fr.d, c=100 * fr.xp.fillna(0), cmap=SEQ, s=34, vmin=0, vmax=30, zorder=3)
ax.plot(fr.inside, fr.d, color=GRID, lw=1, zorder=2)
ax.scatter([POCKET_INSIDE], [POCKET_DEPTH], marker="*", s=260, color=ORANGE, zorder=4)
for txt, (x, y), off in [("snap", (fr.inside.iloc[0], fr.d.iloc[0]), (8, -4)),
                         ("pressure", (fr.inside.iloc[-1], fr.d.iloc[-1]), (8, 2)),
                         ("stand-in QB", (POCKET_INSIDE, POCKET_DEPTH), (10, -12))]:
    ax.annotate(txt, (x, y), xytext=off, textcoords="offset points", fontsize=8.5)
ax.axhline(0, color=INK2, lw=1)
ax.set_aspect("equal")
ax.set_xlim(-1.5, 7.5)
ax.set_xlabel("yards sideways (toward the ball →)")
ax.set_ylabel("yards past the line of scrimmage")
cb = fig.colorbar(sc, ax=ax, shrink=0.6, pad=0.02)
cb.set_label("expected pressure (%)", color=INK2)
ax.set_title("His path, each dot = 0.1 s, colored by xP")
a1 = fig.add_subplot(gs[0, 1])
a2 = fig.add_subplot(gs[1, 1], sharex=a1)
for a in (a1, a2):
    for s0, s1 in spans:
        a.axvspan(s0 - 0.05, s1 + 0.05, color=ORANGE, alpha=0.13, lw=0)
    a.grid(axis="y", color=GRID, lw=0.8)
a1.plot(fr.t, 100 * fr.xp, color=BLUE)
a1.set_ylabel("xP (%)")
a1.set_ylim(0, None)
a1.set_title("Expected pressure over time")
a1.text(np.mean(spans[0]) if spans else 1.5, a1.get_ylim()[1] * 0.92, "turning toward the QB", color=ORANGE,
        fontsize=9, ha="center", weight="bold")
a1.annotate(f"pressure recorded\nat {ex.time_to_pressure:.1f} s", (fr.t.iloc[-1], 100 * fr.xp.iloc[-1]),
            xytext=(-30, -48), textcoords="offset points", ha="right", fontsize=8.5,
            arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8))
a2.plot(fr.t, fr.s, color=INK2)
a2.set_ylabel("speed (yd/s)")
a2.set_xlabel("seconds after the snap")
a2.set_title("Speed over time")
frame(fig, f"Expected pressure, frame by frame: one rush by {ex.display_name}",
      "xP jumps once he is upfield at full speed and starts turning toward the QB (about 1 s), then keeps "
      "climbing as he closes in, even though he slows from about 5.5 to 3 yd/s through the turn.",
      XP_DEF + " xP starts 0.5 s after the snap. Chosen as a typical strong turn (90th percentile speed through "
      "the turn) whose pressure happened near the stand-in QB spot.", "fig04_one_rush_xp.png")

# --- fig05: xP model checks ---------------------------------------------------------------------------------------
M = F.merge(X, on=KEY + ["t"])
M["y"] = ((M.time_to_pressure > M.t + 1e-9) & (M.time_to_pressure <= M.t + 1.0 + 1e-9)).astype(int)
cal = M.assign(b=pd.qcut(M.xp, 10, labels=False, duplicates="drop")).groupby("b").agg(p=("xp", "mean"),
                                                                                        o=("y", "mean"))
M = M.merge(S[KEY + ["pressure"]], on=KEY)
climb = M[M.pressure].assign(k=(M.time_to_pressure - M.t).round(1)).groupby("k").xp.mean().loc[0:3]
nonp = M[~M.pressure].assign(k=(M.t_stop - M.t).round(1)).groupby("k").xp.mean().loc[0:3]
fig, axs = canvas(11, 5.4, top=0.79, bottom=0.2, ncols=2, gridspec_kw={"wspace": 0.25})
ax = axs[0]
ax.plot([0, 25], [0, 25], color=MUTED, lw=1, ls="--")
ax.text(20, 15, "perfect\ncalibration", color=MUTED, fontsize=8.5)
ax.plot(100 * cal.p, 100 * cal.o, marker="o", color=BLUE, ms=7)
ax.set_xlabel("predicted chance of pressure in next 1 s (%)")
ax.set_ylabel("actual share of frames with pressure in next 1 s (%)")
ax.set_title("When the model says X%, it happens about X% of the time")
ax.grid(color=GRID, lw=0.6)
ax = axs[1]
ax.plot(-climb.index, 100 * climb.values, color=BLUE)
ax.plot(-nonp.index, 100 * nonp.values, color=MUTED)
ax.text(-0.15, 100 * climb.iloc[0] - 1.5, "rushes that ended\nin pressure", color=BLUE, fontsize=9, ha="right",
        weight="bold")
ax.text(-0.6, 100 * nonp.loc[0.6] - 2.2, "rushes that didn't", color=INK2, fontsize=9, ha="center", weight="bold")
ax.set_xlabel("seconds before the rush ended")
ax.set_ylabel("average expected pressure (%)")
ax.set_title("It rises in the last ~1.5 s before real pressures")
ax.grid(axis="y", color=GRID, lw=0.6)
frame(fig, "The expected-pressure model works without seeing the QB",
      "Left: predicted vs. actual, in 10 equal-size groups of frames. Right: average xP leading up to the end of "
      "each rush. Checked on games the model was not trained on (out-of-fold, AUC 0.84).",
      XP_DEF + " Model: gradient-boosted trees on 343k frames, 5-fold cross-validation split by game. " + SAMPLE,
      "fig05_xp_model_checks.png")

# --- fig06: get-off and turn speed vs xP (players) ----------------------------------------------------------------
fig, axs = canvas(12, 5.8, top=0.79, bottom=0.19, ncols=2, sharey=True, gridspec_kw={"wspace": 0.08})
for ax, (col, xl, color) in zip(axs, [("getoff_speed", "get-off: average speed 0.5 s after the snap (yd/s)", YELLOW),
                                      ("game_turn_speed", "average speed through the turn (yd/s)", BLUE)]):
    d = P[[col, "peak_xp", "name"]].dropna()
    r = d[col].corr(d.peak_xp)
    b = np.polyfit(d[col], 100 * d.peak_xp, 1)
    xs = np.linspace(d[col].min(), d[col].max(), 10)
    ax.plot(xs, np.polyval(b, xs), color=MUTED, lw=1.2)
    ax.scatter(d[col], 100 * d.peak_xp, s=55, color=color, edgecolor=SURF, lw=1.5, zorder=3)
    lab = pd.concat([d.nlargest(3, "peak_xp"), d.nsmallest(1, "peak_xp"), d.nlargest(1, col), d.nsmallest(1, col)])
    right = d[col].min() + 0.75 * (d[col].max() - d[col].min())
    placed = []
    for _, row in lab[~lab.index.duplicated()].sort_values("peak_xp", ascending=False).iterrows():
        flip = row[col] > right
        x, y = row[col], 100 * row.peak_xp
        dy = 3 - 11 * sum(abs(x - px) < 0.2 * (d[col].max() - d[col].min()) and abs(y - py) < 0.6
                          for px, py in placed)
        placed.append((x, y))
        ax.annotate(row["name"], (x, y), xytext=(-7 if flip else 7, dy), textcoords="offset points", fontsize=8,
                    color=INK2, ha="right" if flip else "left")
    ax.set_xlabel(xl)
    ax.set_title(f"r = {r:.2f}  ({len(d)} players)", color=color)
    ax.grid(color=GRID, lw=0.6)
axs[0].set_ylabel("average peak expected pressure per rush (%)")
frame(fig, "Faster rushers create more expected pressure, and turn speed matters more than get-off",
      "Each dot is one edge rusher. With both in one model, speed through the turn still predicts xP (p = 0.003) "
      "and get-off adds little (p = 0.31). Get-off and turn speed are themselves correlated (r = 0.56).",
      XP_DEF + " Peak xP = the highest xP the rusher reached on a rush, averaged over his rushes. Speeds use the "
      "first 2.0 s. Players with 100+ edge rushes. " + SAMPLE, "fig06_speed_vs_xp.png")

# --- fig07: turn regimes ------------------------------------------------------------------------------------------
reg = load("eda_turn_regimes")
g = reg[reg.drill == "games"]
fig, ax = canvas(9, 6.4, top=0.81, bottom=0.17)
ax.hexbin(g.R.clip(0, 16), g.s.clip(1.5, 8), gridsize=40, extent=(0, 16, 1.5, 8), mincnt=5,
          cmap=LinearSegmentedColormap.from_list("g", ["#eceae5", "#b7d3f6", "#6da7ec"]), linewidths=0)
ax.text(12.5, 3.2, "shaded area =\nwhere game turns happen\n(darker = more common)", color=BLUE, fontsize=8.5)
rr = np.linspace(0.3, 16, 200)
for a in (2, 4, 6):
    ax.plot(rr, np.sqrt(a * rr), color=MUTED, lw=0.8, ls="--")
    xl = min(15.8, 62 / a)
    ax.text(xl, np.sqrt(a * xl) + 0.08, f"{a} yd/s² sideways force", fontsize=7.5, color=INK2, ha="right")
for (name, label), color in zip([("games", "NFL games"), ("hoop", "Hoop drill"),
                                 ("pass_rush_drill", "Pass rush drill"), ("body_control", "Body control drill")],
                                [INK, ORANGE, AQUA, YELLOW]):
    d = reg[reg.drill == name]
    q = d[["R", "s"]].quantile([.25, .5, .75])
    ax.errorbar(q.R[.5], q.s[.5], xerr=[[q.R[.5] - q.R[.25]], [q.R[.75] - q.R[.5]]],
                yerr=[[q.s[.5] - q.s[.25]], [q.s[.75] - q.s[.5]]], fmt="o", ms=10, color=color, mec=SURF, mew=2,
                capsize=3, lw=1.6, zorder=4)
    off, ha = {"games": ((14, 10), "left"), "hoop": ((-38, 40), "left"), "pass_rush_drill": ((-12, 40), "left"),
               "body_control": ((10, -42), "left")}[name]
    ax.annotate(f"{label}\n{q.R[.5]:.1f} yd radius, {q.s[.5]:.1f} yd/s", (q.R[.5], q.s[.5]), xytext=off, ha=ha,
                textcoords="offset points", fontsize=8.5, weight="bold", color=color if name != "games" else INK,
                bbox=dict(boxstyle="round,pad=0.2", fc=SURF, ec="none", alpha=0.85), zorder=5)
ax.set_xlim(0, 16)
ax.set_ylim(1.5, 8)
ax.set_xlabel("turn radius in yards   (← tighter turn  |  wider arc →)")
ax.set_ylabel("speed while turning (yd/s)")
frame(fig, "The Combine bend drills test a tighter turn than edge rushers make in games",
      "Each marker is the typical turn in that setting (median); whiskers cover the middle 50% of turning moments. "
      "Game turns are wide arcs at higher speed; the hoop and body control drills are tight and slow.",
      "Turning moments: speed ≥ 3 yd/s (games) or ≥ 2 yd/s (drills) while the heading changes ≥ 20°/s. Dashed "
      "curves show equal sideways force (speed² ÷ radius); points to the upper left push harder. In games rushers "
      "rarely turn at their physical limit, so a test of turning capacity has little to predict. Combine drills: "
      "all DL who ran them, 2023–25. " + SAMPLE, "fig07_drills_vs_games.png")

# --- fig08: Combine -> game scorecard -----------------------------------------------------------------------------
R = pd.read_csv(OUT / "workaround_corrs.csv").set_index(["combine", "game"])
rows = [("hoop:bend", "game_bend", "Hoop drill → game bend", ORANGE),
        ("pass_rush_drill:bend", "game_bend", "Pass rush drill → game bend", ORANGE),
        ("body_control:bend", "game_bend", "Body control drill → game bend", ORANGE),
        ("composite:bend", "game_bend", "All 3 bend drills → game bend", ORANGE),
        ("composite:bend", "game_turn_speed", "All 3 bend drills → speed through turn", ORANGE),
        ("composite:bend", "peak_xp", "All 3 bend drills → expected pressure", ORANGE),
        ("ten_yd_split_z", "game_bend", "10-yd split → game bend", BLUE),
        ("ten_yd_split_z", "game_turn_speed", "10-yd split → speed through turn", BLUE),
        ("ten_yd_split_z", "getoff_speed", "10-yd split → game get-off", BLUE),
        ("ten_yd_split_z", "peak_xp", "10-yd split → expected pressure", BLUE)]
fig, ax = canvas(10, 6.4, top=0.80, bottom=0.17, gridspec_kw={"left": 0.33, "right": 0.84})
for i, (c, gname, label, color) in enumerate(rows[::-1]):
    r, n = R.loc[(c, gname), ["r", "n"]]
    z, se = np.arctanh(r), 1 / np.sqrt(n - 3)
    lo, hi = np.tanh(z - 1.96 * se), np.tanh(z + 1.96 * se)
    ax.plot([lo, hi], [i, i], color=color, lw=2.5, solid_capstyle="round", alpha=0.5)
    ax.scatter(r, i, s=80, color=color, edgecolor=SURF, lw=1.5, zorder=3)
    ax.text(1.02, i, f"r = {r:+.2f}  (n = {int(n)})", va="center", fontsize=8.5, color=INK2,
            transform=ax.get_yaxis_transform(), clip_on=False)
ax.axvline(0, color=INK2, lw=1)
ax.set_yticks(range(len(rows)), [r[2] for r in rows[::-1]])
ax.set_xlim(-0.8, 1.15)
ax.set_xticks([-0.6, -0.3, 0, 0.3, 0.6, 0.9])
ax.set_xlabel("correlation across players (dot) with 95% confidence interval (bar)")
ax.axhline(3.5, color=GRID, lw=1)
ax.text(-0.78, 9.35, "Combine bend drills", color=ORANGE, weight="bold", fontsize=9.5)
ax.text(-0.78, 3.15, "Straight-line burst", color=BLUE, weight="bold", fontsize=9.5)
ax.spines["left"].set_visible(False)
ax.tick_params(axis="y", length=0)
frame(fig, "The 10-yd split predicts game bend; the Combine bend drills don't",
      "How well each Combine measure (left of the arrow) lines up with a game trait (right of the arrow) for the "
      "same players. Bars that cross zero are not distinguishable from no relationship.",
      "Game bend = sideways acceleration while turning toward the QB in the first 2 s. Drill bend = the same "
      "measure inside each drill, standardized within draft year. 10-yd split: official time, signed so higher = "
      "faster; only 21 of the 30 players have one. Players with 100+ edge rushes. " + SAMPLE,
      "fig08_combine_to_game.png")

# --- fig09 / fig10: leaderboards -----------------------------------------------------------------------------------
def leaderboard(L, bar_col, bar_label, bar_fmt, num_cols, title, subtitle, note, name):
    """Ranked table: fixed identity columns, a bar column, then numeric columns given as (x, header, fn(row))."""
    n = len(L)
    fig = plt.figure(figsize=(12, 0.3 * n + 2.8))
    top, bottom = 1 - 1.45 / fig.get_figheight(), 0.75 / fig.get_figheight()
    ax = fig.add_axes([0.02, bottom, 0.96, top - bottom])
    ax.set_xlim(0, 100)
    ax.set_ylim(n + 0.2, -1.3)
    ax.axis("off")
    heads = [(1, "#", "left"), (4, "Player", "left"), (21, "Pos", "left"), (26, "Drafted", "left"),
             (42, "Rushes", "right"), (45, bar_label, "left")] + [(x, h, "right") for x, h, _ in num_cols]
    for x, h, ha in heads:
        ax.text(x, -0.8, h, weight="bold", fontsize=9, ha=ha, va="center")
    ax.plot([0.5, 99.5], [-0.35, -0.35], color=INK2, lw=0.8)
    vmin = L[bar_col].min() - 0.08 * (L[bar_col].max() - L[bar_col].min())
    vmax = L[bar_col].max()
    for i, (_, r) in enumerate(L.iterrows()):
        if i % 2 == 0:
            ax.add_patch(plt.Rectangle((0.5, i - 0.45), 99, 0.9, color="#f1f0ec", lw=0, zorder=0))
        few = r.snaps < 200
        drafted = f"{r.draft_year} R{int(r.draft_round)} #{int(r.draft_overall_pick)}" if pd.notna(r.draft_round) \
            else f"{r.draft_year} undrafted"
        for x, txt, ha in [(1, str(i + 1), "left"), (4, r["name"] + (" †" if few else ""), "left"),
                           (21, r.pos, "left"), (26, drafted, "left"), (42, f"{int(r.snaps)}", "right")] + \
                [(x, fn(r), "right") for x, _, fn in num_cols]:
            ax.text(x, i, txt, fontsize=8.8, ha=ha, va="center", color=MUTED if few and x == 4 else INK)
        w = 12 * (r[bar_col] - vmin) / (vmax - vmin)
        ax.add_patch(plt.Rectangle((45, i - 0.28), w, 0.56, color=BLUE, lw=0))
        ax.text(45 + w + 0.6, i, bar_fmt.format(r[bar_col]), fontsize=8.5, va="center", color=INK2)
    fig.text(0.02, 1 - 0.2 / fig.get_figheight(), title, fontsize=14, weight="bold", va="top")
    fig.text(0.02, 1 - 0.55 / fig.get_figheight(), textwrap.fill(subtitle, 150), fontsize=10, color=INK2, va="top")
    fig.text(0.02, 0.15 / fig.get_figheight(), textwrap.fill(note, 200), fontsize=7.8, color=MUTED, va="bottom")
    fig.savefig(FIG / name, dpi=160)
    plt.close(fig)


EARLY = ("Covers each player's first 1–3 NFL seasons (2023–25 draft classes; 41% of rushes are rookie-year). Players "
         "with 100+ regular-season edge rushes. † = fewer than 200 rushes, so treat as noisy. ")
pl = load("players", ["nfl_id", "draft_year", "draft_round", "draft_overall_pick"]).set_index("nfl_id")
cr = load("combine_results", ["nfl_id", "ten_yd_split"]).set_index("nfl_id")
L = P.join(pl).join(cr).sort_values("game_turn_speed", ascending=False)
L["pressures"] = (L.pressure_rate * L.snaps).round().astype(int)
L["xp_rank"] = L.peak_xp.rank(ascending=False, method="min").astype(int)
L["pr_rank"] = L.pressure_rate.rank(ascending=False, method="min").astype(int)
L.assign(rank=range(1, len(L) + 1))[["rank", "name", "pos", "draft_year", "draft_round", "draft_overall_pick",
                                     "snaps", "pressures", "pressure_rate", "pr_rank", "peak_xp", "xp_rank",
                                     "game_turn_speed", "getoff_speed", "ten_yd_split"]].to_csv(OUT / "leaderboard.csv",
                                                                                                index=False)
XP_COL = (84, "Peak xP (rank)", lambda r: f"{100 * r.peak_xp:.1f}%  ({r.xp_rank})")
PR_COL = (98, "Pressure % (rank)", lambda r: f"{100 * r.pressure_rate:.1f}%  ({r.pr_rank})")
rho = lambda d, c: (d[c].corr(d.peak_xp, method="spearman"), d[c].corr(d.pressure_rate, method="spearman"))
rx, rp = rho(L, "game_turn_speed")
leaderboard(
    L, "game_turn_speed", "Speed through turn (yd/s)", "{:.2f}",
    [(72, "Get-off (yd/s)", lambda r: f"{r.getoff_speed:.2f}"), XP_COL, PR_COL],
    "Early-career edge rushers ranked by speed through the turn",
    "Eye test: if speed through the turn captures real pass-rush skill, players near the top should also rank high in "
    "expected pressure and actual pressure rate (ranks out of 30 in parentheses). Rank agreement with turn speed: "
    f"xP {rx:.2f}, pressure rate {rp:.2f} (Spearman).",
    EARLY + "Peak xP = highest xP reached on a rush, averaged over his rushes. Speed through the turn and get-off (speed 0.5 s after the snap, yd/s) use the first 2.0 s of each rush. "
    + XP_DEF, "fig09_leaderboard.png")

Q = pd.read_csv(OUT / "speed_score.csv", index_col=0).join(P[["snaps"]]).join(pl[[]])
Q = Q.rename(columns={"draft_overall_pick": "draft_overall_pick"}).sort_values("score", ascending=False)
rx, rp = rho(Q, "score")
leaderboard(
    Q, "score", "Edge Speed Score", "{:.0f}",
    [(66, "Turn speed", lambda r: f"{r.turn_raw:.2f}"), (74, "Get-off", lambda r: f"{r.getoff_raw:.2f}"),
     XP_COL, PR_COL],
    "Edge Speed Score: get-off and speed through the turn, combined",
    "The score weights the two equally; 50 is the average of these 30 rushers and every 10 points is one standard "
    "deviation. Rank agreement with expected pressure "
    f"{rx:.2f} and with real pressure rate {rp:.2f} (Spearman); built from half of each player's rushes, it still "
    "predicts pressure rate on the other half (r = 0.57).",
    EARLY + "Get-off = speed 0.5 s after the snap; turn speed = average speed while turning toward the QB in the first "
    "2.0 s (both yd/s, raw values shown). Peak xP = highest xP reached on a rush, averaged over his rushes. Before combining, each is pulled slightly toward the group average for "
    "players with fewer rushes, then standardized. " + XP_DEF, "fig10_speed_score_leaderboard.png")
