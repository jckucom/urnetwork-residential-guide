# URnetwork — correct method (2026-12-07, from auauo_0 X article 2128907409477550080)

Supersedes the earlier main-chat route. Corrections to what Ty was told earlier:
- Free tier is 5 proxy slots + 30GB/day, NOT 1 slot.
- Residential does NOT require Pro. Pinning a provider is free (see below).
- The earlier *.bringyour.com HTTPS hosted proxies (token in hostname, no user/pass) are not this method.

Pipeline (ur.py in this folder):
1. Auth code (one-time, 5 min) -> POST /auth/code-login -> by_jwt
2. POST /account/api-key (Bearer JWT, {"name":"amani-agent"}) -> urn_ long-term API Key. Save locally in .key (600), never in chat/memory.
3. Draw: POST /network/auth-client with location_id -> client_id, http proxy host:port, auth_token (=username, password empty, HTTP, tls:false)
4. Screen each: test exit 3x via api.ipify.org (rotating/dead = delete), ip-api ISP/hosting (datacenter/cloud ISP = delete), Scamalytics fraud <=10, residential ISP (AT&T/Comcast/Spectrum/Verizon/Cox...), hostname residential pattern.
5. Delete bad: POST /network/remove-client {"client_id": ...}
6. Pin (core): POST /network/find-providers2 {"specs":[{"location_id":...}],"count":200} -> pick tier small, target-ISP states, high bps -> rebuild auth-client with connect_location_id {"client_id": provider} -> retest 3x now + 3x after 10 min, same IP = pinned.
7. Deliver: http://TOKEN@HOST:PORT (FlClash yaml tls:false / fingerprint browser HTTP + username token, password empty)

Live pool check 2026-12-07 15:01 CST: US 24,057 providers, JP 14, SG 49 (article: SG almost all datacenter, not recommended), HK 116, GB 221.
Timing: draw US at US deep night for best hit rate (article: daytime 148 draws 0 clean; deep night 27 draws 1 clean).
Status: script ready, waiting for ONE fresh auth code from Ty to mint the long-term key. After that, no more codes needed.

## Update 2026-12-07 15:46 (5 accounts, tutuMochi prompt adopted at Ty's direction)
- 5 accounts' long-term keys saved locally: N accounts (names omitted) (.key, .key-acct2..5, chmod 600). Free limit is really 1 active proxy per account (server client_limit_exceeded).
- VM-side exit testing is IMPOSSIBLE and worse, deceptive: direct TCP blocked (other_tcp Deny), and --preproxy chaining silently bypasses the UR proxy (control test: wrong token AND wrong port still returned the egress WARP IP 104.29.x). All campaign ROTATING verdicts were the VM's own WARP egress — VOID. Real verification = Ty tests in his fingerprint browser and reports the exit IP; Amani then runs ip-api + Scamalytics (curl) + Ping0 (live browser only, JS-rendered; text fetch fails).
- Provider-location/tier alone does NOT screen out datacenters: clusters in 600 US providers = NY 305, Fremont 60, Richardson 28, Cedar Knolls 23, Atlanta 19 — farm cities. New rule: prefer scattered providers (city cluster <=3); shortlist in candidates-scattered.json (top: San Diego tier2 singleton, Sandy TX tier2 singleton).
- From tutuMochi post (Ty directed adoption): add Ping0 cross-check (risk score + shared-user estimate, prefer 1-10 users, low risk); deliver the interface-returned https_proxy_url as-is; never silently lower the pass standard — if no candidate fully passes, present tradeoffs for Ty's decision; creation rate limit 5/min; unused proxies may be recycled after ~30 days.
