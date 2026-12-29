window.MODULE = {"title": "Markdown 使用与编辑教程", "subtitle": "Markdown · Write, Preview, Publish", "mark": "M↓", "kicker": "Markdown Field Guide · 文本类文件编辑", "lede": "从一行纯文本出发，按「功能 → 输入格式 → 渲染结果 → 边界」学会 Markdown：标题、列表、表格、链接、附件、图片、代码与 LaTeX 公式，每一节都配有可对照的源码、渲染示例与练习。", "description": "Markdown 使用与编辑教程：按功能与输入格式讲解文本、表格、链接、文件、图片、代码与 LaTeX 公式，含 16 节源码对照示例与练习。", "searchHint": "检索：公式、链接、代码、表格…", "progressKey": "lg-markdown.progress.v1", "uiKey": "lg-markdown.ui.v1", "progressFile": "markdown-learning-progress.json"};
window.CURRICULUM = [
 {
  "n": 1,
  "part": "I",
  "title": "开始写作",
  "sub": "先看清从 .md 源文件到可见页面的整条链路。",
  "sections": [
   {
    "id": "1.1",
    "title": "从 .md 到页面",
    "core": "纯文本、解析器、方言与编辑闭环",
    "diff": 1,
    "file": "sections/1-1.html"
   }
  ]
 },
 {
  "n": 2,
  "part": "I",
  "title": "文本的块与行内格式",
  "sub": "标题、段落、强调、转义、列表与引用：日常写作的砖块。",
  "sections": [
   {
    "id": "2.1",
    "title": "标题、段落与换行",
    "core": "ATX 标题、空行分段与三种换行",
    "diff": 1,
    "file": "sections/2-1.html"
   },
   {
    "id": "2.2",
    "title": "强调、转义与行内写法",
    "core": "粗斜体、删除线、反斜杠转义与 HTML 实体",
    "diff": 1,
    "file": "sections/2-2.html"
   },
   {
    "id": "2.3",
    "title": "列表、引用与任务清单",
    "core": "有序与无序嵌套、引用续行、任务勾选框",
    "diff": 2,
    "file": "sections/2-3.html"
   }
  ]
 },
 {
  "n": 3,
  "part": "II",
  "title": "表格与扩展块",
  "sub": "管道表格、脚注与 HTML 扩展：把结构写出来。",
  "sections": [
   {
    "id": "3.1",
    "title": "表格、脚注与 HTML 扩展",
    "core": "对齐、管道转义、脚注引用与折叠块",
    "diff": 2,
    "file": "sections/3-1.html"
   }
  ]
 },
 {
  "n": 4,
  "part": "II",
  "title": "链接与锚点",
  "sub": "从一段可点击的文字，到一个准确的地址。",
  "sections": [
   {
    "id": "4.1",
    "title": "链接语法：行内、引用式与自动链接",
    "core": "链接文本、目标、标题与三种引用写法",
    "diff": 1,
    "file": "sections/4-1.html"
   },
   {
    "id": "4.2",
    "title": "路径与锚点：把链接指向正确的文件",
    "core": "相对路径、URL 编码、标题锚点与自定义锚点",
    "diff": 2,
    "file": "sections/4-2.html"
   }
  ]
 },
 {
  "n": 5,
  "part": "II",
  "title": "文件、图片与媒体",
  "sub": "图片、附件、下载与嵌入：哪些用 Markdown，哪些交给 HTML。",
  "sections": [
   {
    "id": "5.1",
    "title": "图片、替代文本与图注",
    "core": "alt、title、引用式图片、尺寸与图注",
    "diff": 1,
    "file": "sections/5-1.html"
   },
   {
    "id": "5.2",
    "title": "附件、下载与文件嵌入",
    "core": "链接文件、下载属性、PDF、音视频与引用边界",
    "diff": 2,
    "file": "sections/5-2.html"
   }
  ]
 },
 {
  "n": 6,
  "part": "III",
  "title": "代码",
  "sub": "从行内片段到完整代码块，让代码原样呈现并便于复制。",
  "sections": [
   {
    "id": "6.1",
    "title": "行内代码与转义",
    "core": "反引号计数、边界空格与 HTML 原样显示",
    "diff": 1,
    "file": "sections/6-1.html"
   },
   {
    "id": "6.2",
    "title": "围栏代码块与语言标记",
    "core": "围栏嵌套、语言高亮、缩进代码块与 diff/Mermaid 扩展",
    "diff": 2,
    "file": "sections/6-2.html"
   }
  ]
 },
 {
  "n": 7,
  "part": "III",
  "title": "LaTeX 数学公式",
  "sub": "行内与行间、符号结构、矩阵对齐，以及跨渲染器的排错。",
  "sections": [
   {
    "id": "7.1",
    "title": "公式定界符：行内与行间",
    "core": "$、$$、\\(...\\)、\\[...\\] 与货币符号歧义",
    "diff": 1,
    "file": "sections/7-1.html"
   },
   {
    "id": "7.2",
    "title": "符号、上下标与分式",
    "core": "希腊字母、运算关系、根式、大型运算符与函数名",
    "diff": 2,
    "file": "sections/7-2.html"
   },
   {
    "id": "7.3",
    "title": "矩阵、分段函数与多行对齐",
    "core": "matrix 家族、cases、aligned、array 与编号",
    "diff": 3,
    "file": "sections/7-3.html"
   },
   {
    "id": "7.4",
    "title": "公式进阶与排错",
    "core": "括号、间距、上下标注、宏与常见报错",
    "diff": 3,
    "file": "sections/7-4.html"
   }
  ]
 },
 {
  "n": 8,
  "part": "IV",
  "title": "交付与维护",
  "sub": "目录组织、YAML 头信息、版本管理与发布前的验收。",
  "sections": [
   {
    "id": "8.1",
    "title": "从草稿到交付：组织、检查与发布",
    "core": "项目树、front matter、链接巡检与验收清单",
    "diff": 2,
    "file": "sections/8-1.html"
   }
  ]
 }
];
