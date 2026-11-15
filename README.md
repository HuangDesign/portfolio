# 黄红艺 · 作品集

AI 产品设计师作品集，纯静态站点（HTML / CSS / JS），通过 GitHub Pages 托管。

| 项目 | 地址 |
|---|---|
| 线上站点 | https://huangdesign.github.io/portfolio-site/ |
| 源码仓库（私有） | `HuangDesign/portfolio` |
| 发布仓库（公开） | `HuangDesign/portfolio-site` |
| 协作约定 | [AGENTS.md](AGENTS.md) |

日常操作：`./publish.sh "说明"` 发布更新，`./toggle.sh on|off` 开关站点访问。

---

## 关于这份作品集

由一份 62 页、17.9MB 的 PDF 重构而成：拆成 7 个可导航页面，图片全部转为 webp（约 6.7MB），首屏秒开。

## 一、目录结构

```
portfolio-site/
├── index.html                      ← 首页（个人介绍 + 鱼骨图工作经历 + 项目目录卡片）
├── css/style.css                   ← 全局样式（改颜色/字体在这）
├── css/project-case.css            ← 项目详情页共用视觉模板
├── js/main.js                      ← 图片懒加载 + 导航高亮
├── assets/img/p01.webp … p62.webp  ← 62 张页面图（PDF 渲染，已压缩）
├── assets/product/                 ← 产品真实界面高清截图（来自 Figma 源文件）
│   ├── answer/  6 张（意图澄清/文档生成/引用溯源/技能面板/大纲）
│   ├── talent/  6 张（考试/签到/课程/认证）
│   ├── alarm/   3 张（实时报警/视频监控）
│   └── design-system/ 1 张（设计规范封面）
├── project-answer/index.html       ← 项目1：企业级方案生成 AI Agent（含真实产品界面）
├── project-answer-work/index.html  ← 项目2：Answer 智能工作伙伴（推演 + 方案两幕）
├── project-talent/index.html       ← 项目3：Talent 实训云（含真实产品界面）
├── project-alarm/index.html        ← 项目4：实时报警系统（含真实产品界面）
├── design-system/index.html        ← 项目5：设计规范（外壳 + iframe）
├── design-system/spec.html         ← Answer Design System 2.0 单文件规范
├── about-method/index.html         ← 项目6：方法论与影响力
├── assets/img/answer-*.webp        ← Answer 案例流程图与封面
├── assets/product/answer-work/     ← Answer 真实产品界面截图
└── README.md                        ← 本文件
```

## 二、发布更新

站点已经搭好，日常只需要一条命令：

```bash
./publish.sh "这次改了什么"
```

脚本会自动完成：同步站点文件到 `.publish/` → 补 `noindex` 标记 → 列出改动并等你确认 → 提交推送 → 等待构建 → 验证访问。

首次搭建时的步骤是：新建公开仓库 `portfolio-site` → **Settings → Pages** → Source 选 `Deploy from a branch`、分支 `main`、目录 `/ (root)` → 保存，等 1-2 分钟生效。

线上地址：`https://huangdesign.github.io/portfolio-site/`

## 三、本地预览

推荐起一个本地服务，这样与线上环境一致：

```bash
python3 -m http.server 8000
```

打开 <http://127.0.0.1:8000/> 即可。

也可以直接双击 `index.html`，纯静态站无需任何依赖。

## 四、如何修改内容

| 想改什么 | 改哪里 |
|---|---|
| 姓名 / 求职意向 / 联系方式 | 每个页面的 `<header>` 和 `<section class="hero">` |
| 项目卡片封面图 | `index.html` 里 `<img src="assets/img/pXX.webp">` 的 `pXX` |
| 某个项目页的文字 | 对应 `project-xxx/index.html` 里 `<p class="module-desc">` |
| 颜色 / 字体 / 布局 | `css/style.css` 顶部 `:root` 里的变量 |
| 替换某张图 | 用新图覆盖 `assets/img/pXX.webp`（建议同尺寸 1600×900） |

## 五、可选优化（建议做）

1. **换掉占位封面图**：首页 4 张项目卡目前用的是自动挑选的页面图，你可以改成更抓眼的封面。
2. **换头像**：首页 `<div class="avatar">黄</div>` 可以替换成一张真人头像图。
3. **加公司 logo**：参考原作品集，在「工作经历」时间线里给华为 / 锐捷 / 涂鸦 / 海康各加一个 logo 图标。
4. **文字更精炼**：目前每个项目页的文字是从你 PDF 提取概括的，建议你通读一遍，把口语/概括不准确的改掉。
5. **压缩更多图**：如果以后新增图片，用 [squoosh.app](https://squoosh.app) 转成 webp 再上传。

## 六、常见问题

- **图片不显示？** 检查 `assets/img/` 下是否有对应的 `pXX.webp`，路径是否和 `<img src>` 一致（项目页用 `../assets/`，首页用 `assets/`）。
- **改完没生效？** GitHub Pages 有缓存，刷新页面用 `Ctrl/Cmd + Shift + R` 强制刷新。
- **手机上看太挤？** 样式已做响应式，手机端卡片会自动变单列。

---

### 关于原始素材

`assets/deck/Answer-安Sir-案例-20页.pdf` 是 Answer 案例的 20 页原始长图，站点没有引用它，仅作归档保留。
