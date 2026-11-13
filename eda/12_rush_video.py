"""Animated single-rush breakdown: the rusher's path next to his speed, acceleration and xP as the rush unfolds.

Left: top-down path (line of scrimmage at the bottom, offense's backfield up) with the ghost QB that xP is computed
from. Right: speed, acceleration (rate of change of speed) and expected pressure, drawn in step with the path. Played
at half speed. On a sack the star marks where the QB really was, so the ghost's miss is visible.

The ghost QB uses pre-snap information only and misses the sack spot by a median 4.7 yd, so clips are chosen where it is
close (see the note on each clip). Never relocate the QB from the outcome and recompute xP: that isn't our metric.
A clip can also put two rushes on the same clock (a comparison). The field is drawn as seen from behind the defense,
so a rusher on the defense's right appears on the right.
Usage: python3 12_rush_video.py [clip ...]   (default: every clip in CLIPS). Writes eda/fig/video_<clip>.gif.
"""
import sys
import textwrap

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.animation import FuncAnimation, PillowWriter

from common import FIG, KEY, load, load_xp, rush_sustained

# Each clip animates one rush, or two on the same clock for a comparison. off = (dx, dy) label offsets in points for
# the callouts of a single-rush clip (get-off, sustained speed, pressure, end of play), given for a rusher drawn on the
# left; they are mirrored automatically when he lined up on the defense's right.
DIABY_FAST = dict(ids=(2025010514, 4272, 55947), name="YaYa Diaby: pressure", cut=True)   # cut = stop at the pressure
LATU_SLOW = dict(ids=(2025092808, 1823, 57136), name="Laiatu Latu: no pressure")
CLIPS = {
    # 2025 Week 4, Colts at Rams, Q2 1:35, 2nd & 10: same side, same arc, shotgun, no chip or stunt, and a speed curve
    # with no sudden drop (so no sign of a hard hit), but a very slow get-off. Stafford throws at 2.9 s.
    "latu_slow": dict(rushes=[LATU_SLOW],
                      title="Laiatu Latu, no pressure: Colts at Rams, 2025 Week 4, Q2 1:35, 2nd & 10",
                      off=[(26, 14), (-30, -40), (-34, 4), (-30, 24)]),
    # 2024 Week 18, Saints at Buccaneers, Q4 0:54, 2nd & 10: fast in both get-off (96th pct) and sustained speed
    # (99th), same side, down and distance as the Latu rep, same arc, and within 2 yd of the ghost QB at the pressure.
    # Checked on film. A pressure, not a sack, so the real QB spot isn't known. The clip stops at the pressure (he
    # runs past the QB afterwards).
    "diaby_pressure": dict(rushes=[DIABY_FAST],
                           title="YaYa Diaby pressure: Saints at Buccaneers, 2024 Week 18, Q4 0:54, 2nd & 10",
                           off=[(26, 14), (-30, -40), (-34, 4), (-30, 24)]),
    "diaby_vs_latu": dict(rushes=[DIABY_FAST, LATU_SLOW],
                          title="Same down, same path, different speed: a pressure and a rush that never gets there"),
}
SUB, FPS, HOLD = 3, 15, 30          # sub-frames per 0.1 s; 15 fps = half speed; frames to hold on the last picture

BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
INK, INK2, MUTED, GRID, SURF = "#0b0b0b", "#52514e", "#8a8984", "#e4e3df", "#fcfcfb"
plt.rcParams.update({"figure.facecolor": SURF, "axes.facecolor": SURF, "axes.edgecolor": MUTED,
                     "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2, "text.color": INK,
                     "axes.spines.top": False, "axes.spines.right": False, "font.size": 10})
S, F, X, GL, SUS = load("eda_snaps"), load("eda_frames"), load_xp(), load("eda_ghost_loc"), rush_sustained()
SNAP = load("pass_rush_frames", KEY + ["y", "event"]).query("event == 'ball_snap'").drop_duplicates(KEY).merge(
    load("pass_rush_snaps", KEY + ["play_direction"]), on=KEY)
CHARTS = [("s", "Speed (yd/s)", "{:.1f}"), ("acc", "Acceleration (yd/s²)", "{:+.1f}"),
          ("xp", "Expected pressure, xP (%)", "{:.0f}%")]


