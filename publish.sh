#!/usr/bin/env bash
# ---------------------------------------------------------------
# publish.sh — 把站点内容同步到公开仓并部署
#
#   ./publish.sh                    用默认提交信息
#   ./publish.sh "改了首页文案"      自定义提交信息
#
# 流程：同步文件 → 补 noindex → 提交 → 推送 → 等构建 → 验证访问
# ---------------------------------------------------------------
set -uo pipefail

SRC="$(cd "$(dirname "$0")" && pwd)"
PUB="$SRC/.publish"
MSG="${1:-更新：$(date '+%Y-%m-%d %H:%M')}"

RED=$'\033[31m'; GREEN=$'\033[32m'; YELLOW=$'\033[33m'
CYAN=$'\033[36m'; BOLD=$'\033[1m'; RESET=$'\033[0m'
ok()   { printf '%s✓%s %s\n' "$GREEN"  "$RESET" "$*"; }
warn() { printf '%s!%s %s\n' "$YELLOW" "$RESET" "$*"; }
err()  { printf '%s✗%s %s\n' "$RED"    "$RESET" "$*"; }
info() { printf '%s→%s %s\n' "$CYAN"   "$RESET" "$*"; }

[ -d "$PUB/.git" ] || { err "找不到发布仓 $PUB，请先确认 .publish 存在"; exit 1; }

# ---------- 1. 同步站点文件 ----------
info "同步站点文件…"
for p in index.html css js about-method design-system \
         project-alarm project-answer project-answer-work project-talent; do
  [ -e "$SRC/$p" ] && rsync -a --delete "$SRC/$p" "$PUB/"
done
mkdir -p "$PUB/assets"
[ -d "$SRC/assets/img" ]     && rsync -a --delete "$SRC/assets/img"     "$PUB/assets/"
[ -d "$SRC/assets/product" ] && rsync -a --delete "$SRC/assets/product" "$PUB/assets/"

find "$PUB" -name '.DS_Store' -not -path '*/.git/*' -delete

# ---------- 2. 部署必需文件 ----------
printf 'User-agent: *\nDisallow: /\n' > "$PUB/robots.txt"
printf '/*\n  X-Robots-Tag: noindex, nofollow\n' > "$PUB/_headers"
touch "$PUB/.nojekyll"

# ---------- 3. 补 noindex 元标签 ----------
added=0
while IFS= read -r f; do
  if ! grep -q 'name="robots"' "$f"; then
    sed -i '' 's|<head>|<head>\n  <meta name="robots" content="noindex, nofollow">|' "$f"
    added=$((added + 1))
  fi
done < <(find "$PUB" -name '*.html' -not -path '*/.git/*')
[ "$added" -gt 0 ] && ok "为 $added 个页面补上 noindex"

# ---------- 4. 提交 ----------
if git -C "$PUB" diff --quiet && git -C "$PUB" diff --cached --quiet \
   && [ -z "$(git -C "$PUB" ls-files --others --exclude-standard)" ]; then
  warn "内容没有变化，跳过提交"
  exit 0
fi

info "提交改动…"
git -C "$PUB" add -A
changed=$(git -C "$PUB" diff --cached --name-only | wc -l | tr -d ' ')
git -C "$PUB" commit -q -m "$MSG" || { err "提交失败"; exit 1; }
ok "已提交 $changed 个文件：$MSG"

# ---------- 5. 推送 ----------
info "推送到 GitHub…"
if ! out=$(git -C "$PUB" push 2>&1); then
  err "推送失败"
  printf '%s\n' "$out"
  exit 1
fi
ok "推送完成"

# ---------- 6. 等待构建 ----------
info "等待 GitHub Pages 构建…"
for i in $(seq 1 36); do
  s=$(gh api repos/942852369/portfolio-site/pages/builds/latest --jq '.status' 2>/dev/null)
  case "$s" in
    built)   ok "构建完成（第 ${i} 次检查）"; break ;;
    errored) err "构建失败，请到仓库 Settings → Pages 查看日志"; exit 1 ;;
    "")      printf '   第 %d 次：排队中\n' "$i" ;;
    *)       printf '   第 %d 次：%s\n' "$i" "$s" ;;
  esac
  [ "$i" -eq 36 ] && { warn "等待超时，稍后手动确认"; break; }
  sleep 10
done

# ---------- 7. 验证 ----------
SITE="https://942852369.github.io/portfolio-site/"
info "验证站点…"
code=$(curl -s -o /dev/null -w '%{http_code}' --max-time 25 "$SITE" 2>/dev/null || echo 000)
case "$code" in
  200) ok "已上线：$SITE" ;;
  404) err "站点返回 404，可能还在生效中，稍后再看" ;;
  *)   warn "站点返回 HTTP $code，请用浏览器确认" ;;
esac
