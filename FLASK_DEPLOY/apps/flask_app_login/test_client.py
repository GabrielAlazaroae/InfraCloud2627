import requests, urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
URL = "https://localhost:5555"
INSECURE_USER, INSECURE_PW = "alice", "plainpw123"
SECURE_USER, SECURE_PW = "bob", "S3cure!pw"
NEW_PW = "N3w!" + SECURE_PW


def call(method, path, expected, **data):
    r = requests.request(method, URL + path, data=data or None, verify=False)
    print(f"{method} {path} {data.get('username', '')} -> {r.status_code} {r.text.strip()}")
    assert r.status_code == expected, f"expected {expected}"


call("DELETE", "/delete/all", 200)
call("POST", "/signup/v1", 201, username=INSECURE_USER, password=INSECURE_PW)
call("POST", "/login/v1", 200, username=INSECURE_USER, password=INSECURE_PW)
call("POST", "/login/v1", 401, username=INSECURE_USER, password="wrong")
call("POST", "/login/v1", 401, username="x' OR '1'='1", password="x' OR '1'='1")  # injection fails
call("POST", "/signup/v2", 201, username=SECURE_USER, password=SECURE_PW)
call("POST", "/login/v2", 200, username=SECURE_USER, password=SECURE_PW)
call("POST", "/login/v2", 401, username=SECURE_USER, password="wrong")
call("POST", "/change_password", 200, username=SECURE_USER, password=SECURE_PW, new_password=NEW_PW)
call("POST", "/login/v2", 401, username=SECURE_USER, password=SECURE_PW)
call("POST", "/login/v2", 200, username=SECURE_USER, password=NEW_PW)
call("DELETE", "/delete/all", 200)
print("ALL TESTS PASSED")
