window.MODULE = {"title": "图论", "subtitle": "Graph Theory · Structure, Duality & Thinking", "mark": "◈", "progressKey": "lg-graph-theory.progress.v1", "uiKey": "lg-graph-theory.ui.v1", "progressFile": "graph-theory-progress.json", "kicker": "Mathematics · Graph Theory", "description": "面向数学思维与结构理论的系统图论课程：度序列与欧拉/哈密顿图、树的直径重心、最小生成树与次小生成树、Prüfer 与 Matrix-Tree、最小树形图、树链剖分与虚树/树分治、动态树势能、最短路与势函数/差分约束、拓扑排序/SCC/双连通与圆方树、2-SAT、匹配与 KM 对偶、网络流全套理论、着色/平面图与对偶图、弦图与极值 Ramsey 理论。", "searchHint": "检索全站：Matrix-Tree / 圆方树 / 2-SAT / 差分约束 / 最大流最小割 / 弦图 …", "lede": "从“谁和谁有关系”的抽象出发，沿度与连通、树与树上分解、最短路与有向连通、匹配与网络流对偶，一路走到着色、平面图、弦图与极值 Ramsey 理论。全课聚焦图结构刻画、等价定理与思维构造，每条核心定理均配推导卡、严格证明、例题应用卡、SVG 图示与数学课后习题。"};
window.CURRICULUM = [
 {
  "n": 0,
  "part": "I",
  "title": "起点",
  "sub": "先把现实中的关系抽象成顶点与边，建立矩阵表示与同构视角，俯瞰整门图论的问题地图。",
  "sections": [
   {
    "id": "0.1",
    "title": "图论的地图：把关系抽象成图",
    "core": "定义图、子图与同构，用邻接矩阵与关联矩阵把几何图形转译成代数对象",
    "diff": 1,
    "file": "sections/0-1.html"
   }
  ]
 },
 {
  "n": 1,
  "part": "I",
  "title": "度、连通性与遍历",
  "sub": "从局部度数到全局通路：握手双算、二分判定与一笔画背后的奇偶守恒。",
  "sections": [
   {
    "id": "1.1",
    "title": "顶点、边、度与度序列",
    "core": "用双重计数证明握手定理与奇度点推论，用 Havel–Hakimi 刻画可图序列",
    "diff": 1,
    "file": "sections/1-1.html"
   },
   {
    "id": "1.2",
    "title": "路、圈、连通性与二分图",
    "core": "刻画连通分量与 BFS 层次距离，证明二分图等价于不含奇圈",
    "diff": 1,
    "file": "sections/1-2.html"
   },
   {
    "id": "1.3",
    "title": "欧拉图与哈密顿图",
    "core": "建立无向/有向欧拉回路的充要条件与回路拼接构造，对比 Dirac/Ore 哈密顿充分条件",
    "diff": 2,
    "file": "sections/1-3.html"
   }
  ]
 },
 {
  "n": 2,
  "part": "II",
  "title": "树与生成树理论",
  "sub": "极小连通骨架的全部秘密：直径、重心、最小/次小生成树、计数双射与有向树形图。",
  "sections": [
   {
    "id": "2.1",
    "title": "树的等价刻画、直径与重心",
    "core": "打通树的六条等价定义，证明直径两次搜索与交集定理、重心平衡与距离和极小性",
    "diff": 2,
    "file": "sections/2-1.html"
   },
   {
    "id": "2.2",
    "title": "最小生成树理论与次小生成树",
    "core": "由切分性质与环性质导出 Kruskal/Prim 正确性、严格次小生成树替换与 Kruskal 重构树超度量",
    "diff": 2,
    "file": "sections/2-2.html"
   },
   {
    "id": "2.3",
    "title": "树的计数：Prüfer 序列与 Matrix-Tree 定理",
    "core": "用 Prüfer 双射证明 Cayley 公式 n^(n-2)，由拉普拉斯矩阵与 Binet–Cauchy 推出生成树计数定理",
    "diff": 3,
    "file": "sections/2-3.html"
   },
   {
    "id": "2.4",
    "title": "有向生成树：最小树形图理论",
    "core": "刻画有向树形图结构，证明朱刘 / Edmonds 缩环与展开的最优性定理",
    "diff": 3,
    "file": "sections/2-4.html"
   }
  ]
 },
 {
  "n": 3,
  "part": "II",
  "title": "树上分解与层次结构",
  "sub": "把一棵不规则的树拆成对数条链、压缩成关键点闭包或按重心分治，背后的核心都是组合上界与势能。",
  "sections": [
   {
    "id": "3.1",
    "title": "树链剖分的组合原理：重链与长链",
    "core": "证明重链剖分轻边数不超过 ⌊log₂n⌋、长链总长线性，刻画 LCA 与 k 级祖先结构",
    "diff": 3,
    "file": "sections/3-1.html"
   },
   {
    "id": "3.2",
    "title": "虚树与树分治理论",
    "core": "证明关键点 LCA 闭包顶点上界 2k−1、点分治重心深度上界与边分治三度化平衡引理",
    "diff": 3,
    "file": "sections/3-2.html"
   },
   {
    "id": "3.3",
    "title": "动态树分解的势能思想",
    "core": "剖析偏好路径分解与虚实边切换机制，用势能方法理解动态树结构的对数摊还界",
    "diff": 3,
    "file": "sections/3-3.html"
   }
  ]
 },
 {
  "n": 4,
  "part": "III",
  "title": "最短路、势函数与差分约束",
  "sub": "距离的本质是三角不等式：松弛不变式、热带矩阵代数、势函数重赋权与不等式组归约。",
  "sections": [
   {
    "id": "4.1",
    "title": "最短路理论：松弛、Dijkstra 与 Bellman–Ford",
    "core": "由最优子结构与三角不等式建立非负权贪心不变式与负环存在性定理",
    "diff": 2,
    "file": "sections/4-1.html"
   },
   {
    "id": "4.2",
    "title": "全源最短路、势函数与代数视角",
    "core": "用 (min,+) 热带矩阵理解 Floyd，证明 Johnson 势函数重赋权不变性、无向图最小环与 k 短路偏离树",
    "diff": 3,
    "file": "sections/4-2.html"
   },
   {
    "id": "4.3",
    "title": "差分约束系统",
    "core": "证明线性不等式组 x_v−x_u≤w 与最短路/负环的等价定理，构造极大解与极小解",
    "diff": 2,
    "file": "sections/4-3.html"
   }
  ]
 },
 {
  "n": 5,
  "part": "III",
  "title": "深度优先搜索、连通性与 2-SAT",
  "sub": "一次 DFS 给图的全部顶点赋予时间戳与回溯下界，由此剖出 DAG、强连通分量、双连通块与逻辑赋值。",
  "sections": [
   {
    "id": "5.1",
    "title": "有向无环图（DAG）与拓扑排序",
    "core": "证明 DAG 等价于存在拓扑序，沟通偏序线性扩张与 DAG 最长路结构",
    "diff": 2,
    "file": "sections/5-1.html"
   },
   {
    "id": "5.2",
    "title": "强连通分量（SCC）与缩点",
    "core": "通过 DFS 树四类边建立强连通分量的 Tarjan/Kosaraju 理论，证明凝聚图必为 DAG",
    "diff": 2,
    "file": "sections/5-2.html"
   },
   {
    "id": "5.3",
    "title": "割点、桥、双连通分量与圆方树",
    "core": "阐明边双/点双等价关系与 Tarjan low 值充要条件，构造块割树、仙人掌与广义圆方树",
    "diff": 3,
    "file": "sections/5-3.html"
   },
   {
    "id": "5.4",
    "title": "2-SAT 的图论判定理论",
    "core": "利用蕴含图反对称性证明 2-SAT 可满足性充要条件与逆拓扑序赋值构造定理",
    "diff": 3,
    "file": "sections/5-4.html"
   }
  ]
 },
 {
  "n": 6,
  "part": "IV",
  "title": "二分图匹配与对偶定理",
  "sub": "“最多配成多少对”与“最少用几个点挡住所有边”是一对完美的极值对偶，带权后化为可行顶标。",
  "sections": [
   {
    "id": "6.1",
    "title": "匹配、增广路与 Hall / König 定理",
    "core": "证明 Berge 增广路定理、Hall 婚姻定理，以及 König 最小点覆盖与最大独立集对偶",
    "diff": 3,
    "file": "sections/6-1.html"
   },
   {
    "id": "6.2",
    "title": "带权匹配与可行顶标理论",
    "core": "从线性规划对偶导出可行顶标与相等子图定理，揭示 KM 算法的数学本质",
    "diff": 3,
    "file": "sections/6-2.html"
   }
  ]
 },
 {
  "n": 7,
  "part": "IV",
  "title": "网络流与组合优化建模",
  "sub": "最大流等于最小割是离散数学最强的对偶定理之一；加上费用、上下界与分数规划，能统一大批组合极值问题。",
  "sections": [
   {
    "id": "7.1",
    "title": "最大流最小割定理与分层网络",
    "core": "建立残量网络与增广路定理，证明最大流最小割定理与 Dinic 层次严格递增定理",
    "diff": 3,
    "file": "sections/7-1.html"
   },
   {
    "id": "7.2",
    "title": "最小费用最大流与对偶势函数",
    "core": "证明负费用圈最优性判据与最短增广路保持无负圈定理，阐述 Primal–Dual 势函数思想",
    "diff": 3,
    "file": "sections/7-2.html"
   },
   {
    "id": "7.3",
    "title": "有上下界的网络流理论",
    "core": "通过流量守恒改写与附加源汇构造，证明有上下界可行流充要条件及最大/最小流归约",
    "diff": 3,
    "file": "sections/7-3.html"
   },
   {
    "id": "7.4",
    "title": "网络流经典建模与 0/1 分数规划",
    "core": "证明最大权闭合子图与最小割等价、DAG 最小路径覆盖与 Dilworth 定理、0/1 分数规划单调性",
    "diff": 3,
    "file": "sections/7-4.html"
   }
  ]
 },
 {
  "n": 8,
  "part": "V",
  "title": "着色、平面图与特殊图类",
  "sub": "冲突染色、平面嵌入、对偶转换与弦图消除——当图满足拓扑或局部无洞条件时，难题豁然开朗。",
  "sections": [
   {
    "id": "8.1",
    "title": "顶点着色、Brooks 定理与色多项式",
    "core": "由贪心上界 Δ+1 推进到 Brooks 定理，用删边缩边递推建立色多项式理论",
    "diff": 2,
    "file": "sections/8-1.html"
   },
   {
    "id": "8.2",
    "title": "平面图、Euler 公式与对偶图",
    "core": "证明 V−E+F=2、K₅ 与 K₃,₃ 非平面性、五色定理，以及平面图最小割等于对偶图最短路",
    "diff": 3,
    "file": "sections/8-2.html"
   },
   {
    "id": "8.3",
    "title": "弦图、区间图与完美消除序列",
    "core": "证明单纯点存在性与弦图等价于完美消除序列（PEO），导出色数等于团数的完美图性质",
    "diff": 3,
    "file": "sections/8-3.html"
   }
  ]
 },
 {
  "n": 9,
  "part": "V",
  "title": "极值图论与 Ramsey 理论",
  "sub": "边足够多时必现特定子图，点数足够多时混乱中必藏秩序——现代组合图论的两扇大门。",
  "sections": [
   {
    "id": "9.1",
    "title": "Turán 定理与 Ramsey 数",
    "core": "证明 Mantel 与 Turán 极值定理、R(3,3)=6，并初识 Erdős 概率方法下界",
    "diff": 3,
    "file": "sections/9-1.html"
   }
  ]
 }
];
