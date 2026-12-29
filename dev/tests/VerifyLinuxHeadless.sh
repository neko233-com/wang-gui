#!/usr/bin/env bash
# Executes only supplied reviewed native x86_64 Linux artifacts, no GUI device.
set -euo pipefail
[[ $(uname -m) == x86_64 ]] || { echo 'x86_64 Linux required' >&2; exit 2; }
[[ $# == 4 ]] || { echo 'usage: VerifyLinuxHeadless.sh DEV_PROBE CLIENT APP_RELEASE APP_DEV' >&2; exit 2; }
probe=$(realpath "$1"); client=$(realpath "$2"); release=$(realpath "$3"); dev=$(realpath "$4")
for binary in "$probe" "$client" "$release" "$dev"; do [[ -x "$binary" ]] || exit 2; sha256sum "$binary"; done
umask 077
root=$(mktemp -d /tmp/wang-gui-linux-headless.XXXXXX)
cleanup(){
    # Only direct jobs owned by this one isolated fixture shell.
    for pid in $(jobs -pr); do kill "$pid" 2>/dev/null || true; done
    wait 2>/dev/null || true
    [[ $root == /tmp/wang-gui-linux-headless.* && -d $root && ! -L $root ]] && rm -rf -- "$root"
}
trap cleanup EXIT
mkdir "$root/A" "$root/B"
for name in A B; do od -An -tx1 -N32 /dev/urandom | tr -d ' \n' > "$root/$name/token"; [[ $(wc -c < "$root/$name/token") == 64 ]]; done
(cd "$root/A" && exec "$probe" A 127.0.0.1:0 >ready.log 2>stderr.log)& a=$!
(cd "$root/B" && exec "$probe" B 127.0.0.1:0 >ready.log 2>stderr.log)& b=$!
for i in {1..120}; do
  if grep -q '^ready 127\.0\.0\.1:' "$root/A/ready.log" && grep -q '^ready 127\.0\.0\.1:' "$root/B/ready.log"; then break; fi
  kill -0 "$a" && kill -0 "$b" || { echo 'probe exited before ready'; exit 1; }
  sleep .05
done
pa=$(sed -n 's/^ready \(127\.0\.0\.1:[0-9]\+\)$/\1/p' "$root/A/ready.log")
pb=$(sed -n 's/^ready \(127\.0\.0\.1:[0-9]\+\)$/\1/p' "$root/B/ready.log")
[[ -n $pa && -n $pb && $pa != "$pb" ]]
(cd "$root" && timeout 20s "$client" A "$pa" B "$pb")
# Acknowledged close must terminate both exact children; outer container is bounded.
wait "$a"; wait "$b"
boundary(){
    local expected=$1 binary=$2; shift 2
    [[ $# -gt 0 && $1 == --* ]] || { echo 'refuse empty boundary argv'; exit 2; }
    local code=0
    (cd "$root" && timeout 5s "$binary" "$@" >boundary.out 2>boundary.err) || code=$?
    [[ $code == "$expected" ]] || { echo "boundary failed code=$code expected=$expected"; cat "$root/boundary.out" "$root/boundary.err"; exit 1; }
    echo "boundary $* exit=$code"
    cat "$root/boundary.out"
}
boundary 0 "$release" --help
for flag in --offscreen --agent --capture --session-root --address; do boundary 2 "$release" "$flag"; done
boundary 0 "$dev" --help
boundary 2 "$dev" --session-root "$root/A" --instance A --address 127.0.0.1:0 --offscreen
[[ ! -e $root/A/ready.json ]]
echo 'linux-x64-native-headless-app-boundaries-ok; GPU/display/input remain unverified'
