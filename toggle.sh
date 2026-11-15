#!/usr/bin/env bash
# ---------------------------------------------------------------
# toggle.sh — 作品集站点 公开 / 私密 开关（GitHub Pages）
#
#   ./toggle.sh status   查看当前状态（默认）
#   ./toggle.sh off      转私有，站点下线
#   ./toggle.sh on       改回公开，重建 Pages，等待构建完成
#   ./toggle.sh hide     只关 Pages，仓库保持公开
#   ./toggle.sh show     只重建 Pages，仓库保持公开
#
# 背景：GitHub 免费账号的私有仓库不支持 Pages。
#       所以 off 会连带站点下线；on 必须重新创建 Pages 配置。
# ---------------------------------------------------------------
set -uo pipefail

REPO="${REPO:-HuangDesign/portfolio-site}"
OWNER="${REPO%%/*}"
NAME="${REPO##*/}"
OWNER_LC=$(printf '%s' "$OWNER" | tr '[:upper:]' '[:lower:]')
SITE="https://${OWNER_LC}.github.io/${NAME}/"
MAX_WAIT=36          # 最多检查次数
INTERVAL=10          # 每次间隔秒数
PAGES_JSON='{"source":{"branch":"main","path":"/"}}'

RED=$'\033[31m'; GREEN=$'\033[32m'; YELLOW=$'\033[33m'
CYAN=$'\033[36m'; BOLD=$'\033[1m'; RESET=$'\033[0m'

ok()   { printf '%s✓%s %s\n' "$GREEN"  "$RESET" "$*"; }
warn() { printf '%s!%s %s\n' "$YELLOW" "$RESET" "$*"; }
err()  { printf '%s✗%s %s\n' "$RED"    "$RESET" "$*"; }
info() { printf '%s→%s %s\n' "$CYAN"   "$RESET" "$*"; }

# ---------- 前置检查 ----------
command -v gh   >/dev/null 2>&1 || { err "未找到 gh"; exit 1; }
command -v curl >/dev/null 2>&1 || { err "未找到 curl"; exit 1; }
gh auth status  >/dev/null 2>&1 || { err "gh 未登录，请先执行 gh auth login"; exit 1; }

# ---------- 状态查询 ----------
visibility() {
  gh repo view "$REPO" --json visibility --jq .visibility 2>/dev/null || echo "UNKNOWN"
}

# 返回 built / building / errored / unknown / none
pages_state() {
  local out s
  if out=$(gh api "repos/$REPO/pages" --jq '.status // "unknown"' 2>/dev/null); then
    s=$(printf '%s' "$out" | tr -d '\n\r ')
    case "$s" in
      built|building|errored|unknown) printf '%s' "$s" ;;
      *) printf 'none' ;;
    esac
  else
    printf 'none'
  fi
}

site_code() {
  curl -s -o /dev/null -w '%{http_code}' --max-time 25 "$SITE" 2>/dev/null || echo "000"
}

# ---------- 启用 Pages ----------
enable_pages() {
  local out
  info "启用 Pages…"
  out=$(printf '%s' "$PAGES_JSON" \
        | gh api --method POST "repos/$REPO/pages" --input - 2>&1)

  if printf '%s' "$out" | grep -q 'already enabled'; then
    ok "Pages 配置已存在"
  elif printf '%s' "$out" | grep -q '"url"'; then
    ok "Pages 配置已创建"
  else
    err "启用 Pages 失败"
    printf '   %s\n' "$out"
    return 1
  fi

  # 新建配置后构建队列可能是空的，需要主动触发一次
  sleep 2
  info "触发构建…"
  out=$(gh api --method POST "repos/$REPO/pages/builds" 2>&1)
  case "$out" in
    *queued*) ok "构建已排队" ;;
    *)        warn "触发构建返回：$out（若已在进行中可忽略）" ;;
  esac
}

# ---------- 等待构建 ----------
wait_build() {
  local i s
  info "等待构建完成…"
  for ((i = 1; i <= MAX_WAIT; i++)); do
    s=$(gh api "repos/$REPO/pages/builds/latest" --jq '.status' 2>/dev/null)
    case "$s" in
      built)
        ok "构建完成（第 ${i} 次检查）"
        return 0 ;;
      errored)
        err "构建失败，请到仓库 Settings → Pages 查看日志"
        return 1 ;;
      "")
        printf '   第 %d 次：构建排队中\n' "$i" ;;
      *)
        printf '   第 %d 次：%s\n' "$i" "$s" ;;
    esac
    sleep "$INTERVAL"
  done
  warn "等待超时（约 $((MAX_WAIT * INTERVAL)) 秒），站点可能稍后才生效"
  return 1
}

