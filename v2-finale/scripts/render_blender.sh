#!/usr/bin/env bash
# 从 WSL 调用 Windows Blender 5.3
# 用法: scripts/render_blender.sh -b scene.blend --python build.py
set -euo pipefail

# 外层若用 flock 串行调度多种渲染，必须用另一把锁，并统一先外后内。
# 重复打开同一锁文件（含别名）会与自己竞争，内层返回 75。
LOCK_FILE="${RSRM_RENDER_LOCK:-/tmp/rsrm-blender-render.lock}"
TIMEOUT_SECONDS="${RSRM_BLENDER_TIMEOUT:-1800}"

BLENDER="/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
compiler=/mnt/c/Windows/Microsoft.NET/Framework64/v4.0.30319/csc.exe

# Process.WaitForExit 接收 Int32 毫秒。
if ! [[ "$TIMEOUT_SECONDS" =~ ^[1-9][0-9]{0,6}$ ]] || (( TIMEOUT_SECONDS > 2147483 )); then
  echo "Invalid RSRM_BLENDER_TIMEOUT: $TIMEOUT_SECONDS" >&2
  exit 2
fi

for tool in flock timeout wslpath python3 "$compiler"; do
  if ! command -v "$tool" >/dev/null 2>&1; then
    echo "Missing render guard dependency: $tool" >&2
    exit 127
  fi
done
if [[ ! -f "$BLENDER" ]]; then
  echo "Blender not found at: $BLENDER" >&2
  exit 1
fi

exec 9>>"$LOCK_FILE"
if ! flock -n 9; then
  echo "Render already running (lock: $LOCK_FILE)" >&2
  exit 75
fi

# 在私有临时目录编译，避免提交或复用过期的 Windows 二进制文件。
source_file=$(wslpath -aw "$(dirname -- "$0")/render_blender.cs")
binary=$(wslpath -w "$BLENDER")
work=$(mktemp -d)
guard="$work/guard.exe"
cleanup() {
  rm -f -- "$guard"
  rmdir -- "$work"
}
trap cleanup EXIT
output=$(wslpath -aw "$guard")
timeout -k 10s 30s "$compiler" /nologo /target:exe "/out:$output" "$source_file"
chmod +x "$guard"

# 先按 Win32 规则引用参数。末尾加占位符，防止命令替换丢掉 Python 表达式的尾换行。
arguments=$(python3 -c '
import subprocess, sys
print(subprocess.list2cmdline(sys.argv[1:]), end=".")
' "$@")

cancel() {
  trap '' HUP INT TERM
  kill -TERM "$supervisor" 2>/dev/null || true
  wait "$supervisor" || true
  exit 143
}

# Windows 端负责计时并等待退出。另留 10 秒启动、10 秒关窗，WSL 仅作兜底。
# 锁仅覆盖使用同一锁文件的包装器，无法约束直接启动的进程或宿主机故障。
timeout --signal=TERM --kill-after=10s "$((TIMEOUT_SECONDS + 20))" \
  "$guard" "$binary" "$TIMEOUT_SECONDS" "${arguments%.}" <&0 &
supervisor=$!
trap cancel HUP INT TERM
wait "$supervisor"
