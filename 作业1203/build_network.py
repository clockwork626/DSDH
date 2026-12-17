# -*- coding: utf-8 -*-
"""
六度分隔综合实验：朱紫怡（苏州大学图书情报研一） —— 唐纳德·特朗普（美国第47任总统）
构建小型世界网络 -> BFS 最短路径 -> Brandes 介数中心性 -> Watts-Strogatz 小世界判据
"""
import json, math, itertools
import networkx as nx

# ============================================================
# 1. 节点定义
#    real: 'public' 真实公众人物/机构 | 'nonpublic' 真实非公众人物（公开可查）
#          'fictional' 虚构教学角色（仅用于补足网络连通性）
# ============================================================
NODES = [
    # ---- 学术·国内（苏州大学社会学院/历史文化学院 档案与电子政务系 + 国内同行）----
    ("朱紫怡",   "学术·国内", "nonpublic", "起点｜苏州大学图书情报（MLIS）研一在读"),
    ("李卓卓",   "学术·国内", "nonpublic", "苏大档案与电子政务系副教授、情报学硕导；UIUC iSchool 访学一年"),
    ("徐芳",     "学术·国内", "public",    "苏大特聘教授、博导、MLIS 专业负责人；ASIST 会员、AJIST 编委"),
    ("丁家友",   "学术·国内", "nonpublic", "苏大副研究员、硕导；东吴智库研究员；档案数据治理"),
    ("聂云霞",   "学术·国内", "public",    "苏大特聘教授、博导；国家级档案专家"),
    ("周毅",     "学术·国内", "public",    "苏大教授、博导；档案学"),
    ("张照余",   "学术·国内", "public",    "苏大教授；档案学学科带头人"),
    ("鞠英杰",   "学术·国内", "public",    "苏大教授；图书馆学"),
    ("王芹",     "学术·国内", "nonpublic", "苏大档案与电子政务系教授"),
    ("高俊宽",   "学术·国内", "nonpublic", "苏大档案与电子政务系副教授"),
    ("李雅",     "学术·国内", "nonpublic", "苏大档案与电子政务系教师"),
    ("邵国松",   "学术·国内", "public",    "上海交大媒体与传播学院教授；研究剑桥分析「心理绘图术」"),
    ("周文泓",   "学术·国内", "public",    "中国人民大学信息资源管理学院副教授"),
    ("许炜",     "学术·国内", "nonpublic", "江苏科技大学张家港校区商学院；与李卓卓、丁家友合著"),
    ("东吴智库", "学术·国内", "public",    "苏州大学东吴智库（校级智库）"),
    ("王老师",   "学术·国内", "fictional", "虚构教学角色｜泛指苏大图情课程授课教师"),
    ("师姐A",    "学术·国内", "fictional", "虚构教学角色｜同门高年级研究生"),
    ("同学B",    "学术·国内", "fictional", "虚构教学角色｜同届研究生"),
    ("馆员C",    "学术·国内", "fictional", "虚构教学角色｜高校图书馆馆员"),

    # ---- 学术·海外 ----
    ("UIUC iSchool", "学术·海外", "public", "美国伊利诺伊大学香槟分校信息学院"),
    ("ASIST",        "学术·海外", "public", "美国情报科学与技术学会（Association for Information Science and Technology）"),
    ("AJIST",        "学术·海外", "public", "The American Journal of Information Science and Technology"),
    ("UNiSA",        "学术·海外", "public", "澳大利亚南澳大学数学与信息技术学院"),
    ("埃塞克斯大学", "学术·海外", "public", "英国埃塞克斯大学（University of Essex）"),
    ("布里安特",     "学术·海外", "public", "埃玛·布里安特｜埃塞克斯大学讲师，传播与宣传事务研究者"),

    # ---- 图书馆·美国 ----
    ("ALA",          "图书馆·美国", "public", "美国图书馆协会（American Library Association）"),
    ("IMLS",         "图书馆·美国", "public", "美国博物馆与图书馆服务署（Institute of Museum and Library Services）"),
    ("美国国会图书馆", "图书馆·美国", "public", "Library of Congress"),
    ("NARA",         "图书馆·美国", "public", "美国国家档案和记录管理局"),
    ("卡拉·海登",    "图书馆·美国", "public", "前美国国会图书馆馆长，2025年5月被解职"),

    # ---- 智库 ----
    ("传统基金会",   "智库", "public", "The Heritage Foundation"),
    ("AEI",          "智库", "public", "美国企业研究所（American Enterprise Institute）"),
    ("助理研究员D",  "智库", "fictional", "虚构教学角色｜泛指智库助理研究员"),

    # ---- 政治·美国 ----
    ("特朗普",       "政治·美国", "public", "终点｜美国第45、47任总统，2025年1月20日就任第47任"),
    ("斯蒂芬·米勒",  "政治·美国", "public", "白宫办公厅主任（2026年11月9日起）"),
    ("苏茜·怀尔斯",  "政治·美国", "public", "前白宫办公厅主任，2026年11月调任特朗普政治运营团队"),
    ("纳瓦罗",       "政治·美国", "public", "彼得·纳瓦罗｜贸易顾问"),
    ("蓬佩奥",       "政治·美国", "public", "前国务卿"),
    ("博尔顿",       "政治·美国", "public", "前总统国家安全事务助理"),
    ("班农",         "政治·美国", "public", "史蒂夫·班农｜2016 特朗普竞选团队执行长"),
    ("帕斯卡尔",     "政治·美国", "public", "布拉德·帕斯卡尔｜2016 竞选数字广告与数据战略负责人"),
    ("小特朗普",     "政治·美国", "public", "唐纳德·特朗普 Jr."),

    # ---- 数据·商业 ----
    ("剑桥分析",     "数据·商业", "public", "Cambridge Analytica（2018年5月停运）"),
    ("尼克斯",       "数据·商业", "public", "亚历山大·尼克斯｜剑桥分析 CEO"),
    ("默瑟",         "数据·商业", "public", "罗伯特·默瑟｜剑桥分析主要投资人、共和党大额捐助者"),
    ("脸书",         "数据·商业", "public", "Facebook（Meta）"),

    # ---- 媒体 ----
    ("布赖特巴特",   "媒体", "public", "Breitbart News 布赖特巴特新闻网"),
    ("英国第4频道",  "媒体", "public", "Channel 4 News（2018年播出剑桥分析秘密调查录像）"),
]

