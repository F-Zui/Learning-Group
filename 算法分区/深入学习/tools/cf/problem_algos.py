# -*- coding: utf-8 -*-
"""320 道 CF 真题 → 核心算法知识模块映射（与 tools/cf/algo_modules.py 对应）。

顺序按 01.html → 80.html，每节按 1..4 题排列。
每个模块只会在全课**首次出现**的那道题之前展开一次。
"""

PROBLEM_ALGOS = {
    # ---- 第 01 节 CF1500 · 贪心与交换论证 ----
    "1767/D": ["invariants"],
    "863/B": ["exchange_arg"],
    "1690/E": ["math_algebra", "two_pointers"],
    "1102/D": ["lex_greedy"],

    # ---- 第 02 节 CF1500 · 贪心与交换论证（二） ----
    "821/C": ["stack_greedy"],
    "724/B": ["invariants", "brute_bound"],
    "709/B": ["case_analysis"],
    "1419/C": ["case_analysis", "invariants"],

    # ---- 第 03 节 CF1500 · 贪心与交换论证（三） ----
    "1066/B": ["interval_greedy"],
    "1334/C": ["exchange_arg"],
    "825/C": ["exchange_arg"],
    "1294/D": ["hash_map_freq", "invariants"],

    # ---- 第 04 节 CF1500 · 贪心与交换论证（四） ----
    "689/B": ["bfs_shortest"],
    "898/E": ["exchange_arg", "case_analysis"],
    "1659/C": ["contrib_counting"],
    "1455/D": ["exchange_arg", "invariants"],

    # ---- 第 05 节 CF1500 · 数学与数论 ----
    "992/B": ["gcd_lcm_bezout", "divisor_enum"],
    "1236/B": ["fast_pow_inv", "combinatorics"],
    "992/C": ["dp_prob_exp", "fast_pow_inv"],
    "1225/C": ["brute_bound", "math_algebra"],

    # ---- 第 06 节 CF1500 · 数学与数论（二） ----
    "569/A": ["math_algebra"],
    "1452/D": ["dp_linear", "fast_pow_inv"],
    "1133/D": ["hash_map_freq", "gcd_lcm_bezout"],
    "742/B": ["hash_map_freq"],

    # ---- 第 07 节 CF1500 · 数学与数论（三） ----
    "1732/D1": ["hash_map_freq"],
    "1305/C": ["crt_period"],
    "1804/C": ["crt_period"],
    "1917/C": ["brute_bound", "invariants"],

    # ---- 第 08 节 CF1500 · 数学与数论（四） ----
    "1151/D": ["math_algebra", "exchange_arg"],
    "1822/E": ["case_analysis", "invariants"],
    "1444/A": ["prime_factor"],
    "1372/C": ["case_analysis"],

    # ---- 第 09 节 CF1500 · 动态规划 ----
    "1288/C": ["combinatorics"],
    "1109/A": ["prefix_xor_bucket"],
    "1033/C": ["dp_dag", "game_theory"],
    "1084/C": ["combinatorics"],

    # ---- 第 10 节 CF1500 · 动态规划（二） ----
    "1469/C": ["dp_linear"],
    "814/C": ["two_pointers"],
    "1513/C": ["dp_linear"],
    "1946/C": ["binary_search_ans", "dp_tree"],

    # ---- 第 11 节 CF1500 · 动态规划（三） ----
    "1207/C": ["dp_linear"],
    "1829/G": ["dp_linear", "prefix_xor_bucket"],
    "1858/B": ["contrib_counting"],
    "1673/C": ["dp_knapsack_unbounded"],

    # ---- 第 12 节 CF1500 · 数据结构 ----
    "923/B": ["prefix_xor_bucket", "diff_array"],
    "1287/B": ["hash_map_freq"],
    "1840/E": ["invariants"],
    "1779/C": ["heap_greedy"],

    # ---- 第 13 节 CF1500 · 数据结构（二） ----
    "1609/D": ["dsu"],
    "1593/E": ["topo_kcore"],
    "1915/F": ["fenwick_bit"],
    "830/B": ["fenwick_bit", "ordered_set"],

    # ---- 第 14 节 CF1500 · 二分与双指针 ----
    "1623/C": ["binary_search_ans", "reverse_time"],
    "1323/B": ["divisor_enum"],
    "1352/E": ["two_pointers", "brute_bound"],
    "580/B": ["two_pointers"],

    # ---- 第 15 节 CF1500 · 二分与双指针（二） ----
    "1223/C": ["binary_search_ans", "exchange_arg"],
    "1166/C": ["two_pointers"],
    "1949/B": ["binary_search_ans", "exchange_arg"],
    "1665/C": ["binary_search_ans"],

    # ---- 第 16 节 CF1500 · 图论与树 ----
    "930/A": ["dfs_tree", "invariants"],
    "979/C": ["dfs_tree", "inclusion_exclusion"],
    "1363/C": ["game_theory"],
    "580/C": ["dfs_tree"],

    # ---- 第 17 节 CF1500 · 图论与树（二） ----
    "1098/A": ["dfs_tree"],
    "954/D": ["bfs_shortest"],
    "1006/E": ["dfs_tree"],
    "986/A": ["bfs_shortest"],

    # ---- 第 18 节 CF1500 · 构造与实现 ----
    "825/B": ["brute_bound"],
    "952/C": ["invariants"],
    "990/C": ["bracket_balance"],
    "1980/E": ["invariants"],

    # ---- 第 19 节 CF1500 · 排序与暴力 ----
    "1515/D": ["exchange_arg"],
    "1971/E": ["binary_search_ans"],
    "1566/D2": ["fenwick_bit", "exchange_arg"],
    "1971/F": ["geometry_integer"],

    # ---- 第 20 节 CF1500 · 组合计数 ----
    "1569/C": ["combinatorics"],
    "1475/E": ["combinatorics"],
    "898/D": ["interval_greedy"],
    "1776/L": ["math_algebra"],

    # ---- 第 21 节 CF1700 · 贪心与交换论证 ----
    "915/C": ["lex_greedy"],
    "1118/D1": ["exchange_arg", "binary_search_ans"],
    "1268/A": ["lex_greedy"],
    "797/C": ["stack_greedy", "lex_greedy"],

    # ---- 第 22 节 CF1700 · 贪心与交换论证（二） ----
    "979/B": ["case_analysis"],
    "1554/B": ["brute_bound"],
    "1779/D": ["monotonic_ds"],
    "596/C": ["hash_map_freq", "exchange_arg"],

    # ---- 第 23 节 CF1700 · 贪心与交换论证（三） ----
    "1254/B1": ["divisor_enum", "exchange_arg"],
    "1413/D": ["reverse_time", "stack_greedy"],
    "1491/C": ["diff_array"],
    "1901/D": ["prefix_xor_bucket"],

    # ---- 第 24 节 CF1700 · 数学与数论 ----
    "1216/C": ["geometry_integer", "inclusion_exclusion"],
    "1557/C": ["math_algebra", "fast_pow_inv"],
    "689/C": ["binary_search_ans"],
    "923/A": ["prime_factor"],

    # ---- 第 25 节 CF1700 · 数学与数论（二） ----
    "1151/C": ["math_algebra"],
    "1142/A": ["gcd_lcm_bezout"],
    "1355/C": ["diff_array"],
    "1091/D": ["combinatorics"],

    # ---- 第 26 节 CF1700 · 数学与数论（三） ----
    "894/B": ["fast_pow_inv", "case_analysis"],
    "1312/D": ["combinatorics"],
    "1992/E": ["brute_bound"],
    "1111/C": ["divide_conquer"],

    # ---- 第 27 节 CF1700 · 数学与数论（四） ----
    "1010/C": ["gcd_lcm_bezout"],
    "963/A": ["fast_pow_inv"],
    "1846/E2": ["brute_bound", "math_algebra"],
    "1451/D": ["game_theory"],

    # ---- 第 28 节 CF1700 · 动态规划 ----
    "1681/D": ["bfs_shortest"],
    "1051/D": ["dp_bitmask"],
    "711/C": ["dp_linear"],
    "1133/E": ["dp_linear", "two_pointers"],

    # ---- 第 29 节 CF1700 · 动态规划（二） ----
    "830/A": ["exchange_arg", "dp_linear"],
    "919/D": ["dp_dag"],
    "1083/A": ["dp_tree"],
    "1392/D": ["case_analysis", "invariants"],

    # ---- 第 30 节 CF1700 · 动态规划（三） ----
    "580/D": ["dp_bitmask"],
    "1562/D1": ["prefix_xor_bucket", "case_analysis"],
    "1862/F": ["binary_search_ans", "dp_knapsack_01"],
    "924/C": ["reverse_time"],

    # ---- 第 31 节 CF1700 · 动态规划（四） ----
    "1743/D": ["bit_greedy", "brute_bound"],
    "1734/D": ["two_pointers"],
    "1381/B": ["dp_knapsack_01"],
    "1422/C": ["contrib_counting"],

    # ---- 第 32 节 CF1700 · 数据结构 ----
    "923/C": ["trie_xor"],
    "1598/D": ["inclusion_exclusion"],
    "1674/F": ["fenwick_bit"],
    "1792/D": ["trie_xor", "hash_map_freq"],

    # ---- 第 33 节 CF1700 · 数据结构（二） ----
    "1648/B": ["divisor_enum", "prefix_xor_bucket"],
    "1157/E": ["ordered_set"],
    "1227/D2": ["fenwick_bit"],
    "1822/G1": ["divisor_enum", "hash_map_freq"],

    # ---- 第 34 节 CF1700 · 二分与双指针 ----
    "773/A": ["binary_search_ans", "gcd_lcm_bezout"],
    "1732/C1": ["two_pointers", "prefix_xor_bucket"],
    "732/D": ["binary_search_ans"],
    "1118/D2": ["binary_search_ans"],

    # ---- 第 35 节 CF1700 · 二分与双指针（二） ----
    "729/C": ["binary_search_ans"],
    "1066/D": ["binary_search_ans", "reverse_time"],
    "1554/C": ["bit_greedy"],
    "1343/D": ["diff_array"],

    # ---- 第 36 节 CF1700 · 图论与树 ----
    "863/C": ["cycle_func_graph"],
    "1037/D": ["bfs_shortest"],
    "1118/F1": ["dfs_tree"],
    "1949/I": ["bipartite_xor", "geometry_integer"],

    # ---- 第 37 节 CF1700 · 图论与树（二） ----
    "1915/G": ["dijkstra"],
    "1690/F": ["cycle_func_graph", "gcd_lcm_bezout"],
    "1594/D": ["bipartite_xor"],
    "1319/D": ["bfs_shortest"],

    # ---- 第 38 节 CF1700 · 构造与实现 ----
    "1109/B": ["string_kmp_hash", "case_analysis"],
    "1478/C": ["math_algebra"],
    "1396/B": ["game_theory"],
    "1688/C": ["invariants"],

    # ---- 第 39 节 CF1700 · 排序与暴力 ----
    "1102/E": ["interval_greedy", "fast_pow_inv"],
    "1986/E": ["gcd_lcm_bezout", "exchange_arg"],
    "724/C": ["geometry_integer", "crt_period"],
    "1822/F": ["dp_reroot"],

    # ---- 第 40 节 CF1900 · 贪心与交换论证 ----
    "1674/E": ["case_analysis"],
    "1690/G": ["ordered_set"],
    "1363/E": ["dp_tree"],
    "720/A": ["exchange_arg", "ordered_set"],

    # ---- 第 41 节 CF1900 · 贪心与交换论证（二） ----
    "1197/D": ["dp_linear", "prefix_xor_bucket"],
    "1153/D": ["dp_tree"],
    "729/E": ["case_analysis"],
    "1685/B": ["interval_greedy"],

    # ---- 第 42 节 CF1900 · 贪心与交换论证（三） ----
    "1804/D": ["math_algebra"],
    "1370/D": ["binary_search_ans"],
    "1083/B": ["lex_greedy"],
    "1294/E": ["hash_map_freq"],

    # ---- 第 43 节 CF1900 · 动态规划 ----
    "1558/B": ["dp_linear", "diff_array"],
    "1214/D": ["dp_linear", "case_analysis"],
    "1200/D": ["diff_array"],
    "1359/D": ["brute_bound", "dp_linear"],

    # ---- 第 44 节 CF1900 · 动态规划（二） ----
    "1285/D": ["divide_conquer", "bit_greedy"],
    "1783/D": ["dp_linear"],
    "689/E": ["diff_array", "combinatorics"],
    "1679/D": ["binary_search_ans", "dp_dag"],

    # ---- 第 45 节 CF1900 · 动态规划（三） ----
    "981/D": ["bit_greedy", "dp_linear"],
    "1955/G": ["divisor_enum", "dp_linear"],
    "797/E": ["sqrt_decomp"],
    "930/C": ["dp_lis_opt", "diff_array"],

    # ---- 第 46 节 CF1900 · 动态规划（四） ----
    "1902/D": ["hash_map_freq"],
    "786/A": ["game_theory"],
    "1992/F": ["divisor_enum", "dp_knapsack_01"],
    "1102/F": ["dp_bitmask"],

    # ---- 第 47 节 CF1900 · 数据结构 ----
    "1902/E": ["trie_xor"],
    "757/C": ["hash_map_freq", "combinatorics"],
    "819/B": ["diff_array"],
    "724/D": ["interval_greedy", "lex_greedy"],

    # ---- 第 48 节 CF1900 · 数据结构（二） ----
    "1648/C": ["fenwick_bit", "combinatorics"],
    "1661/D": ["diff_array", "reverse_time"],
    "1095/F": ["mst_kruskal"],
    "954/G": ["binary_search_ans", "diff_array"],

    # ---- 第 49 节 CF1900 · 数据结构（三） ----
    "1659/D": ["diff_array", "reverse_time"],
    "1259/D": ["euler_path"],
    "1430/E": ["fenwick_bit"],
    "1259/E": ["bfs_shortest", "inclusion_exclusion"],

    # ---- 第 50 节 CF1900 · 数学与数论 ----
    "965/C": ["math_algebra"],
    "1359/E": ["combinatorics"],
    "711/D": ["cycle_func_graph"],
    "847/I": ["bfs_shortest"],

    # ---- 第 51 节 CF1900 · 数学与数论（二） ----
    "1593/D2": ["divisor_enum", "gcd_lcm_bezout"],
    "1788/D": ["contrib_counting", "two_pointers"],
    "1216/E1": ["binary_search_ans", "math_algebra"],
    "1627/D": ["divisor_enum", "gcd_lcm_bezout"],

    # ---- 第 52 节 CF1900 · 图论与树 ----
    "1010/D": ["dfs_tree"],
    "1328/E": ["dfs_tree"],
    "928/C": ["bfs_shortest"],
    "1949/C": ["dp_tree"],

    # ---- 第 53 节 CF1900 · 图论与树（二） ----
    "1142/B": ["binary_lifting", "monotonic_ds"],
    "1513/D": ["mst_kruskal", "gcd_lcm_bezout"],
    "928/D": ["trie_xor"],
    "1846/G": ["dijkstra", "dp_bitmask"],

    # ---- 第 54 节 CF1900 · 二分与双指针 ----
    "671/B": ["binary_search_ans"],
    "1223/D": ["dp_linear"],
    "1862/G": ["ordered_set"],
    "1650/E": ["case_analysis"],

    # ---- 第 55 节 CF1900 · 构造与实现 ----
    "1200/E": ["string_kmp_hash"],
    "1415/D": ["crt_period", "prefix_xor_bucket"],
    "1095/E": ["bracket_balance"],
    "1536/D": ["ordered_set"],

    # ---- 第 56 节 CF2100 · 动态规划 ----
    "1515/E": ["dp_linear", "combinatorics"],
    "1433/F": ["dp_knapsack_01"],
    "932/D": ["binary_lifting"],
    "1006/F": ["meet_in_middle"],

    # ---- 第 57 节 CF2100 · 动态规划（二） ----
    "821/E": ["dp_matrix_pow"],
    "979/D": ["trie_xor", "divisor_enum"],
    "1372/D": ["prefix_xor_bucket", "invariants"],
    "1312/E": ["dp_interval"],

    # ---- 第 58 节 CF2100 · 动态规划（三） ----
    "981/E": ["segtree", "dp_knapsack_01"],
    "1788/E": ["dp_lis_opt"],
    "1627/E": ["dp_linear", "two_pointers"],
    "1511/E": ["dp_linear", "contrib_counting"],

    # ---- 第 59 节 CF2100 · 数据结构 ----
    "847/D": ["heap_greedy"],
    "703/D": ["fenwick_bit", "prefix_xor_bucket"],
    "1207/F": ["sqrt_decomp"],
    "689/D": ["monotonic_ds", "binary_search_ans"],

    # ---- 第 60 节 CF2100 · 数据结构（二） ----
    "1370/E": ["invariants"],
    "1784/C": ["segtree"],
    "1822/G2": ["divisor_enum", "hash_map_freq"],
    "1838/D": ["bracket_balance", "ordered_set"],

    # ---- 第 61 节 CF2100 · 数据结构（三） ----
    "748/E": ["binary_search_ans"],
    "748/D": ["string_kmp_hash", "exchange_arg"],
    "1216/F": ["dp_linear", "monotonic_ds"],
    "797/D": ["dfs_tree"],

    # ---- 第 62 节 CF2100 · 贪心与交换论证 ----
    "1520/G": ["bfs_shortest"],
    "1328/F": ["prefix_xor_bucket", "case_analysis"],
    "1254/B2": ["prime_factor", "prefix_xor_bucket"],
    "1415/E": ["heap_greedy"],

    # ---- 第 63 节 CF2100 · 贪心与交换论证（二） ----
    "773/C": ["binary_search_ans", "invariants"],
    "1901/E": ["dp_tree"],
    "1866/G": ["binary_search_ans", "interval_greedy"],
    "1949/F": ["dsu"],

    # ---- 第 64 节 CF2100 · 数学与数论 ----
    "919/E": ["crt_period", "fast_pow_inv"],
    "1761/D": ["combinatorics"],
    "992/D": ["brute_bound"],
    "1500/B": ["crt_period", "binary_search_ans"],

    # ---- 第 65 节 CF2100 · 数学与数论（二） ----
    "954/I": ["fft_convolution", "dsu"],
    "1216/E2": ["binary_search_ans", "math_algebra"],
    "1776/G": ["two_pointers"],
    "1151/E": ["contrib_counting"],

    # ---- 第 66 节 CF2100 · 图论与树 ----
    "915/D": ["cycle_func_graph"],
    "821/D": ["zero_one_bfs"],
    "1037/E": ["topo_kcore", "reverse_time"],
    "1650/G": ["bfs_shortest"],

    # ---- 第 67 节 CF2100 · 二分与双指针 ----
    "1446/C": ["divide_conquer", "bit_greedy"],
    "1399/E2": ["heap_greedy", "two_pointers"],
    "1858/D": ["dp_linear", "prefix_xor_bucket"],
    "1355/E": ["ternary_convex"],

    # ---- 第 68 节 CF2300 · 动态规划 ----
    "979/E": ["dp_linear"],
    "1151/F": ["dp_matrix_pow", "dp_prob_exp"],
    "1743/E": ["dp_knapsack_unbounded"],
    "1792/E": ["divisor_enum", "dp_dag"],

    # ---- 第 69 节 CF2300 · 动态规划（二） ----
    "932/E": ["stirling_mobius"],
    "1182/E": ["dp_matrix_pow"],
    "1109/D": ["combinatorics"],
    "1784/D": ["dp_linear", "combinatorics"],

    # ---- 第 70 节 CF2300 · 数据结构 ----
    "1236/D": ["ordered_set"],
    "1598/F": ["dp_bitmask", "bracket_balance"],
    "1902/F": ["linear_basis", "binary_lifting"],
    "990/G": ["stirling_mobius", "dsu"],

    # ---- 第 71 节 CF2300 · 数据结构（二） ----
    "1392/F": ["invariants"],
    "1732/D2": ["hash_map_freq"],
    "1638/E": ["fenwick_bit", "ordered_set"],
    "915/F": ["dsu", "contrib_counting"],

    # ---- 第 72 节 CF2300 · 数学与数论 ----
    "711/E": ["fast_pow_inv", "dp_prob_exp"],
    "1623/D": ["dp_prob_exp"],
    "915/G": ["stirling_mobius", "diff_array"],
    "1866/L": ["math_algebra"],

    # ---- 第 73 节 CF2300 · 图论与树 ----
    "1913/E": ["max_flow"],
    "1200/F": ["cycle_func_graph"],
    "1422/D": ["dijkstra"],
    "1091/E": ["graph_degree", "binary_search_ans"],

    # ---- 第 74 节 CF2300 · 贪心与交换论证 ----
    "1396/C": ["dp_linear"],
    "1582/F2": ["dp_linear"],
    "1603/C": ["dp_linear", "contrib_counting"],
    "1866/D": ["dp_linear", "interval_greedy"],

    # ---- 第 75 节 CF2500 · 动态规划 ----
    "1153/F": ["dp_prob_exp", "dp_linear"],
    "814/E": ["dp_linear", "combinatorics"],
    "1679/F": ["dp_bitmask"],
    "883/D": ["binary_search_ans", "dp_linear"],

    # ---- 第 76 节 CF2500 · 数据结构 ----
    "1623/E": ["dfs_tree", "lex_greedy"],
    "1236/E": ["dp_linear", "hash_map_freq"],
    "1319/G": ["string_kmp_hash", "invariants"],
    "1513/F": ["diff_array", "exchange_arg"],

    # ---- 第 77 节 CF2500 · 数学与数论 ----
    "1536/F": ["combinatorics", "game_theory"],
    "1017/F": ["prime_factor"],
    "1554/E": ["stirling_mobius", "dp_tree"],
    "1305/F": ["prime_factor"],

    # ---- 第 78 节 CF2700 · 数据结构 ----
    "1511/F": ["trie_xor", "dp_matrix_pow"],
    "1419/F": ["binary_search_ans", "dsu"],
    "1634/F": ["diff_array"],
    "757/F": ["dominator_dag", "dijkstra"],

    # ---- 第 79 节 CF2700 · 动态规划 ----
    "724/F": ["dp_tree"],
    "1750/F": ["dp_linear"],
    "1792/F1": ["dp_linear", "combinatorics"],
    "1422/E": ["dp_linear", "lex_greedy"],

    # ---- 第 80 节 CF2900+ · 综合训练 ----
    "1083/C": ["segtree", "binary_lifting"],
    "1372/E": ["dp_interval"],
    "1605/F": ["combinatorics", "inclusion_exclusion"],
    "1796/F": ["brute_bound", "math_algebra"],
}
