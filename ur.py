#!/usr/bin/env python3
"""URnetwork residential draw pipeline, per auauo_0 article (2026-12-04).
Steps: auth_code -> JWT -> long-term API key -> draw (auth-client) ->
test exit x3 -> ip-api ISP/hosting screen -> delete bad -> find-providers2 -> pin.
API key is stored ONLY in ./.key (chmod 600), never printed.
Proxy auth_tokens are printed only for proxies that pass screening, on demand.
"""
import json, os, subprocess, sys, urllib.request, urllib.error

BASE = "https://api.bringyour.com"
HERE = os.path.dirname(os.path.abspath(__file__))
KEYF = os.path.join(HERE, ".key")
LEDGER = os.path.join(HERE, "ledger.json")

US = "018bab1d-60e8-27a7-3757-6b11fd7e747c"
JP = "018bab1d-602c-3952-cc71-7573a687fe34"
SG = "018bab1d-72ce-3373-16b8-99bb0c4a4fea"

def req(path, body=None, key=None, method="POST"):
    # curl transport: this VM's proxy truncates large chunked urllib reads
    args = ["curl", "-s", "-m", "60", "-X", "POST" if body is not None else "GET",
            BASE + path, "-H", "Content-Type: application/json"]
    if key:
        args += ["-H", "Authorization: Bearer " + key]
    if body is not None:
        args += ["-d", "@-"]
    p = subprocess.run(args, input=json.dumps(body) if body is not None else None,
                       capture_output=True, text=True)
    try:
        return json.loads(p.stdout or "{}")
    except Exception:
        return {"_error": "bad_json", "_body": p.stdout[:500], "_stderr": p.stderr[:200]}

def load_key():
    return open(KEYF).read().strip()

def save_key(k):
    fd = os.open(KEYF, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    os.write(fd, k.encode()); os.close(fd)

def exchange(auth_code):
    out = req("/auth/code-login", {"auth_code": auth_code})
    jwt = out.get("by_jwt") or out.get("jwt") or ""
    if not jwt:
        print("code-login failed:", json.dumps(out)[:400]); sys.exit(1)
    kout = req("/account/api-key", {"name": "amani-agent"}, key=jwt)
    # find the urn_ key wherever it sits
    def find(o):
        if isinstance(o, str) and o.startswith("urn_"): return o
        if isinstance(o, dict):
            for v in o.values():
                f = find(v)
                if f: return f
        if isinstance(o, list):
            for v in o:
                f = find(v)
                if f: return f
        return None
    key = find(kout)
    if not key:
        print("api-key failed, response keys:", json.dumps(kout)[:400]); sys.exit(1)
    save_key(key)
    print("API key obtained and saved locally (not printed). Ready to draw.")

def ledger_add(entry):
    led = json.load(open(LEDGER)) if os.path.exists(LEDGER) else []
    led.append(entry); json.dump(led, open(LEDGER, "w"), ensure_ascii=False, indent=1)

def draw(location_id=None, client_id=None):
    loc = {"client_id": client_id} if client_id else {"location_id": location_id}
    body = {"proxy_config": {"initial_device_state": {"location": {"connect_location_id": loc}}}}
    out = req("/network/auth-client", body, key=load_key())
    print(json.dumps(out)[:1200])
    return out

def test_exit(proxy_url_hostport, token):
    ips = []
    env = {k: v for k, v in os.environ.items() if k.lower() not in ("http_proxy", "https_proxy", "all_proxy")}
    for _ in range(3):
        p = subprocess.run(["curl", "-s", "-m", "20", "--proxy", "http://" + proxy_url_hostport,
                            "--proxy-user", token + ":", "https://api.ipify.org"],
                           capture_output=True, text=True, env=env)
        ips.append(p.stdout.strip() or "FAIL")
    return ips

def ipinfo(ip):
    with urllib.request.urlopen(f"http://ip-api.com/json/{ip}?fields=isp,org,as,hosting,proxy,country,regionName,city", timeout=20) as r:
        return json.loads(r.read().decode())

def delete(client_id):
    out = req("/network/remove-client", {"client_id": client_id}, key=load_key())
    print("delete:", json.dumps(out)[:300])

def find_providers(location_id, count=200, exclude=None):
    body = {"specs": [{"location_id": location_id}], "count": count}
    if exclude: body["exclude_client_ids"] = exclude
    out = req("/network/find-providers2", body, key=load_key())
    print(json.dumps(out)[:3000])
    return out

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "exchange": exchange(sys.argv[2])
    elif cmd == "draw": draw(location_id=sys.argv[2] if len(sys.argv) > 2 else US)
    elif cmd == "pin": draw(client_id=sys.argv[2])
    elif cmd == "test": print(test_exit(sys.argv[2], sys.argv[3]))
    elif cmd == "info": print(ipinfo(sys.argv[2]))
    elif cmd == "delete": delete(sys.argv[2])
    elif cmd == "find": find_providers(sys.argv[2] if len(sys.argv) > 2 else US)
    else: print("unknown cmd")