# ============================================================
# 2. 边定义 (u, v, 关系类型, 证据等级)
#    证据等级: A=公开可查证 | B=合理推断（有间接依据） | C=教学构造
# ============================================================
EDGES = [
    # ---------- L0 -> L1：起点的一度接触（授课 / 同门） ----------
    ("朱紫怡", "李卓卓", "授课", "B"),
    ("朱紫怡", "徐芳",   "授课", "B"),
    ("朱紫怡", "丁家友", "授课", "B"),
    ("朱紫怡", "王老师", "授课", "C"),
    ("朱紫怡", "师姐A",  "同门", "C"),
    ("朱紫怡", "同学B",  "同门", "C"),

    # ---------- 苏大图情档教师内部网络（同事 / 合著） ----------
    ("李卓卓", "徐芳",   "同事", "A"),
    ("李卓卓", "丁家友", "同事", "A"),
    ("李卓卓", "聂云霞", "同事", "A"),
    ("李卓卓", "周毅",   "同事", "A"),
    ("李卓卓", "王芹",   "同事", "A"),
    ("李卓卓", "李雅",   "同事", "A"),
    ("李卓卓", "许炜",   "合著", "A"),
    ("李卓卓", "丁家友", "合著", "A"),
    ("李卓卓", "王老师", "同事", "C"),
    ("徐芳",   "聂云霞", "同事", "A"),
    ("徐芳",   "周毅",   "同事", "A"),
    ("徐芳",   "张照余", "同事", "A"),
    ("徐芳",   "丁家友", "同事", "A"),
    ("徐芳",   "鞠英杰", "同事", "A"),
    ("丁家友", "周毅",   "同事", "A"),
    ("丁家友", "高俊宽", "同事", "A"),
    ("丁家友", "李雅",   "同事", "A"),
    ("丁家友", "张照余", "同事", "A"),
    ("聂云霞", "周毅",   "同事", "A"),
    ("聂云霞", "王芹",   "同事", "A"),
    ("周毅",   "张照余", "同事", "A"),
    ("张照余", "鞠英杰", "同事", "A"),
    ("鞠英杰", "王芹",   "同事", "A"),
    ("王芹",   "高俊宽", "同事", "A"),
    ("高俊宽", "李雅",   "同事", "A"),
    ("王老师", "高俊宽", "同事", "C"),
    ("师姐A",  "同学B",  "同门", "C"),
    ("师姐A",  "馆员C",  "同事", "C"),
    ("同学B",  "助理研究员D", "同事", "C"),

    # ---------- 国内学术外溢：智库 / 会议 / 引用 ----------
    ("丁家友", "东吴智库", "学会", "A"),
    ("李卓卓", "东吴智库", "学会", "B"),
    ("助理研究员D", "东吴智库", "同事", "C"),
    ("丁家友", "周文泓", "学术会议", "A"),
    ("周文泓", "邵国松", "学术会议", "B"),
    ("李卓卓", "邵国松", "学术会议", "B"),
    ("丁家友", "邵国松", "学术会议", "B"),
    ("李卓卓", "馆员C",  "同事", "C"),

    # ---------- L1 -> L2：出海学术（访学 / 学会 / 编委） ----------
    ("李卓卓", "UIUC iSchool", "访学", "A"),
    ("徐芳",   "ASIST",        "学会", "A"),
    ("徐芳",   "AJIST",        "编委", "A"),
    ("徐芳",   "UNiSA",        "访学", "A"),
    ("AJIST",  "ASIST",        "学会", "A"),
    ("UNiSA",  "ASIST",        "学会", "B"),

    # ---------- L2 -> L3：学术共同体 -> 行业组织 / 研究对象 ----------
    ("UIUC iSchool", "ALA",          "学术合作", "B"),
    ("ASIST",        "ALA",          "政策倡导", "B"),
    ("UIUC iSchool", "埃塞克斯大学", "学术合作", "B"),
    ("ASIST",        "埃塞克斯大学", "学术合作", "B"),
    ("埃塞克斯大学", "布里安特",     "任职",     "A"),
    ("邵国松",       "布里安特",     "论文引用", "B"),

    # ---------- L3 -> L4：行业组织 -> 联邦机构 / 智库 ----------
    ("ALA", "IMLS",         "政策倡导", "A"),
    ("ALA", "美国国会图书馆", "政策倡导", "B"),
    ("ALA", "NARA",         "政策倡导", "B"),
    ("ALA", "传统基金会",   "政策辩论", "B"),
    ("ALA", "AEI",          "政策辩论", "B"),
    ("布里安特", "剑桥分析", "研究对象", "A"),
    ("ALA", "剑桥分析",     "政策辩论", "B"),

    # ---------- L4 -> L5：联邦机构 / 智库 / 数据公司 -> 权力核心圈 ----------
    ("IMLS",           "斯蒂芬·米勒", "行政任免", "B"),
    ("IMLS",           "苏茜·怀尔斯", "行政任免", "B"),
    ("美国国会图书馆", "卡拉·海登",   "行政任免", "A"),
    ("NARA",           "苏茜·怀尔斯", "行政任免", "B"),
    ("传统基金会",     "纳瓦罗",       "政策咨询", "B"),
    ("传统基金会",     "蓬佩奥",       "政策咨询", "B"),
    ("传统基金会",     "博尔顿",       "政策咨询", "B"),
    ("传统基金会",     "斯蒂芬·米勒", "政策咨询", "B"),
    ("AEI",            "纳瓦罗",       "政策咨询", "B"),
    ("AEI",            "博尔顿",       "政策咨询", "B"),
    ("AEI",            "蓬佩奥",       "政策咨询", "B"),
    ("传统基金会",     "AEI",          "政策咨询", "A"),
    ("剑桥分析",       "尼克斯",       "任职",     "A"),
    ("剑桥分析",       "默瑟",         "投资",     "A"),
    ("剑桥分析",       "班农",         "任职",     "A"),
    ("剑桥分析",       "帕斯卡尔",     "数据合作", "B"),
    ("剑桥分析",       "脸书",         "数据合作", "A"),
    ("剑桥分析",       "英国第4频道",  "采访",     "A"),

    # ---------- L5 -> L6：权力核心圈 -> 特朗普 ----------
    ("斯蒂芬·米勒", "特朗普",     "竞选团队", "A"),
    ("苏茜·怀尔斯", "特朗普",     "竞选团队", "A"),
    ("卡拉·海登",   "特朗普",     "行政任免", "A"),
    ("纳瓦罗",      "特朗普",     "政策咨询", "A"),
    ("蓬佩奥",      "特朗普",     "政策咨询", "A"),
    ("博尔顿",      "特朗普",     "政策咨询", "A"),
    ("默瑟",        "特朗普",     "竞选团队", "A"),
    ("班农",        "特朗普",     "竞选团队", "A"),
    ("帕斯卡尔",    "特朗普",     "竞选团队", "A"),
    ("脸书",        "特朗普",     "竞选团队", "B"),
    ("小特朗普",    "特朗普",     "家人",     "A"),
    ("班农",        "布赖特巴特", "任职",     "A"),
    ("尼克斯",      "英国第4频道", "采访",     "A"),
]

