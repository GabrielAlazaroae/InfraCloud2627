#!/bin/bash
# Usage: ./test_script_flask_app_login.sh   (server must run on https://localhost:5555)
URL=https://localhost:5555
INSECURE_USER=${INSECURE_USER:-alice}
INSECURE_PW=${INSECURE_PW:-plainpw123}
SECURE_USER=${SECURE_USER:-bob}
SECURE_PW=${SECURE_PW:-S3cure!pw}
NEW_PW="N3w!${SECURE_PW}"
c() { echo; echo "== $*"; curl -k -s -w ' [HTTP %{http_code}]\n' "$@"; }

c -X DELETE $URL/delete/all
echo "--- v1 (insecure)"
c -X POST -F "username=$INSECURE_USER" -F "password=$INSECURE_PW" $URL/signup/v1
c -X POST -F "username=$INSECURE_USER" -F "password=$INSECURE_PW" $URL/login/v1
c -X POST -F "username=$INSECURE_USER" -F "password=wrong" $URL/login/v1
echo "--- v2 (secure)"
c -X POST -F "username=$SECURE_USER" -F "password=$SECURE_PW" $URL/signup/v2
c -X POST -F "username=$SECURE_USER" -F "password=$SECURE_PW" $URL/login/v2
c -X POST -F "username=$SECURE_USER" -F "password=wrong" $URL/login/v2
echo "--- change password"
c -X POST -F "username=$SECURE_USER" -F "password=$SECURE_PW" -F "new_password=$NEW_PW" $URL/change_password
c -X POST -F "username=$SECURE_USER" -F "password=$SECURE_PW" $URL/login/v2
c -X POST -F "username=$SECURE_USER" -F "password=$NEW_PW" $URL/login/v2
c -X DELETE $URL/delete/all
