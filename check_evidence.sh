#!/bin/zsh
# macOS 共通ログは zsh 専用。bash/sh で呼ばれても同じ入口を使う。
if [ -z "${ZSH_VERSION:-}" ]; then exec /bin/zsh "$0" "$@"; fi

tool_dir=${0:A:h}
# evidence を直接含む案件ディレクトリ
d_dir="$tool_dir/sample/test-111111"
o_dir="$tool_dir/sample/test-222222"

SCRIPT_NAME_STR=check_evidence
source "$HOME/opt/script/common/common_func.sh" || exit 50

usage="使い方: $0 -d|-o|-dm|-om"
if [[ $# == 1 && ( $1 == -help || $1 == --help || $1 == -usage ) ]]; then
  print -r -- "$usage"
  print -r -- "-d: $d_dir"
  print -r -- "-o: $o_dir"
  print -r -- "m を付けると先頭番号の検査を端末ごとの最小番号から開始（通常は001）"
  exit 0
fi

if (( $# != 1 )); then
  print -ru2 -- "$usage"
  exit 2
fi
case "$1" in
  -d|-dm|-md) case_dir="$d_dir" ;;
  -o|-om|-mo) case_dir="$o_dir" ;;
  *) print -ru2 -- "$usage"; exit 2 ;;
esac
scan_options=()
if [[ $1 == *m* ]]; then
  scan_options+=(--minimum)
fi
python3 "$tool_dir/scan.py" "${scan_options[@]}" "$case_dir"
scan_result=$?
if (( scan_result != 0 )); then
  LogPut ERROR "検査を完了できませんでした。" "STDOUT" >&2
fi
exit "$scan_result"