# 敏感性分析：额外加入的"直连边"（均为公开可查证关系）
SENSITIVE_EDGES = [
    ("NARA",   "特朗普",   "行政任免", "A", "2022年 NARA 要求司法部彻查特朗普私藏白宫文件"),
    ("邵国松", "剑桥分析", "研究对象", "A", "邵国松《传媒观察》2021年第11期以剑桥分析为直接研究对象"),
    ("ALA",    "特朗普",   "政策辩论", "A", "ALA 就 IMLS 裁撤与联邦图书馆经费公开反对特朗普政府"),
]

START, END = "朱紫怡", "特朗普"


def build(extra=()):
    G = nx.Graph()
    meta = {n[0]: n for n in NODES}
    for name, comm, real, desc in NODES:
        G.add_node(name, community=comm, real=real, desc=desc)
    for u, v, rel, ev in EDGES:
        G.add_edge(u, v, rel=rel, evidence=ev)
    for u, v, rel, ev, _ in extra:
        G.add_edge(u, v, rel=rel, evidence=ev)
    return G, meta


def analyze(G):
    r = {}
    r["n_nodes"] = G.number_of_nodes()
    r["n_edges"] = G.number_of_edges()
    r["density"] = nx.density(G)
    r["avg_degree"] = 2 * G.number_of_edges() / G.number_of_nodes()
    r["connected"] = nx.is_connected(G)
    r["diameter"] = nx.diameter(G)
    r["avg_path"] = nx.average_shortest_path_length(G)
    r["clustering"] = nx.average_clustering(G)
    r["transitivity"] = nx.transitivity(G)

    # 随机图基准 (Erdos-Renyi, 同 N 同 E)
    n, m = G.number_of_nodes(), G.number_of_edges()
    c_rand = (2 * m / n) / (n - 1)
    l_rand = math.log(n) / math.log(2 * m / n)
    r["c_rand"] = c_rand
    r["l_rand"] = l_rand
    r["sigma"] = (r["clustering"] / c_rand) / (r["avg_path"] / l_rand)
    r["log_n"] = math.log(n)

    # BFS 最短路径
    r["hops"] = nx.shortest_path_length(G, START, END)
    paths = list(nx.all_shortest_paths(G, START, END))
    r["n_variants"] = len(paths)
    r["paths"] = paths
    r["path_rels"] = [[G[a][b]["rel"] for a, b in zip(p[:-1], p[1:])] for p in paths]
    r["path_evi"] = [[G[a][b]["evidence"] for a, b in zip(p[:-1], p[1:])] for p in paths]

    # Brandes 介数中心性
    bc = nx.betweenness_centrality(G, normalized=True)
    r["betweenness"] = dict(sorted(bc.items(), key=lambda x: -x[1]))
    r["degree_c"] = nx.degree_centrality(G)

    # Newman 模块化
    comms = list(nx.community.greedy_modularity_communities(G))
    r["modularity"] = nx.community.modularity(G, comms)
    r["n_modules"] = len(comms)

    # 关系类型 / 证据等级统计
    rels, evis = {}, {}
    for u, v, d in G.edges(data=True):
        rels[d["rel"]] = rels.get(d["rel"], 0) + 1
        evis[d["evidence"]] = evis.get(d["evidence"], 0) + 1
    r["rel_counts"] = dict(sorted(rels.items(), key=lambda x: -x[1]))
    r["evi_counts"] = evis

    # 社群规模
    cs = {}
    for n_, d in G.nodes(data=True):
        cs[d["community"]] = cs.get(d["community"], 0) + 1
    r["comm_sizes"] = cs
    rc = {}
    for n_, d in G.nodes(data=True):
        rc[d["real"]] = rc.get(d["real"], 0) + 1
    r["real_counts"] = rc

    # 证据等级分布（仅最短路径上的边）
    pe = {}
    for lst in r["path_evi"]:
        for e in lst:
            pe[e] = pe.get(e, 0) + 1
    r["path_evi_counts"] = pe
    return r


