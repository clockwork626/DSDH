# -*- coding: utf-8 -*-
"""生成六度分隔实验的全部图表"""
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.lines import Line2D
import networkx as nx
from build_network import build, analyze, START, END, SENSITIVE_EDGES

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.dpi"] = 160

PALETTE = {
    "学术·国内":   "#2E6FA7",
    "学术·海外":   "#4FA3D1",
    "图书馆·美国": "#2E9E8F",
    "智库":        "#C89B3C",
    "政治·美国":   "#C0392B",
    "数据·商业":   "#8E5BA8",
    "媒体":        "#7F8C8D",
}

G, meta = build()
R = analyze(G)
OUT = "."

# ============================================================
# 图 1  网络全景图（力导向布局 + 社群着色 + 主路径高亮）
# ============================================================
def fig_network():
    fig, ax = plt.subplots(figsize=(17, 12))
    pos = nx.kamada_kawai_layout(G)
    # 轻微斥力，避免标签重叠
    pos = nx.spring_layout(G, pos=pos, k=0.85, seed=11, iterations=250)

    for u, v in G.edges():
        if G[u][v]["evidence"] == "C":
            ax.plot(*zip(pos[u], pos[v]), color="#C9CED6", lw=0.7, ls=(0, (3, 3)), zorder=1)
        else:
            ax.plot(*zip(pos[u], pos[v]), color="#D5DAE1", lw=0.9, zorder=1)

    path = R["paths"][0]
    for a, b in zip(path[:-1], path[1:]):
        ax.plot(*zip(pos[a], pos[b]), color="#E74C3C", lw=4.2, alpha=0.85,
                solid_capstyle="round", zorder=2)

    for n, d in G.nodes(data=True):
        x, y = pos[n]
        c = PALETTE[d["community"]]
        if n == START:
            ax.scatter(x, y, s=900, color="#1F6FEB", zorder=4, edgecolors="white", linewidths=2.5)
        elif n == END:
            ax.scatter(x, y, s=900, color="#D93025", zorder=4, edgecolors="white", linewidths=2.5)
        else:
            s = 240 + 2600 * R["betweenness"][n]
            ax.scatter(x, y, s=s, color=c, zorder=3, edgecolors="white", linewidths=1.4,
                       alpha=0.92)
            if d["real"] == "fictional":
                ax.scatter(x, y, s=s, facecolors="none", edgecolors="#444", linewidths=1.6,
                           linestyle="--", zorder=4)
        ax.text(x, y - 0.055, n, ha="center", va="top", fontsize=9.5,
                color="#1A1A1A", zorder=5,
                bbox=dict(boxstyle="round,pad=0.16", fc="white", ec="none", alpha=0.78))

    handles = [mpatches.Patch(color=c, label=k) for k, c in PALETTE.items()]
    handles += [
        Line2D([0], [0], color="#E74C3C", lw=4, label=f"最短路径（{R['hops']} 跳）"),
        Line2D([0], [0], color="#D5DAE1", lw=1, label="常规关系边"),
        Line2D([0], [0], color="#C9CED6", lw=1, ls=":", label="教学构造边（虚构角色）"),
        Line2D([0], [0], marker="o", color="w", mfc="#1F6FEB", ms=11, label="起点 朱紫怡"),
        Line2D([0], [0], marker="o", color="w", mfc="#D93025", ms=11, label="终点 特朗普"),
        Line2D([0], [0], marker="o", color="w", mfc="none", mec="#444", ms=10, ls="--",
               label="虚构教学角色（虚线圈）"),
    ]
    ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, -0.02),
              fontsize=10, frameon=True, facecolor="white", edgecolor="#DDD", ncol=6)
    ax.set_title(
        f"图1  小世界网络全景：朱紫怡（苏州大学图书情报研一）→ 特朗普（美国第47任总统）\n"
        f"{R['n_nodes']} 节点 · {R['n_edges']} 边 · 7 个社群 · 最短路径 {R['hops']} 跳 · "
        f"{R['n_variants']} 条 6° 变体 · σ = {R['sigma']:.2f}",
        fontsize=14, fontweight="bold", pad=16)
    ax.axis("off")
    ax.margins(0.09)
    fig.tight_layout()
    fig.savefig(f"{OUT}/fig1_network.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


# ============================================================
# 图 2  主路径 6 跳链路图（横向流程）
# ============================================================
def fig_path():
    path = R["paths"][0]
    rels = R["path_rels"][0]
    evis = R["path_evi"][0]
    fig, ax = plt.subplots(figsize=(16, 6.2))
    n = len(path)
    xs = list(range(n))
    y = 0

    for i in range(n - 1):
        ax.annotate("", xy=(xs[i + 1] - 0.33, y), xytext=(xs[i] + 0.33, y),
                    arrowprops=dict(arrowstyle="-|>,head_width=0.32,head_length=0.7",
                                    color="#E74C3C", lw=3))
        ec = {"A": "#1E8449", "B": "#B9770E", "C": "#7D7D7D"}[evis[i]]
        ax.text((xs[i] + xs[i + 1]) / 2, y + 0.20, rels[i], ha="center", va="bottom",
                fontsize=11, fontweight="bold", color="#222")
        ax.text((xs[i] + xs[i + 1]) / 2, y - 0.22, f"证据 {evis[i]} 级",
                ha="center", va="top", fontsize=9, color=ec, fontweight="bold")

    for i, name in enumerate(path):
        d = G.nodes[name]
        c = "#1F6FEB" if name == START else ("#D93025" if name == END else PALETTE[d["community"]])
        ax.add_patch(mpatches.FancyBboxPatch(
            (xs[i] - 0.30, y - 0.16), 0.60, 0.32,
            boxstyle="round,pad=0.02,rounding_size=0.06",
            fc=c, ec="white", lw=2.5, zorder=3))
        ax.text(xs[i], y + 0.005, name, ha="center", va="center", fontsize=11.5,
                color="white", fontweight="bold", zorder=4)
        ax.text(xs[i], y - 0.42, f"第 {i} 跳" if i else "起点", ha="center", va="top",
                fontsize=9.5, color="#555")
        tag = {"public": "真实公众", "nonpublic": "真实非公众", "fictional": "虚构角色"}[d["real"]]
        ax.text(xs[i], y - 0.60, f"[{d['community']}]\n{tag}", ha="center", va="top",
                fontsize=8.5, color="#777", linespacing=1.5)

    desc = "\n".join(f"{i}. {name}：{G.nodes[name]['desc']}" for i, name in enumerate(path))
    ax.text(0, -1.35, desc, ha="left", va="top", fontsize=10, color="#333", linespacing=1.75,
            bbox=dict(boxstyle="round,pad=0.7", fc="#F6F8FA", ec="#DDE2E8"))

    ax.text(0, 0.92,
            f"路径 #1（{R['n_variants']} 条 {R['hops']} 跳变体之一）｜ 关系链："
            + " → ".join(rels),
            ha="left", va="center", fontsize=11, color="#222", fontweight="bold")

    ax.set_xlim(-0.55, n - 0.45)
    ax.set_ylim(-3.6, 1.15)
    ax.axis("off")
    ax.set_title("图2  最短路径链路拆解：恰好 6 跳", fontsize=15, fontweight="bold", pad=12)
    fig.tight_layout()
    fig.savefig(f"{OUT}/fig2_path.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


# ============================================================
# 图 3  介数中心性 + 度中心性
# ============================================================
def fig_centrality():
    top = list(R["betweenness"].items())[:14]
    names = [k for k, _ in top][::-1]
    vals = [v for _, v in top][::-1]
    colors = [PALETTE[G.nodes[n]["community"]] for n in names]
    colors = ["#D93025" if n == END else ("#1F6FEB" if n == START else c)
              for n, c in zip(names, colors)]

    fig, axes = plt.subplots(1, 2, figsize=(15.5, 7.2))
    ax = axes[0]
    ax.barh(names, vals, color=colors, height=0.68, edgecolor="white")
    for i, v in enumerate(vals):
        ax.text(v + 0.006, i, f"{v:.3f}", va="center", fontsize=9.5, color="#333")
    ax.set_xlabel("介数中心性（Brandes，归一化）", fontsize=11)
    ax.set_title("桥梁节点：谁在连接两个世界", fontsize=13, fontweight="bold")
    ax.grid(axis="x", ls="--", alpha=0.35)
    ax.set_axisbelow(True)
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)

    ax = axes[1]
    deg = sorted(R["degree_c"].items(), key=lambda x: -x[1])[:14][::-1]
    n2 = [k for k, _ in deg]
    v2 = [v for _, v in deg]
    c2 = ["#D93025" if n == END else ("#1F6FEB" if n == START else PALETTE[G.nodes[n]["community"]])
          for n in n2]
    ax.barh(n2, v2, color=c2, height=0.68, edgecolor="white")
    for i, v in enumerate(v2):
        ax.text(v + 0.006, i, f"{v:.3f}", va="center", fontsize=9.5, color="#333")
    ax.set_xlabel("度中心性（归一化）", fontsize=11)
    ax.set_title("枢纽节点：谁认识最多人", fontsize=13, fontweight="bold")
    ax.grid(axis="x", ls="--", alpha=0.35)
    ax.set_axisbelow(True)
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)

    fig.suptitle("图3  中心性分析：介数（桥接）vs 度（枢纽）", fontsize=15, fontweight="bold", y=0.99)
    fig.tight_layout()
    fig.savefig(f"{OUT}/fig3_centrality.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


# ============================================================
# 图 4  小世界判据 + 随机图对照
# ============================================================
def fig_smallworld():
    fig, axes = plt.subplots(1, 3, figsize=(16, 5.4))

    ax = axes[0]
    bars = ax.bar(["本网络 C", "随机图 C_rand"], [R["clustering"], R["c_rand"]],
                  color=["#2E6FA7", "#BFC6CF"], width=0.55, edgecolor="white")
    for b, v in zip(bars, [R["clustering"], R["c_rand"]]):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.008, f"{v:.3f}",
                ha="center", fontsize=11, fontweight="bold")
    ax.set_ylabel("平均聚类系数", fontsize=11)
    ax.set_title("① 聚类系数：高出随机图 %.1f 倍" % (R["clustering"] / R["c_rand"]),
                 fontsize=12, fontweight="bold")
    ax.set_ylim(0, max(R["clustering"], R["c_rand"]) * 1.3)
    ax.grid(axis="y", ls="--", alpha=0.35); ax.set_axisbelow(True)

    ax = axes[1]
    vals = [R["avg_path"], R["l_rand"], math.log2(R["n_nodes"])]
    bars = ax.bar(["本网络 L", "随机图 L_rand", "log2(N)"], vals,
                  color=["#2E9E8F", "#BFC6CF", "#D8B4A0"], width=0.55, edgecolor="white")
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.06, f"{v:.2f}",
                ha="center", fontsize=11, fontweight="bold")
    ax.axhline(6, color="#C0392B", ls="--", lw=1.6)
    ax.text(2.42, 6.08, "六度阈值 = 6", color="#C0392B", fontsize=9.5, ha="right")
    ax.set_ylabel("平均最短路径长度（跳）", fontsize=11)
    ax.set_title("② 平均路径：远小于 log2(N)", fontsize=12, fontweight="bold")
    ax.set_ylim(0, 7)
    ax.grid(axis="y", ls="--", alpha=0.35); ax.set_axisbelow(True)

    ax = axes[2]
    bars = ax.bar(["σ = (C/C_rand)/(L/L_rand)"], [R["sigma"]], color="#C0392B",
                  width=0.38, edgecolor="white")
    ax.text(0, R["sigma"] + 0.08, f"{R['sigma']:.2f}", ha="center",
            fontsize=15, fontweight="bold", color="#C0392B")
    ax.axhline(1, color="#444", ls="--", lw=1.6)
    ax.set_xlim(-0.55, 0.55)
    ax.text(0.30, 1.10, "判据阈值 σ > 1", fontsize=10, color="#444", ha="left")
    ax.set_ylim(0, R["sigma"] * 1.25)
    ax.set_ylabel("小世界系数 σ", fontsize=11)
    ax.set_title("③ Watts-Strogatz 判据：通过", fontsize=12, fontweight="bold")
    ax.set_xticks([])
    ax.grid(axis="y", ls="--", alpha=0.35); ax.set_axisbelow(True)

    for a in axes:
        for s in ["top", "right"]:
            a.spines[s].set_visible(False)

    fig.suptitle(
        f"图4  小世界性检验：N={R['n_nodes']}，E={R['n_edges']}，"
        f"C={R['clustering']:.3f} vs C_rand={R['c_rand']:.3f}，"
        f"L={R['avg_path']:.2f} vs L_rand={R['l_rand']:.2f}",
        fontsize=14, fontweight="bold", y=1.02)
    fig.tight_layout()
    fig.savefig(f"{OUT}/fig4_smallworld.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


# ============================================================
# 图 5  38 条 6° 变体的结构分解 + 证据等级
# ============================================================
def fig_variants():
    fig, axes = plt.subplots(1, 3, figsize=(16.5, 5.6))

    # (a) 变体按"第4跳中转站"分组
    ax = axes[0]
    groups = {}
    for p in R["paths"]:
        groups[p[4]] = groups.get(p[4], 0) + 1
    items = sorted(groups.items(), key=lambda x: -x[1])
    ax.bar([k for k, _ in items], [v for _, v in items],
           color=[PALETTE[G.nodes[k]["community"]] for k, _ in items],
           width=0.6, edgecolor="white")
    for i, (_, v) in enumerate(items):
        ax.text(i, v + 0.25, str(v), ha="center", fontsize=11, fontweight="bold")
    ax.set_ylabel("变体数量", fontsize=11)
    ax.set_title("① 第 4 跳中转站分布", fontsize=12, fontweight="bold")
    ax.set_ylim(0, max(v for _, v in items) * 1.25)
    ax.tick_params(axis="x", rotation=20)
    ax.grid(axis="y", ls="--", alpha=0.35); ax.set_axisbelow(True)

    # (b) 变体按"第5跳入圈人"分组
    ax = axes[1]
    g5 = {}
    for p in R["paths"]:
        g5[p[5]] = g5.get(p[5], 0) + 1
    items = sorted(g5.items(), key=lambda x: -x[1])[::-1]
    ax.barh([k for k, _ in items], [v for _, v in items],
            color=[PALETTE[G.nodes[k]["community"]] for k, _ in items],
            height=0.66, edgecolor="white")
    for i, (_, v) in enumerate(items):
        ax.text(v + 0.10, i, str(v), va="center", fontsize=10.5, fontweight="bold")
    ax.set_xlabel("变体数量", fontsize=11)
    ax.set_title("② 第 5 跳「入圈人」分布", fontsize=12, fontweight="bold")
    ax.set_xlim(0, max(v for _, v in items) * 1.22)
    ax.grid(axis="x", ls="--", alpha=0.35); ax.set_axisbelow(True)

    # (c) 证据等级构成
    ax = axes[2]
    order = ["A", "B", "C"]
    labels = {"A": "A 级\n公开可查证", "B": "B 级\n合理推断", "C": "C 级\n教学构造"}
    colors = {"A": "#1E8449", "B": "#B9770E", "C": "#9AA0A6"}
    pe = R["path_evi_counts"]
    tot = sum(pe.values())
    vals = [pe.get(k, 0) for k in order]
    bars = ax.bar([labels[k] for k in order], vals,
                  color=[colors[k] for k in order], width=0.6, edgecolor="white")
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 1.2,
                f"{v} 段\n{v/tot*100:.0f}%", ha="center", fontsize=10.5, fontweight="bold")
    ax.set_ylabel("路径边段数", fontsize=11)
    ax.set_title("③ 路径证据等级构成", fontsize=12, fontweight="bold")
    ax.set_ylim(0, max(vals) * 1.32)
    ax.grid(axis="y", ls="--", alpha=0.35); ax.set_axisbelow(True)

    for a in axes:
        for s in ["top", "right"]:
            a.spines[s].set_visible(False)

    fig.suptitle(f"图5  {R['n_variants']} 条 {R['hops']} 跳最短路径变体的结构分解",
                 fontsize=15, fontweight="bold", y=1.02)
    fig.tight_layout()
    fig.savefig(f"{OUT}/fig5_variants.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


# ============================================================
# 图 6  敏感性分析 + 社群/关系结构
# ============================================================
def fig_sensitivity():
    fig, axes = plt.subplots(1, 3, figsize=(16.5, 5.6))

    ax = axes[0]
    base = R["hops"]
    labels, vals, notes = ["基准网络"], [base], [f"{R['n_variants']} 条变体"]
    for u, v, rel, ev, note in SENSITIVE_EDGES:
        G2, _ = build([(u, v, rel, ev, note)])
        labels.append(f"+{u}\n{v}")
        vals.append(nx.shortest_path_length(G2, START, END))
        notes.append("公开可查证")
    G3, _ = build(SENSITIVE_EDGES)
    labels.append("三条全加")
    vals.append(nx.shortest_path_length(G3, START, END))
    notes.append("下界估计")

    cols = ["#2E6FA7"] + ["#C89B3C"] * len(SENSITIVE_EDGES) + ["#C0392B"]
    bars = ax.bar(labels, vals, color=cols, width=0.58, edgecolor="white")
    for b, v, nt in zip(bars, vals, notes):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.12, f"{v} 跳",
                ha="center", fontsize=12.5, fontweight="bold")
        ax.text(b.get_x() + b.get_width() / 2, v * 0.45, nt, ha="center",
                fontsize=8.5, color="white", fontweight="bold")
    ax.axhline(6, color="#C0392B", ls="--", lw=1.4)
    ax.text(4.45, 6.10, "六度阈值", color="#C0392B", fontsize=9.5, ha="right")
    ax.set_ylabel("最短路径长度（跳）", fontsize=11)
    ax.set_ylim(0, 7.4)
    ax.set_title("① 敏感性：补边后路径缩短", fontsize=12, fontweight="bold")
    ax.tick_params(axis="x", labelsize=9)
    ax.grid(axis="y", ls="--", alpha=0.35); ax.set_axisbelow(True)

    # (b) 社群规模
    ax = axes[1]
    items = sorted(R["comm_sizes"].items(), key=lambda x: -x[1])
    ax.barh([k for k, _ in items][::-1], [v for _, v in items][::-1],
            color=[PALETTE[k] for k, _ in items][::-1], height=0.62, edgecolor="white")
    for i, (_, v) in enumerate(list(items)[::-1]):
        ax.text(v + 0.25, i, str(v), va="center", fontsize=10.5, fontweight="bold")
    ax.set_xlabel("节点数", fontsize=11)
    ax.set_title(f"② 社群规模（模块化 Q={R['modularity']:.3f}）", fontsize=12, fontweight="bold")
    ax.set_xlim(0, max(v for _, v in items) * 1.18)
    ax.grid(axis="x", ls="--", alpha=0.35); ax.set_axisbelow(True)

    # (c) 关系类型
    ax = axes[2]
    items = sorted(R["rel_counts"].items(), key=lambda x: -x[1])[:12][::-1]
    ax.barh([k for k, _ in items], [v for _, v in items],
            color="#4A6FA5", height=0.62, edgecolor="white")
    for i, (_, v) in enumerate(items):
        ax.text(v + 0.25, i, str(v), va="center", fontsize=10, fontweight="bold")
    ax.set_xlabel("边数", fontsize=11)
    ax.set_title(f"③ 关系类型（共 {len(R['rel_counts'])} 种）", fontsize=12, fontweight="bold")
    ax.set_xlim(0, max(v for _, v in items) * 1.18)
    ax.grid(axis="x", ls="--", alpha=0.35); ax.set_axisbelow(True)

    for a in axes:
        for s in ["top", "right"]:
            a.spines[s].set_visible(False)

    fig.suptitle("图6  稳健性检验与网络构成", fontsize=15, fontweight="bold", y=1.02)
    fig.tight_layout()
    fig.savefig(f"{OUT}/fig6_sensitivity.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    fig_network();   print("✓ fig1_network.png")
    fig_path();      print("✓ fig2_path.png")
    fig_centrality();print("✓ fig3_centrality.png")
    fig_smallworld();print("✓ fig4_smallworld.png")
    fig_variants();  print("✓ fig5_variants.png")
    fig_sensitivity();print("✓ fig6_sensitivity.png")