def pct(v: float, col: pd.Series) -> str:
    p = (col < v).mean()
    return f"faster than {min(p, 0.99):.0%}" if p >= 0.5 else f"slower than {min(1 - p, 0.99):.0%}"


def rush(ids, name, color, cut=False) -> dict:
    """Everything needed to draw one rush. x runs across the field as seen from behind the defense."""
    k = pd.DataFrame([dict(zip(KEY, ids))])
    row = S.merge(k, on=KEY).iloc[0]
    fr = F.merge(k, on=KEY).merge(X, on=KEY + ["t"], how="left").merge(GL, on=KEY + ["t"], how="left").sort_values("t")
    stop = row.time_to_pressure if cut else row.t_end  # cut: end the clip at the pressure
    fr = fr[fr.t <= stop + 1e-9].reset_index(drop=True)
    fr["acc"] = np.gradient(fr.s, fr.t)                # + = speeding up, - = slowing down
    sn = SNAP.merge(k, on=KEY).iloc[0]
    def_right = (53.3 - sn.y if sn.play_direction == "left" else sn.y) > 53.3 / 2   # lined up on the defense's right
    r = dict(name=name, color=color, row=row, cut=cut, fr=fr, sgn=-1.0 if def_right else 1.0, sack=row.sack > 0,
             pressed=pd.notna(row.time_to_pressure), t_end=fr.t.iat[-1],
             sus=SUS.merge(k, on=KEY).sustained_speed.iat[0])
    r["t_press"] = row.time_to_pressure if r["pressed"] else np.inf
    r["t_ghost"] = min(r["t_press"], r["t_end"])       # xP and the ghost QB stop at the pressure
    return r


def interp(r: dict, tt: np.ndarray, sgn: float) -> None:
    """Sub-frame series on the clip clock; after the rush ends, positions hold and chart series stop (nan)."""
    fr, live = r["fr"], tt <= r["t_end"] + 1e-9
    I = {c: np.interp(tt, fr.t, fr[c]) for c in ["inside", "d", "gd", "g_in"]}
    I["x"], I["gx"] = sgn * I["inside"], sgn * I["g_in"]
    for c in ["s", "acc"]:
        I[c] = np.where(live, np.interp(tt, fr.t, fr[c]), np.nan)
    xpv = fr.dropna(subset=["xp"])
    I["xp"] = np.where((tt >= xpv.t.min()) & (tt <= xpv.t.max()), np.interp(tt, xpv.t, 100 * xpv.xp), np.nan)
    I["vx"], I["vy"] = np.gradient(I["x"], tt), np.gradient(I["d"], tt)
    r["I"], r["n"] = I, int(live.sum()) - 1            # n = index of his last live sub-frame
    r["ig"] = int(np.argmin(np.abs(tt - r["t_ghost"])))
    r["miss"] = np.hypot(I["gx"][r["ig"]] - I["x"][r["n"]], I["gd"][r["ig"]] - I["d"][r["n"]])