if __name__ == "__main__":
    G, meta = build()
    R = analyze(G)
    print("=" * 70)
    print(f"节点 {R['n_nodes']} ｜ 边 {R['n_edges']} ｜ 密度 {R['density']:.3f} ｜ 平均度 {R['avg_degree']:.2f}")
    print(f"连通 {R['connected']} ｜ 直径 {R['diameter']} ｜ 平均最短路径 {R['avg_path']:.2f}")
    print(f"C = {R['clustering']:.3f} ｜ C_rand = {R['c_rand']:.3f} ｜ L_rand = {R['l_rand']:.2f} ｜ σ = {R['sigma']:.2f}")
    print(f"最短路径 {R['hops']} 跳 ｜ 变体 {R['n_variants']} 条 ｜ 模块化 Q = {R['modularity']:.3f}（{R['n_modules']} 模块）")
    print("=" * 70)
    print("关系类型：", R["rel_counts"])
    print("证据等级：", R["evi_counts"])
    print("社群规模：", R["comm_sizes"])
    print("节点性质：", R["real_counts"])
    print("-" * 70)
    print("介数中心性 Top 12：")
    for k, v in list(R["betweenness"].items())[:12]:
        print(f"  {k:<12} {v:.3f}")
    print("-" * 70)
    print(f"全部 {R['n_variants']} 条 {R['hops']} 跳路径：")
    for i, (p, rl, ev) in enumerate(zip(R["paths"], R["path_rels"], R["path_evi"]), 1):
        print(f"  #{i:>2} " + " → ".join(p))
        print(f"       " + " / ".join(rl) + "   证据:" + "".join(ev))
    print("-" * 70)
    print("敏感性分析（加入公开可查证的直连边）：")
    for u, v, rel, ev, note in SENSITIVE_EDGES:
        G2, _ = build([(u, v, rel, ev, note)])
        print(f"  +{u}—{v}（{rel}） → 最短路径 {nx.shortest_path_length(G2, START, END)} 跳"
              f" ｜ {note}")
    G3, _ = build(SENSITIVE_EDGES)
    print(f"  三条全加 → 最短路径 {nx.shortest_path_length(G3, START, END)} 跳")

    with open("metrics.json", "w", encoding="utf-8") as f:
        json.dump({k: v for k, v in R.items()}, f, ensure_ascii=False, indent=2, default=str)
    print("\n已写入 metrics.json")
