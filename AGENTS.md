# 工作约定（给 AI 协作与未来的自己）

## 最重要的规则：先告知，后提交

改完设计或代码后，**不要自动提交到 GitHub**。必须先把改动讲清楚，得到明确同意之后，才提交并推送。

具体顺序：

1. **改本地文件** —— 随时可以做，不推送
2. **主动报告** —— 说清改了哪些文件、为什么改、有什么影响
3. **等待确认** —— 用户明确说「提交 / 可以推」之后才继续
4. **提交并推送** —— 两个仓库都要同步

两个仓库各管什么：

| 仓库 | 可见性 | 内容 | 更新命令 |
|---|---|---|---|
| `HuangDesign/portfolio` | 私有 | 源码母本：含 `部署说明.md`、`assets/deck`、`preview/`、构建脚本、完整历史 | `git add -A && git commit` + `git push` |
| `HuangDesign/portfolio-site` | 公开 | 发布副本：只含站点文件，供 GitHub Pages 托管 | `./publish.sh "说明"` |

`./publish.sh` 默认会在推送前列出改动清单并要求输入 `y` 确认；加 `--yes` 才跳过。**只有用户明确同意后才能用 `--yes`。**

## 目录结构

```
index.html                  首页
project-answer/             AI 助手（企业级方案生成 Agent）
project-answer-work/        AI 办公（Answer 工作伙伴）
project-talent/             华为实训云平台
project-alarm/              实时报警系统
design-system/              设计规范（外壳 + spec.html）
about-method/               个人影响力
css/                        style.css / case.css / project-case.css
js/main.js                  懒加载、导航高亮、章节 scroll-spy、灯箱
assets/img, assets/product  图片素材
.publish/                   发布副本（独立 git 仓，已 gitignore）
toggle.sh                   站点公开/私密切换
publish.sh                  发布到 GitHub Pages
```

## 布局约定

滚动条只出现在顶栏下方，全站统一。实现方式：

- `body` 为 `flex` 纵向布局，`overflow: hidden`
- 正文包在 `<div class="page-scroll" id="pageScroll">` 里
- 顶栏用普通定位（不是 `sticky`），靠 flex 固定在上方
- 吸顶的章节导航用 `top: 0`（相对滚动容器）
- 涉及滚动的 JS 一律读容器 `scrollTop`，不要用 `window.scrollY`

新增页面时必须同样包裹 `.page-scroll`，否则内容会被裁掉。

## 其他注意事项

- 静态资源**不要加 `?v=` 查询串**：`file://` 协议不认，会导致本地双击预览时 CSS/JS 全部加载失败。
- 发布副本会自动注入 `<meta name="robots" content="noindex, nofollow">`、`robots.txt`、`_headers`，无需手工维护。
- 站点默认私有托管，找工作时用 `./toggle.sh on` 打开，结束后 `./toggle.sh off` 关闭。转私有会清除 Pages 配置，`on` 会重建并等待构建。
- 本地预览：`python3 -m http.server 8000`，访问 http://127.0.0.1:8000/
