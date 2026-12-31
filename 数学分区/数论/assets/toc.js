window.MODULE = {"title": "数论", "subtitle": "Number Theory · Structure, Proof & Thinking", "mark": "ℤ", "progressKey": "lg-number-theory.progress.v1", "uiKey": "lg-number-theory.ui.v1", "progressFile": "number-theory-progress.json", "kicker": "Mathematics · Number Theory", "description": "面向数学思维与理论构造的系统数论课程：整除、Euclid 算法、素数与筛法、同余与扩展 CRT、扩展欧拉定理、Lucas 理论、素性判定与分解原理、阶与原根、离散对数 BSGS、二次剩余与互反律、Cipolla 与 N 次剩余、狄利克雷卷积、Möbius 反演、杜教筛与 Min_25 筛思想、连分数与 Pell 方程。", "searchHint": "检索全站：原根 / 扩展欧拉 / exCRT / Cipolla / 狄利克雷卷积 / 杜教筛 …", "lede": "从整数最底层的整除与素数出发，沿同余代数、乘法群与原根、二次与高次剩余、数论函数与反演求和，一路走到连分数与 Pell 方程。全课聚焦理论构造、严格证明与思维路径，每条核心定理均配推导卡、证明、例题应用卡、几何/结构示意图与数学课后习题。"};
window.CURRICULUM = [
 {
  "n": 0,
  "part": "I",
  "title": "起点",
  "sub": "先看整门数论的地形，再磨好论证工具：良序原理、归纳法、反证法与无穷递降法。",
  "sections": [
   {
    "id": "0.1",
    "title": "数论的地图与证明工具箱",
    "core": "用良序原理、数学归纳、反证与无穷递降把整数直觉变成严格证明",
    "diff": 1,
    "file": "sections/0-1.html"
   }
  ]
 },
 {
  "n": 1,
  "part": "I",
  "title": "整除、公因数与素数",
  "sub": "整数的第一层结构：带余除法、线性组合、不可再分的素数积木，以及筛选素数的集合划分思想。",
  "sections": [
   {
    "id": "1.1",
    "title": "整除与带余除法",
    "core": "把除法写成唯一的商与余数，用剩余分类建立整除论证",
    "diff": 1,
    "file": "sections/1-1.html"
   },
   {
    "id": "1.2",
    "title": "最大公因数、Euclid 算法与 Bézout 恒等式",
    "core": "由公因数集合不变性导出辗转相除、Bézout 最小正组合与一次不定方程通解",
    "diff": 2,
    "file": "sections/1-2.html"
   },
   {
    "id": "1.3",
    "title": "素数与算术基本定理",
    "core": "证明素数无穷多、Euclid 引理与唯一分解，建立 p-进赋值视角",
    "diff": 2,
    "file": "sections/1-3.html"
   },
   {
    "id": "1.4",
    "title": "筛法原理与素数分布",
    "core": "从埃氏筛到欧拉筛的最小素因子唯一划分证明，俯瞰素数分布规律",
    "diff": 2,
    "file": "sections/1-4.html"
   }
  ]
 },
 {
  "n": 2,
  "part": "II",
  "title": "同余、逆元与同余方程",
  "sub": "把无限整数折叠进有限余数环：解同余方程、合并多模条件、降幂、算大组合数余数与检验素性。",
  "sections": [
   {
    "id": "2.1",
    "title": "同余关系、剩余类环与模逆元",
    "core": "建立 ℤ/mℤ 的运算规则，证明模逆存在性、线性逆元恒等式与线性同余解法",
    "diff": 1,
    "file": "sections/2-1.html"
   },
   {
    "id": "2.2",
    "title": "中国剩余定理与扩展中国剩余定理",
    "core": "从开关构造与环同构理解 CRT，再导出非互素模数合并 exCRT 的相容充要条件",
    "diff": 2,
    "file": "sections/2-2.html"
   },
   {
    "id": "2.3",
    "title": "Fermat–Euler 定理、Wilson 定理与扩展欧拉定理",
    "core": "由缩系乘法群推出 Fermat–Euler 与 Wilson，并证明模合数高次幂的降幂定理",
    "diff": 2,
    "file": "sections/2-3.html"
   },
   {
    "id": "2.4",
    "title": "二项式系数同余：Lucas 与扩展 Lucas 理论",
    "core": "用 Legendre 估值、Lucas 与 Kummer 进位定理刻画组合数取模，经素数幂与 CRT 推广至 exLucas",
    "diff": 3,
    "file": "sections/2-4.html"
   },
   {
    "id": "2.5",
    "title": "素性判定与大数分解的数学原理",
    "core": "剖析 Fermat 伪素数与 Carmichael 数，证明二次探测定理、Miller–Rabin 与 Pollard–Rho 周期原理",
    "diff": 3,
    "file": "sections/2-5.html"
   }
  ]
 },
 {
  "n": 3,
  "part": "III",
  "title": "阶、原根与离散对数",
  "sub": "揭开乘法群 (ℤ/mℤ)× 的循环结构：找到能生成全部元素的原根，并把乘法问题翻成加法。",
  "sections": [
   {
    "id": "3.1",
    "title": "阶与原根存在定理",
    "core": "研究元素阶的整除性质与多项式根上界，刻画原根存在条件与个数 φ(φ(m))",
    "diff": 3,
    "file": "sections/3-1.html"
   },
   {
    "id": "3.2",
    "title": "指标、离散对数与 BSGS 理论",
    "core": "用原根建立乘法到加法的指标同构，剖析分块遇合（BSGS）与非互素约化（exBSGS）思想",
    "diff": 3,
    "file": "sections/3-2.html"
   }
  ]
 },
 {
  "n": 4,
  "part": "III",
  "title": "二次剩余、互反律与 N 次剩余",
  "sub": "在模素数世界里开平方与开 N 次方：从判定有解的互反律，走到扩域求根的代数构造。",
  "sections": [
   {
    "id": "4.1",
    "title": "二次剩余与 Legendre 符号",
    "core": "用 Euler 判别法刻画模 p 平方剩余，并引入 Jacobi 符号的乘性运算",
    "diff": 2,
    "file": "sections/4-1.html"
   },
   {
    "id": "4.2",
    "title": "Gauss 引理与二次互反律",
    "core": "用符号计数与格点双算证明二次互反律及 ±1、2 的补充律",
    "diff": 3,
    "file": "sections/4-2.html"
   },
   {
    "id": "4.3",
    "title": "模平方根与 N 次剩余",
    "core": "构造二次扩域 𝔽p(√(a²−n)) 导出 Cipolla 理论、Tonelli–Shanks 消阶思想与 N 次剩余可解性",
    "diff": 3,
    "file": "sections/4-3.html"
   }
  ]
 },
 {
  "n": 5,
  "part": "IV",
  "title": "积性函数、狄利克雷卷积与前缀和",
  "sub": "从单个整数跃升到整数上的函数代数：用卷积与反演变换和式，再用恒等式与分治压缩前缀和。",
  "sections": [
   {
    "id": "5.1",
    "title": "算术函数与积性分解",
    "core": "建立 τ、σ、φ、μ 的积性结构与欧拉恒等式，阐明素数幂递推的理论基础",
    "diff": 2,
    "file": "sections/5-1.html"
   },
   {
    "id": "5.2",
    "title": "狄利克雷卷积、Möbius 反演与整除分块",
    "core": "构造狄利克雷卷积的交换群结构，证明 Möbius 反演与 ⌊n/i⌋ 至多 2√n 个取值的商集划分",
    "diff": 3,
    "file": "sections/5-2.html"
   },
   {
    "id": "5.3",
    "title": "积性函数前缀和：杜教筛与 Min_25 筛思想",
    "core": "揭示杜教筛卷积恒等式的构造艺术与 Min_25 筛素数/合数两段递推的数学框架",
    "diff": 3,
    "file": "sections/5-3.html"
   }
  ]
 },
 {
  "n": 6,
  "part": "V",
  "title": "丢番图方程、连分数与数论前沿",
  "sub": "从非线性整数方程望向数论深海：用连分数驯服无理数与 Pell 方程，在经典问题中分辨猜想与证明。",
  "sections": [
   {
    "id": "6.1",
    "title": "连分数与 Pell 方程",
    "core": "证明渐近分数的最佳逼近性质与周期展开，刻画 x²−Dy²=1 的基本解与解群结构",
    "diff": 3,
    "file": "sections/6-1.html"
   },
   {
    "id": "6.2",
    "title": "经典不定方程与数论猜想视角",
    "core": "以勾股数、费马平方和与无穷递降为范例，审视 Goldbach、孪生素数与 Collatz 中的证据与证明",
    "diff": 2,
    "file": "sections/6-2.html"
   }
  ]
 }
];
