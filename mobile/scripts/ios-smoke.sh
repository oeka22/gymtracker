#!/bin/bash
# Prüft die gebaute iOS-App im Simulator: Start, native Brücke (Sicherungsdatei), Wiederherstellung.
set -euo pipefail
app=$1; id=io.github.oeka22.gymtracker; out=smoke; mkdir -p "$out"
udid=$(xcrun simctl list devices available -j | python3 -c "
import json,sys
d=[x for k,v in json.load(sys.stdin)['devices'].items() if 'iOS' in k for x in v if x['name'].startswith('iPhone')]
d.sort(key=lambda x:(not x['name'].endswith('e') and 'SE' not in x['name'],'Pro' in x['name'],x['name'])); print(d[0]['udid']); print(d[0]['name'],file=sys.stderr)")
# simctl bleibt auf den GitHub-Rechnern gelegentlich hängen: jeder Aufruf hat ein Zeitlimit,
# und das Hochfahren wird mit einem frisch zurückgesetzten Simulator bis zu dreimal versucht.
lim() { local t=$1; shift; echo "$(date +%T) $*" >&2; perl -e 'alarm shift; exec @ARGV' "$t" "$@"; }
sim() { lim 120 xcrun simctl "$@"; }
up=
for n in 1 2 3; do
  if lim 60 xcrun simctl boot "$udid" && lim 420 xcrun simctl bootstatus "$udid" >/dev/null; then up=1; break; fi
  echo "Simulator startet nicht (Versuch $n)"
  killall -9 com.apple.CoreSimulator.CoreSimulatorService Simulator 2>/dev/null || true
  sleep 5; lim 60 xcrun simctl shutdown "$udid" || true; lim 60 xcrun simctl erase "$udid" || true
done
[ -n "$up" ] || { echo "FAIL  Simulator startet nicht"; exit 1; }
sim install "$udid" "$app"
sim launch "$udid" "$id" -AppleLanguages '(de)' -AppleLocale de_DE
sleep 20
sim io "$udid" screenshot "$out/1-start.png"
lib="$(sim get_app_container "$udid" "$id" data)/Library"
test -s "$lib/gymtracker-a.json" && echo "ok    Sicherungsdatei angelegt"
sim terminate "$udid" "$id"
# Neuerer Stand nur in der Datei: Die App muss ihn übernehmen und wieder sichern
python3 - "$lib" <<'P'
import json, sys, time
f = sys.argv[1] + '/gymtracker-a.json'
d = json.load(open(f)); d['profile']['name'] = 'Probe'; d['settings']['lang'] = 'en'; d['updatedAt'] = int(time.time() * 1000)
json.dump(d, open(f, 'w'))
P
sim launch "$udid" "$id" -AppleLanguages '(de)' -AppleLocale de_DE
sleep 12
sim io "$udid" screenshot "$out/2-wiederhergestellt-englisch.png"
sim spawn "$udid" log show --last 2m --predicate 'process == "App"' --style compact > "$out/log.txt" || echo "Hinweis: Protokoll nicht lesbar"
if grep -E "GTNative |Uncaught|JS Eval error" "$out/log.txt"; then echo "FAIL  Fehler im Protokoll"; exit 1; fi
sim shutdown "$udid" || true