def render(clip: str) -> None:
    cfg = CLIPS[clip]
    R = [rush(c["ids"], c["name"], col, c.get("cut", False)) for c, col in zip(cfg["rushes"], [BLUE, ORANGE])]
    for r in R:
        r["end_word"] = "SACK" if r["sack"] else "pressure" if r["cut"] else "ball out"
    solo, sgn = len(R) == 1, R[0]["sgn"]               # a comparison draws both rushes on the first one's side
    t_max = max(r["t_end"] for r in R)
    tt = np.round(np.arange(0, t_max + 1e-9, 0.1 / SUB), 4)
    for r in R:
        interp(r, tt, sgn)

    fig = plt.figure(figsize=(12, 6.75), dpi=100)
    gs = fig.add_gridspec(3, 2, width_ratios=[1, 1.05], top=0.86, bottom=0.13, left=0.04, right=0.97, hspace=0.32,
                          wspace=0.16)
    ax = fig.add_subplot(gs[:, 0])
    axs = [fig.add_subplot(gs[i, 1]) for i in range(3)]
    fig.text(0.02, 0.975, cfg["title"], fontsize=14, weight="bold", va="top")
    sub = (f"His path from the snap to the {'sack' if R[0]['sack'] else 'pressure' if R[0]['cut'] else 'throw'} (left) and his speed, acceleration "
           "and expected pressure at the same moment (right). Half speed.") if solo else \
        ("Both rushes start at the snap on the same clock (left), with speed, acceleration and expected pressure for "
         "each (right). Half speed.")
    fig.text(0.02, 0.928, sub, fontsize=10, color=INK2, va="top")
    note = ("Viewed from behind the defense. Ghost QB (open circle) = our estimate of where the untracked QB is, from "
            "pre-snap information; it is used up to the pressure and fades after. xP = the model's chance he creates "
            "a pressure within the next 1 s; it starts 0.5 s after the snap and stops at the pressure. Acceleration "
            "= rate of change of his speed. Arrow = his direction and speed.")
    for r in R:
        if r["sack"]:
            note += f" Star = the sack, where the QB really was ({r['miss']:.1f} yd from the ghost QB at the pressure)."
    if not solo:
        note += " Each path is drawn from the rusher's own alignment."
    fig.text(0.02, 0.012, textwrap.fill(note, 190), fontsize=7.8, color=MUTED, va="bottom")

    # --- field ---
    xs = np.concatenate([np.r_[r["I"]["x"], r["I"]["gx"][:r["ig"] + 1]] for r in R])
    ys = np.concatenate([np.r_[r["I"]["d"], r["I"]["gd"][:r["ig"] + 1]] for r in R])
    xlo, xhi, ylo, yhi = xs.min() - 3.5, xs.max() + 3.5, -2.2, ys.max() + 2.6
    ax.set_xlim(xlo, xhi)
    ax.set_ylim(ylo, yhi)
    ax.set_aspect("equal", adjustable="box")
    for y in np.arange(5, yhi, 5):
        ax.axhline(y, color=GRID, lw=1, zorder=0)
        ax.text(xlo + 0.2, y + 0.15, f"{y:.0f} yd deep", fontsize=7.5, color=MUTED)
    ax.axhline(0, color=INK2, lw=1.4, zorder=1)
    ax.text(xlo + 0.2, -0.25, "line of scrimmage", fontsize=8, color=INK2, va="top")
    ax.text(xlo + 0.2, -1.0, "offense's backfield ↑   " + ("toward the ball →" if sgn > 0 else "← toward the ball"),
            fontsize=7.5, color=MUTED, va="top")
    ax.set_xticks([])
    ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)
    clock = ax.text(xlo + 0.3, yhi - 0.3, "", fontsize=11, weight="bold", va="top", family="monospace",
                    bbox=dict(boxstyle="round,pad=0.45", fc=SURF, ec=GRID))
    marks = []                                         # (time, artist) revealed once the clock passes `time`

    def mark(r, t, text, off, color=INK2, star=False):
        i = min(int(np.argmin(np.abs(tt - t))), r["n"])
        p = (r["I"]["x"][i], r["I"]["d"][i])
        off = (off[0] * sgn, off[1])
        m = ax.scatter(*p, s=260 if star else 55, marker="*" if star else "o", color=INK if star else SURF,
                       edgecolor=SURF if star else r["color"], lw=1.6, zorder=7 if star else 5, visible=False)
        a = ax.annotate(text, p, xytext=off, textcoords="offset points", fontsize=8.5, color=color, va="center",
                        ha="left" if off[0] > 0 else "right", weight="bold" if star else "normal", visible=False,
                        arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7, shrinkB=6))
        marks.extend([(t, m), (t, a)])

    for j, r in enumerate(R):
        r["trail"], = ax.plot([], [], color=r["color"], lw=3, solid_capstyle="round", zorder=3)
        r["dot"] = ax.scatter([], [], s=190, color=r["color"], edgecolor=SURF, lw=2, zorder=6)
        r["arrow"] = ax.annotate("", xy=(0, 0), xytext=(0, 0), zorder=5,
                                 arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.8, mutation_scale=14))
        r["g_trail"], = ax.plot([], [], color=r["color"] if not solo else INK2, lw=1.1, ls="--", zorder=2)
        r["ghost"] = ax.scatter([], [], s=150, facecolor="none", edgecolor=INK if solo else r["color"], lw=1.8,
                                zorder=4)
        r["g_lab"] = ax.text(0, 0, "ghost QB" if j == 0 else "", fontsize=8, color=INK2, va="center",
                             ha="right" if sgn > 0 else "left")
        end_word, sep_press = r["end_word"], r["pressed"] and not r["cut"]
        if solo:
            row, off = r["row"], cfg["off"]
            mark(r, 0.5, f"0.5 s: get-off {row.speed_0p5:.1f} yd/s\n{pct(row.speed_0p5, S.speed_0p5)} of edge "
                 "rushes", off[0])
            mark(r, min(2.0, r["t_end"]), f"0.5 to 2.0 s: sustained speed {r['sus']:.1f} yd/s\n"
                 f"{pct(r['sus'], SUS.sustained_speed)} of edge rushes", off[1])
            if sep_press:
                mark(r, r["t_press"], f"{r['t_press']:.1f} s: pressure", off[2], color=ORANGE)
            mark(r, r["t_end"], f"{r['t_end']:.1f} s: {end_word}", off[3], color=ORANGE if r["cut"] else INK,
                 star=r["sack"])
        else:
            if sep_press:
                mark(r, r["t_press"], f"{r['t_press']:.1f} s: pressure", (-34, 4), color=r["color"])
            mark(r, r["t_end"], f"{r['t_end']:.1f} s: {end_word}", (-30, 24) if r["sack"] else (-26, 8 - 26 * j), color=r["color"],
                 star=r["sack"])
            ax.text(xhi - 0.3 if sgn > 0 else xlo + 0.3, 4.4 - 1.9 * j,
                    f"{r['name']}\nsustained speed {r['sus']:.1f} yd/s\n({pct(r['sus'], SUS.sustained_speed)} of "
                    "edge rushes)", fontsize=8.5, color=r["color"], weight="bold", va="top",
                    ha="right" if sgn > 0 else "left")

    # --- charts ---
    for a, (key, label, _) in zip(axs, CHARTS):
        v = np.concatenate([r["I"][key] for r in R])
        lim = {"s": (0, max(8, np.nanmax(v) + 0.6)), "acc": (np.nanmin(v) - 1.5, np.nanmax(v) + 1.5),
               "xp": (0, max(50, np.nanmax(v) + 8))}[key]
        a.set_xlim(0, t_max + 0.05)
        a.set_ylim(*lim)
        a.set_title(label, fontsize=10, weight="bold", loc="left", pad=4)
        a.grid(axis="y", color=GRID, lw=0.8)
        a.set_axisbelow(True)
        for r in R:
            if r["pressed"]:
                a.axvline(r["t_press"], color=ORANGE if solo else r["color"], lw=1, ls=":")
            a.axvline(r["t_end"], color=INK if solo else r["color"], lw=1, ls=":")
            r.setdefault("lines", []).append(a.plot([], [], color=r["color"] if not solo else
                                                    {"s": BLUE, "acc": AQUA, "xp": ORANGE}[key], lw=2.4)[0])
            r.setdefault("cdots", []).append(a.scatter([], [], s=45, color=r["lines"][-1].get_color(), edgecolor=SURF,
                                                       lw=1.2, zorder=5))
        if key != "xp":
            a.tick_params(labelbottom=False)
    a_s, a_a, a_x = axs
    cursors = [a.axvline(0, color=MUTED, lw=0.8) for a in axs]
    a_s.axvspan(0.5, 2.0, color=BLUE if solo else MUTED, alpha=0.08, lw=0)
    a_s.text(1.25, 0.5, "sustained-speed window", fontsize=7.5, color=INK2, ha="center")
    a_s.axvline(0.5, color=MUTED, lw=1, ls=":")
    top = a_s.get_ylim()[1] * 0.93
    a_s.text(0.46, top, "get-off", fontsize=7.5, color=INK2, ha="right", va="top")
    for r in R:
        col = r["color"] if not solo else None
        if r["pressed"] and not r["cut"]:
            a_s.text(r["t_press"] - 0.04, top, "pressure", fontsize=7.5, color=col or ORANGE, ha="right", va="top")
        a_s.text(r["t_end"] - 0.04, 0.5 if solo or r["sack"] else 1.5, r["end_word"].lower(),
                 fontsize=7.5, color=col or INK, ha="right")
    a_a.axhline(0, color=INK2, lw=0.8)
    a_a.text(t_max - 0.1, a_a.get_ylim()[1] - 0.4, "speeding up", fontsize=7.5, color=MUTED, va="top", ha="right")
    a_a.text(0.05, a_a.get_ylim()[0] + 0.4, "slowing down", fontsize=7.5, color=MUTED, va="bottom")
    a_x.set_xlabel("seconds after the snap")
    for j, r in enumerate(R[::-1]):                    # current values above each chart, right-aligned
        r["vals"] = [a.text(0.995 - 0.19 * j, 1.04, "", transform=a.transAxes, fontsize=10, weight="bold", ha="right",
                            va="bottom", color=ln.get_color()) for a, ln in zip(axs, r["lines"])]

    def draw(j):
        i = min(j, len(tt) - 1)
        clock.set_text(f"{tt[i]:.1f} s" + (f"   {R[0]['I']['s'][i]:.1f} yd/s   {R[0]['I']['acc'][i]:+.1f} yd/s²"
                                             if solo else ""))
        for t, art in marks:
            art.set_visible(tt[i] >= t - 1e-9)
        for cur in cursors:
            cur.set_xdata([tt[i], tt[i]])
        for r in R:
            I, k = r["I"], min(i, r["n"])
            x, y = I["x"][k], I["d"][k]
            r["trail"].set_data(I["x"][:k + 1], I["d"][:k + 1])
            r["dot"].set_offsets([[x, y]])
            r["arrow"].set_position((x, y))
            r["arrow"].xy = (x + 0.28 * I["vx"][k], y + 0.28 * I["vy"][k])   # 0.28 yd drawn per yd/s
            r["arrow"].set_visible(i <= r["n"])
            gi, live = min(i, r["ig"]), tt[i] <= r["t_ghost"] + 1e-9
            r["g_trail"].set_data(I["gx"][:gi + 1], I["gd"][:gi + 1])
            r["ghost"].set_offsets([[I["gx"][gi], I["gd"][gi]]])
            r["g_lab"].set_position((I["gx"][gi] - 0.5 * sgn, I["gd"][gi]))
            for art in (r["ghost"], r["g_lab"], r["g_trail"]):
                art.set_alpha(1 if live else 0.3)
            for ln, d_, v, (key, _, fmt) in zip(r["lines"], r["cdots"], r["vals"], CHARTS):
                ln.set_data(tt[:i + 1], I[key][:i + 1])
                seen = I[key][:i + 1][~np.isnan(I[key][:i + 1])]
                if np.isnan(I[key][i]):                # series not running: xP shows its peak, the rest their last
                    d_.set_offsets(np.empty((0, 2)))
                    v.set_text("" if len(seen) == 0 else (f"peak {seen.max():.0f}%" if key == "xp" else
                                                          fmt.format(seen[-1])))
                else:
                    d_.set_offsets([[tt[i], I[key][i]]])
                    v.set_text(fmt.format(I[key][i]))

    FuncAnimation(fig, draw, frames=len(tt) + HOLD, interval=1000 / FPS).save(FIG / f"video_{clip}.gif",
                                                                             writer=PillowWriter(fps=FPS))
    for name, t in [("mid", min(2.0, t_max)), ("end", t_max)]:   # stills for checking the layout
        draw(int(np.argmin(np.abs(tt - t))))
        fig.savefig(FIG / f"video_{clip}_{name}.png")
    plt.close(fig)
    print(f"wrote video_{clip}.gif ({(len(tt) + HOLD) / FPS:.1f} s): " + "; ".join(
        f"{r['name']}: get-off {r['row'].speed_0p5:.2f}, sustained {r['sus']:.2f}, pressure {r['t_press']:.1f}, "
        f"end {r['t_end']:.1f}, ghost miss {r['miss']:.2f}" for r in R))


if __name__ == "__main__":
    for c in sys.argv[1:] or CLIPS:
        render(c)
