#!/usr/bin/env bash
# End-to-end tests van buitenaf met curl.  Gebruik: ./test.sh <host> [poort_app1=8050] [poort_app2=5555]
# App 2 is HTTPS met ad-hoc certificaat (-k); zet TLS=0 voor HTTP (bv. lokaal testen met USE_TLS=0).
HOST="${1:?Gebruik: $0 <host> [poort_app1] [poort_app2]}"
P1="${2:-8050}"; P2="${3:-5555}"
[ "${TLS:-1}" = 0 ] && S=http || S=https
FAILS=0
check() { # check <naam> <commando...>
  local name="$1"; shift
  if "$@" >/dev/null 2>&1; then echo "PASS: $name"; else echo "FAIL: $name"; FAILS=$((FAILS+1)); fi
}
JAR=$(mktemp); trap 'rm -f "$JAR"' EXIT
USER_NAME="test$RANDOM"; PW="Test1234!"
URL2="$S://$HOST:$P2"

# App 1
PAGE=$(curl -s -m 10 "http://$HOST:$P1/")
check "app1: 'Called via IP Gateway'" grep -q "Called via IP Gateway" <<<"$PAGE"
check "app1: datum aanwezig"          grep -q "Datum en tijd: [0-9][0-9]-[0-9][0-9]-" <<<"$PAGE"
check "app1: map-div aanwezig"        grep -q 'id="map"' <<<"$PAGE"

# App 2
check "app2: GET /login geeft 200" test "$(curl -sk -m 10 -o /dev/null -w '%{http_code}' "$URL2/login")" = 200
check "app2: signup (201)" test "$(curl -sk -m 10 -c "$JAR" -b "$JAR" -o /dev/null -w '%{http_code}' \
  --data-urlencode "username=$USER_NAME" --data-urlencode "password=$PW" --data-urlencode "password2=$PW" "$URL2/signup")" = 201
check "app2: login geeft 302 naar /welcome" bash -c \
  "curl -sk -m 10 -c '$JAR' -b '$JAR' -o /dev/null -w '%{http_code} %{redirect_url}' \
   --data-urlencode 'username=$USER_NAME' --data-urlencode 'password=$PW' '$URL2/login' | grep -Eq '^302 .*/welcome\$'"
WELCOME=$(curl -sk -m 10 -b "$JAR" "$URL2/welcome")
check "app2: /welcome bevat gebruikersnaam" grep -q "Welcome, $USER_NAME" <<<"$WELCOME"

[ "$FAILS" -eq 0 ] && echo "ALLES OK" || echo "$FAILS test(s) mislukt"
exit $((FAILS>0))
