#!/usr/bin/env bash
# Privacy Guard：扫描提交说明与已跟踪文件中的常见密钥/令牌样式。
# 用法：
#   privacy-guard.sh message <文件路径>   # 文件内容为 commit message
#   privacy-guard.sh files                  # 扫描 git ls-files 内文本
#   privacy-guard.sh staged                 # 扫描暂存区新增内容（pre-commit 用）
#   privacy-guard.sh history                # 扫描全部历史里是否出现过私有 IP
#   privacy-guard.sh install-hook           # 安装 pre-commit 钩子（调用 staged）
#
# 私有 IP 清单（2026-11-08 起）：节点入口等“只能留在本机”的 IP，真源是
#   verge/generated/local/override.local.ini（被 .gitignore 排除）里出现的 IPv4，
#   以及可选的 verge/generated/local/private-denylist.local.txt（每行一个 IP，# 开头为注释）。
# 内网段（10/8、172.16/12、192.168/16、127/8、169.254/16、100.64/10）不算私有 IP，
# 因为公开模板里本来就要写它们。本机没有这两个文件时，IP 检查会提示并跳过。

set -euo pipefail

ROOT="$(git rev-parse --show-toplevel 2>/dev/null || true)"
if [[ -z "${ROOT}" ]]; then
  echo "error: privacy-guard.sh 必须在 Git 仓库内运行" >&2
  exit 2
fi
cd "$ROOT"

# 与 ERE / git grep -E 兼容的常见泄漏样式（收窄或加 path 排除以降低误报）
PATTERNS=(
  '-----BEGIN[A-Za-z0-9[:space:]]*PRIVATE[[:space:]]+KEY-----'
  'ghp_[A-Za-z0-9]{36}'
  'github_pat_[A-Za-z0-9_]{20,}'
  '[xX]ox[baprs]-[A-Za-z0-9-]{10,}'
  'AKIA[0-9A-Z]{16}'
  'sk_live_[0-9a-zA-Z]{20,}'
  'sk-ant-api[0-9]{2}-[A-Za-z0-9_-]{10,}'
  'sk-proj-[A-Za-z0-9_-]{20,}'
  'AIza[0-9A-Za-z_-]{30,}'
)

scan_message() {
  local f="${1:-}"
  if [[ -z "$f" || ! -f "$f" ]]; then
    echo "error: message 模式需要已有文件路径参数" >&2
    return 2
  fi
  local hit=0
  for re in "${PATTERNS[@]}"; do
    if grep -E -n -e "$re" "$f" >&2; then
      hit=1
    fi
  done
  if [[ "$hit" -ne 0 ]]; then
    echo "error: 提交说明中疑似包含密钥或令牌" >&2
    return 1
  fi
  return 0
}

scan_files() {
  local hit=0
  for re in "${PATTERNS[@]}"; do
    if git grep -n -E -I -e "$re" -- . >&2; then
      hit=1
    fi
  done
  if [[ "$hit" -ne 0 ]]; then
    echo "error: 已跟踪文件中检测到疑似密钥或令牌" >&2
    return 1
  fi
  return 0
}

LOCAL_DIR="verge/generated/local"
LOCAL_OVERRIDE="${LOCAL_DIR}/override.local.ini"
LOCAL_DENYLIST="${LOCAL_DIR}/private-denylist.local.txt"

