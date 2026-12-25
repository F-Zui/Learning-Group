window.MODULE = {"title": "线性代数", "subtitle": "Linear Algebra · Geometry, Structure & Computation", "mark": "λ", "progressKey": "lg-linear-algebra.progress.v1", "uiKey": "lg-linear-algebra.ui.v1", "progressFile": "linear-algebra-progress.json", "kicker": "Mathematics · Linear Algebra", "description": "线性代数精讲：29 节，沿 David C. Lay 主线展开，融汇 Gilbert Strang 的四个基本子空间与 SVD 几何、Sheldon Axler 的无行列式特征理论与谱定理、Hoffman & Kunze 的若尔当标准形，以及 Trefethen & Bau / Golub & Van Loan 的数值线性代数扩展。", "searchHint": "检索全站：高斯消元 / 四个子空间 / 谱定理 / SVD / 条件数 / 若尔当 …", "lede": "先看方程组与几何变换，再建向量空间与线性映射，继而以无行列式与行列式双视角攻克特征值、正交投影、谱定理、SVD、若尔当标准形与数值稳定性。每节按「动机 → 推导卡 → 定义/定理 → 证明 → 例题应用 → 图像 → 例题 → 思考提问 → 习题 → 一页纸」编排。"};
window.CURRICULUM = [
 {
  "n": 1,
  "part": "I",
  "title": "线性方程组与向量的几何",
  "sub": "从行图像与列图像出发，看懂 Ax=b 的几何本质与线性无关。",
  "sections": [
   {
    "id": "1.1",
    "title": "线性方程组与高斯消元",
    "core": "行图像与列图像、增广矩阵、行阶梯形与主元位置",
    "diff": 1,
    "file": "sections/1-1.html"
   },
   {
    "id": "1.2",
    "title": "行化简、解的结构与 Ax=b",
    "core": "简化行阶梯形 RREF、相容性定理与通解的参数分解",
    "diff": 1,
    "file": "sections/1-2.html"
   },
   {
    "id": "1.3",
    "title": "向量方程、线性组合与张成空间",
    "core": "向量的代数与几何、Span{v₁,…,vₚ} 与 Ax=b 的列视角",
    "diff": 1,
    "file": "sections/1-3.html"
   },
   {
    "id": "1.4",
    "title": "线性无关与线性变换初探",
    "core": "线性无关的判据、矩阵变换 x↦Ax 的几何图像与标准矩阵",
    "diff": 2,
    "file": "sections/1-4.html"
   }
  ]
 },
 {
  "n": 2,
  "part": "I",
  "title": "矩阵运算、逆矩阵与 LU 分解",
  "sub": "矩阵乘法不只是行列点积：四种视角、可逆性等价链与消元分解。",
  "sections": [
   {
    "id": "2.1",
    "title": "矩阵乘法的四种视角与逆矩阵",
    "core": "列/行/外积视角、复合变换与高斯-若尔当求逆",
    "diff": 1,
    "file": "sections/2-1.html"
   },
   {
    "id": "2.2",
    "title": "可逆矩阵定理与分块矩阵",
    "core": "可逆性的等价判据、分块乘法与 Schur 补初探",
    "diff": 2,
    "file": "sections/2-2.html"
   },
   {
    "id": "2.3",
    "title": "初等矩阵与 LU 分解",
    "core": "消元即左乘初等矩阵、A=LU 分解与快速回代",
    "diff": 2,
    "file": "sections/2-3.html"
   }
  ]
 },
 {
  "n": 3,
  "part": "I",
  "title": "行列式",
  "sub": "有向体积伸缩因子：从几何公理到余子式展开与 Cramer 法则。",
  "sections": [
   {
    "id": "3.1",
    "title": "行列式的几何意义与基本性质",
    "core": "有向面积与体积、三条基本公理及行变换法则",
    "diff": 2,
    "file": "sections/3-1.html"
   },
   {
    "id": "3.2",
    "title": "余子式展开、Cramer 法则与体积缩放",
    "core": "按行/列展开、伴随矩阵与 |det A| 的体积变换率",
    "diff": 2,
    "file": "sections/3-2.html"
   }
  ]
 },
 {
  "n": 4,
  "part": "I",
  "title": "向量空间、线性映射与四个基本子空间",
  "sub": "从 ℝⁿ 走向一般向量空间，打通 Strang 四个子空间与 Axler 线性映射。",
  "sections": [
   {
    "id": "4.1",
    "title": "向量空间、子空间与零空间/列空间",
    "core": "公理化向量空间、N(A) 与 C(A) 及函数/多项式空间",
    "diff": 2,
    "file": "sections/4-1.html"
   },
   {
    "id": "4.2",
    "title": "基、维数与坐标变换",
    "core": "Steinitz 替换引理、基与维数唯一性、坐标向量与过渡矩阵",
    "diff": 2,
    "file": "sections/4-2.html"
   },
   {
    "id": "4.3",
    "title": "秩定理与四个基本子空间",
    "core": "Strang 四子空间图景：维数配对与行列秩相等",
    "diff": 2,
    "file": "sections/4-3.html"
   },
   {
    "id": "4.4",
    "title": "抽象线性映射与秩-零度定理",
    "core": "Axler 视角：核与像、矩阵表示、同构与坐标无关性",
    "diff": 3,
    "file": "sections/4-4.html"
   }
  ]
 },
 {
  "n": 5,
  "part": "II",
  "title": "特征值、特征向量与对角化",
  "sub": "寻找变换下的不变方向：同时掌握无行列式路线与特征多项式路线。",
  "sections": [
   {
    "id": "5.1",
    "title": "特征值与特征向量：双重视角",
    "core": "几何不变方向；Axler 无行列式存在性证明 vs 特征多项式",
    "diff": 2,
    "file": "sections/5-1.html"
   },
   {
    "id": "5.2",
    "title": "矩阵对角化与相似变换",
    "core": "特征向量线性无关定理、A=PDP⁻¹、复特征值与旋转缩放",
    "diff": 2,
    "file": "sections/5-2.html"
   },
   {
    "id": "5.3",
    "title": "线性动力系统与微分方程初探",
    "core": "离散演化 xₖ₊₁=Axₖ、连续系统 x′=Ax 与稳定性判据",
    "diff": 2,
    "file": "sections/5-3.html"
   }
  ]
 },
 {
  "n": 6,
  "part": "II",
  "title": "内积、正交性与最小二乘",
  "sub": "当 Ax=b 无解时：用正交投影把残差垂直压到最小。",
  "sections": [
   {
    "id": "6.1",
    "title": "内积、正交补与四子空间正交关系",
    "core": "Cauchy-Schwarz 不等式、N(A)=C(Aᵀ)⊥ 与 N(Aᵀ)=C(A)⊥",
    "diff": 2,
    "file": "sections/6-1.html"
   },
   {
    "id": "6.2",
    "title": "正交投影与 Gram-Schmidt 正交化",
    "core": "正交投影矩阵 P=QQᵀ、Gram-Schmidt 构造与 A=QR 分解",
    "diff": 2,
    "file": "sections/6-2.html"
   },
   {
    "id": "6.3",
    "title": "最小二乘问题与正规方程",
    "core": "几何投影推导出 AᵀAx̂=Aᵀb、线性回归与数据拟合",
    "diff": 2,
    "file": "sections/6-3.html"
   }
  ]
 },
 {
  "n": 7,
  "part": "II",
  "title": "对称矩阵、谱定理与二次型",
  "sub": "实对称矩阵为什么总能正交对角化？从谱定理走向主轴与正定性。",
  "sections": [
   {
    "id": "7.1",
    "title": "实对称矩阵与谱定理",
    "core": "不依赖行列式的谱定理证明、正交分解 A=QΛQᵀ 与谱投影",
    "diff": 3,
    "file": "sections/7-1.html"
   },
   {
    "id": "7.2",
    "title": "二次型、主轴定理与正定性判别",
    "core": "配方法与正交主轴、Sylvester 惯性定律与正定矩阵判据",
    "diff": 3,
    "file": "sections/7-2.html"
   }
  ]
 },
 {
  "n": 8,
  "part": "III",
  "title": "奇异值分解与标准形",
  "sub": "对任意矩阵建立标准坐标：几何上用 SVD，代数上用若尔当标准形。",
  "sections": [
   {
    "id": "8.1",
    "title": "奇异值分解（SVD）的几何与构造",
    "core": "单位球面映成椭球、A=UΣVᵀ 与四子空间正交基",
    "diff": 3,
    "file": "sections/8-1.html"
   },
   {
    "id": "8.2",
    "title": "低秩逼近、伪逆与主成分分析",
    "core": "Eckart-Young 最优低秩逼近、伪逆 A⁺ 与 PCA 降维",
    "diff": 3,
    "file": "sections/8-2.html"
   },
   {
    "id": "8.3",
    "title": "极小多项式、广义特征空间与若尔当标准形",
    "core": "Hoffman-Kunze 路线：Cayley-Hamilton、幂零分解与 Jordan 块",
    "diff": 3,
    "file": "sections/8-3.html"
   }
  ]
 },
 {
  "n": 9,
  "part": "III",
  "title": "数值线性代数：QR、条件数与迭代法",
  "sub": "从精确算术走进浮点世界：条件数刻画问题本身，稳定性刻画算法。",
  "sections": [
   {
    "id": "9.1",
    "title": "浮点误差、算子范数与条件数",
    "core": "矩阵诱导范数、κ(A)=‖A‖‖A⁻¹‖ 与病态线性系统误差界",
    "diff": 3,
    "file": "sections/9-1.html"
   },
   {
    "id": "9.2",
    "title": "Householder 变换、Givens 旋转与 QR 稳定性",
    "core": "MGS vs CGS 正交性损失、正交反射与数值稳定 QR",
    "diff": 3,
    "file": "sections/9-2.html"
   },
   {
    "id": "9.3",
    "title": "消元稳定性、选主元与大型系统迭代法",
    "core": "部分选主元、Jacobi/Gauss-Seidel 谱半径与共轭梯度法动机",
    "diff": 3,
    "file": "sections/9-3.html"
   }
  ]
 },
 {
  "n": 10,
  "part": "III",
  "title": "线性代数的现代应用专题",
  "sub": "把全部结构串联到真实问题：随机游走、优化正则化与几何变换。",
  "sections": [
   {
    "id": "10.1",
    "title": "马尔可夫链、稳态分布与 PageRank",
    "core": "随机矩阵特征值 1、收敛条件与网页排名随机游走",
    "diff": 2,
    "file": "sections/10-1.html"
   },
   {
    "id": "10.2",
    "title": "二次优化、岭回归正则化与图形学变换",
    "core": "凸二次目标、Tikhonov 正则化降条件数、齐次坐标仿射变换",
    "diff": 2,
    "file": "sections/10-2.html"
   }
  ]
 }
];
