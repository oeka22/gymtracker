#!/bin/bash
# Prüft die gebaute iOS-App im Simulator: Start, native Brücke (Sicherungsdatei), Wiederherstellung.
set -euo pipefail
app=$1; id=io.github.oeka22.gymtracker; out=smoke; mkdir -p "$out"
udid=$(xcrun simctl list devices available -j | python3 -c "
import json,sys
d=[x for k,v in json.load(sys.stdin)['devices'].items() if 'iOS' in k for x in v if x['name'].startswith('iPhone')]
d.sort(key=lambda x:('Pro Max' not in x['name'],x['name'])); print(d[0]['udid']); print(d[0]['name'],file=sys.stderr)")
xcrun simctl boot "$udid"; xcrun simctl bootstatus "$udid" -b >/dev/null
xcrun simctl install "$udid" "$app"
xcrun simctl launch "$udid" "$id" -AppleLanguages '(de)' -AppleLocale de_DE
sleep 20
xcrun simctl io "$udid" screenshot "$out/1-start.png"
lib="$(xcrun simctl get_app_container "$udid" "$id" data)/Library"
test -s "$lib/gymtracker-a.json" && echo "ok    Sicherungsdatei angelegt"
xcrun simctl terminate "$udid" "$id"
# Neuerer Stand nur in der Datei: Die App muss ihn übernehmen und wieder sichern
python3 - "$lib" <<'P'
import json, sys, time
f = sys.argv[1] + '/gymtracker-a.json'
d = json.load(open(f)); d['profile']['name'] = 'Probe'; d['settings']['lang'] = 'en'; d['updatedAt'] = int(time.time() * 1000)
json.dump(d, open(f, 'w'))
P
xcrun simctl launch "$udid" "$id" -AppleLanguages '(de)' -AppleLocale de_DE
sleep 12
xcrun simctl io "$udid" screenshot "$out/2-wiederhergestellt-englisch.png"
xcrun simctl spawn "$udid" log show --last 2m --predicate 'process == "App"' --style compact > "$out/log.txt" 2>/dev/null || true
if grep -E "GTNative |Uncaught|JS Eval error" "$out/log.txt"; then echo "FAIL  Fehler im Protokoll"; exit 1; fi
xcrun simctl shutdown "$udid"