# 输出私有 IP 清单（每行一个，去重）；没有本机文件时输出空
private_ips() {
  local src=()
  [[ -f "$LOCAL_OVERRIDE" ]] && src+=("$LOCAL_OVERRIDE")
  [[ -f "$LOCAL_DENYLIST" ]] && src+=("$LOCAL_DENYLIST")
  [[ ${#src[@]} -gt 0 ]] || return 0
  grep -h -v -E '^[[:space:]]*[;#]' "${src[@]}" 2>/dev/null \
    | grep -o -E '([0-9]{1,3}\.){3}[0-9]{1,3}' \
    | awk -F. '{ if($1==10||$1==127||$1==0||$1>=224||($1==192&&$2==168)||($1==172&&$2>=16&&$2<=31)||($1==169&&$2==254)||($1==100&&$2>=64&&$2<=127)) next; print }' \
    | sort -u
}

# 把私有 IP 清单写入临时文件；返回 0 表示有清单
write_denylist() {
  local out="$1"
  private_ips > "$out"
  [[ -s "$out" ]]
}

scan_private_ips_files() {
  local tmp; tmp="$(mktemp)"
  if ! write_denylist "$tmp"; then
    echo "提示: 本机没有私有 IP 清单（${LOCAL_OVERRIDE} / ${LOCAL_DENYLIST}），跳过私有 IP 检查" >&2
    rm -f "$tmp"; return 0
  fi
  local hit=0
  if git grep -n -I -F -f "$tmp" -- . >&2; then hit=1; fi
  rm -f "$tmp"
  if [[ "$hit" -ne 0 ]]; then
    echo "error: 已跟踪文件中出现私有 IP（节点入口等只能留在本机）；请挪到 ${LOCAL_OVERRIDE}" >&2
    return 1
  fi
  return 0
}

scan_staged() {
  local hit=0 tmp
  tmp="$(mktemp)"
  # 1) 暂存区新增行里的密钥样式
  local added; added="$(mktemp)"
  git diff --cached -U0 --no-color | grep -E '^\+' | grep -v -E '^\+\+\+' > "$added" || true
  for re in "${PATTERNS[@]}"; do
    if grep -E -n -e "$re" "$added" >&2; then hit=1; fi
  done
  # 2) 暂存区新增行里的私有 IP
  if write_denylist "$tmp"; then
    if grep -n -F -f "$tmp" "$added" >&2; then hit=1; fi
  else
    echo "提示: 本机没有私有 IP 清单，跳过私有 IP 检查" >&2
  fi
  rm -f "$tmp" "$added"
  if [[ "$hit" -ne 0 ]]; then
    echo "error: 暂存内容含疑似密钥或私有 IP，已拒绝提交（私有 IP 请放 ${LOCAL_OVERRIDE}）" >&2
    return 1
  fi
  return 0
}

scan_history() {
  local tmp; tmp="$(mktemp)"
  if ! write_denylist "$tmp"; then
    echo "提示: 本机没有私有 IP 清单，无法检查历史" >&2; rm -f "$tmp"; return 0
  fi
  local hit=0 ip
  while read -r ip; do
    [[ -n "$ip" ]] || continue
    if [[ -n "$(git log --all --oneline -S"$ip" 2>/dev/null)" ]]; then
      echo "error: 历史提交中出现过私有 IP（已隐去具体值）：$(git log --all --oneline -S"$ip" | head -3 | tr '\n' ' ')" >&2
      hit=1
    fi
  done < "$tmp"
  rm -f "$tmp"
  [[ "$hit" -eq 0 ]]
}

install_hook() {
  local hook="${ROOT}/.git/hooks/pre-commit"
  if [[ -e "$hook" ]] && ! grep -q "privacy-guard.sh" "$hook"; then
    echo "error: ${hook} 已存在且不是本脚本安装的，请手动合并" >&2
    return 1
  fi
  printf '#!/usr/bin/env bash\n# 由 verge/scripts/privacy-guard.sh install-hook 安装\nexec bash "$(git rev-parse --show-toplevel)/verge/scripts/privacy-guard.sh" staged\n' > "$hook"
  chmod +x "$hook"
  echo "已安装 pre-commit 钩子：${hook}"
}

case "${1:-}" in
  message) scan_message "${2:-}" ;;
  files)   scan_files && scan_private_ips_files ;;
  staged)  sh .githooks/pre-commit && scan_staged ;;
  history) scan_history ;;
  install-hook) install_hook ;;
  *)
    echo "用法: $0 message <文件> | $0 files | $0 staged | $0 history | $0 install-hook" >&2
    exit 2
    ;;
esac