check_site() {
  local code
  info "测试站点访问…"
  code=$(site_code)
  case "$code" in
    200) ok "站点可访问：$SITE" ;;
    404) err "站点返回 404，构建可能尚未生效，稍后再试" ;;
    000) warn "连接失败，可能网络问题，请用浏览器再试" ;;
    *)   warn "站点返回 HTTP $code" ;;
  esac
}

# ---------- 命令 ----------
cmd_status() {
  local vis st code
  vis=$(visibility); st=$(pages_state); code=$(site_code)

  printf '%s可见性%s   %s\n' "$BOLD" "$RESET" "$vis"
  printf '%sPages%s    %s\n' "$BOLD" "$RESET" "$st"
  printf '%s站点%s     %s\n' "$BOLD" "$RESET" "$SITE"
  printf '%sHTTP%s     %s\n' "$BOLD" "$RESET" "$code"
  echo

  if [ "$vis" = "PRIVATE" ]; then
    if [ "$code" = "200" ]; then
      warn "私有，但 CDN 缓存仍能打开（约 10 分钟内自动失效）"
    else
      ok "私有，站点已下线"
    fi
  elif [ "$code" = "200" ]; then
    ok "公开可访问"
  elif [ "$st" = "none" ]; then
    warn "仓库公开，但 Pages 未启用 —— 运行 ./toggle.sh on"
  else
    warn "仓库公开，站点未正常响应（HTTP $code）"
  fi
}

cmd_off() {
  local out
  if [ "$(visibility)" = "PRIVATE" ]; then
    warn "仓库已是私有，无需操作"
    return 0
  fi
  info "把仓库转为私有…"
  if out=$(gh repo edit "$REPO" --visibility private \
             --accept-visibility-change-consequences 2>&1); then
    ok "仓库已转私有"
    warn "GitHub 已清除 Pages 配置"
    warn "CDN 缓存最长约 10 分钟失效，期间旧链接可能仍能打开"
    echo "  恢复：./toggle.sh on"
  else
    err "转换失败"
    printf '   %s\n' "$out"
    return 1
  fi
}

cmd_on() {
  local out
  if [ "$(visibility)" != "PUBLIC" ]; then
    info "把仓库改回公开…"
    if out=$(gh repo edit "$REPO" --visibility public \
               --accept-visibility-change-consequences 2>&1); then
      ok "仓库已公开"
      sleep 3
    else
      err "改回公开失败"
      printf '   %s\n' "$out"
      return 1
    fi
  else
    info "仓库已是公开状态"
  fi
  enable_pages || return 1
  wait_build
  check_site
}

cmd_hide() {
  if [ "$(pages_state)" = "none" ]; then
    warn "Pages 当前未启用"
    return 0
  fi
  info "关闭 Pages（仓库保持公开）…"
  if gh api --method DELETE "repos/$REPO/pages" >/dev/null 2>&1; then
    ok "Pages 已关闭，站点下线"
    warn "仓库仍公开，源码可下载"
  else
    err "关闭失败"
    return 1
  fi
}

cmd_show() {
  enable_pages || return 1
  wait_build
  check_site
}

usage() {
  cat <<EOF
用法：./toggle.sh <命令>

  status   查看可见性、Pages 状态、站点 HTTP 状态（默认）
  off      转私有，站点与源码都不可见  ★推荐的关闭方式
  on       改回公开，重建 Pages 并等待构建
  hide     只关 Pages，仓库保持公开（源码仍可下载）
  show     只重建 Pages

仓库：$REPO
站点：$SITE
EOF
}

case "${1:-status}" in
  status)         cmd_status ;;
  off)            cmd_off ;;
  on)             cmd_on ;;
  hide)           cmd_hide ;;
  show)           cmd_show ;;
  -h|--help|help) usage ;;
  *) err "未知命令：$1"; echo; usage; exit 1 ;;
esac
