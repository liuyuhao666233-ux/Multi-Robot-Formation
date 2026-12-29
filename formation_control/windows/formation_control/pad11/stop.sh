cd "$(dirname "$0")"
p=$(cat "$(cat current)/pid") || exit 0
if [[ "$p" =~ ^[0-9]+$ ]] && [ "$(readlink /proc/$p/cwd)" = "$PWD" ] && grep -aq run.sh /proc/$p/cmdline; then
 kill -TERM "$p"
fi
