# URnetwork 免费住宅代理节点获取 · AI 完整提示词与功能手册

> 用途：把这份文档交给任何一个 AI（整段复制，或给出本仓库链接让它读），它就能独立完成「从 URnetwork 免费层抽取、实测、筛选并钉住一条干净住宅出口」的全部工作。
> 本文档不含任何真实账号、密钥、token 或出口 IP。文中所有参数均为 2026-12-07 的实测结论，接口若有变化以实测为准。

---

## 第一部分：提示词正文（复制这一段给 AI）

```
你是一个能操作命令行和浏览器的 AI 助手。现在交给你一项任务：通过 URnetwork（官网 ur.io，API 域名 api.bringyour.com）的官方接口，为我获取「干净的住宅代理出口」，并持续抽取直到达标为止。完整操作手册在本文档第二部分，动手前先通读，尤其是达标标准、测试方法和已知坑。


一条线只有同时满足以下全部条件才算达标：
1. 经代理实测出口，连测 3 次 IP 完全相同（稳定不轮换）。
2. 出口运营商是真实住宅/移动品牌（美国 AT&T、T-Mobile、Comcast、Spectrum、Verizon、Cox 等；英国 Three、EE 等；日本 NURO、SoftBank 等本地家宽）。机房、云厂商、代理网络、hosting 标记为 true 的，一律淘汰。
3. Scamalytics 欺诈分（Fraud Score）≤ 10，且 VPN / Tor / Server / Public Proxy / Web Proxy 标记全为 No，黑名单全 No。
4. Ping0（ping0.cc）交叉验证：IP 类型为「家庭宽带 IP」，风控值低（≤20%，越低越好），共享人数在 1–10 档（标为「极好」）。
5. 任一检查查不到或没查成，只能记「未查/未验」，绝不能记成「安全」或「达标」。没有全项达标者时，把最接近的候选和它们的取舍列给我，由我决定，不许自行降低标准交差。


- 一个账号一个槽位地循环：钉住一个候选提供商 → 实测出口 → 三查判定 → 不达标就删掉换下一个，直到该账号达标，再处理下一个账号。
- 每个候选都记账：提供商 client_id、代理 client_id、出口 IP、运营商/ASN、欺诈分、Ping0 结果、结论与淘汰原因。
- 换钉（repin）必须先删除当前代理才能建新的，旧线删了无法恢复。删掉一条「差一项」的近失线之前，必须先提醒我并得到确认。
- 只用免费层：不绑卡、不开 Pro、不买任何东西。遇到收费步骤停下来问我。
- API Key 和代理 token 是凭据：只存本地文件（权限 600），不发到聊天里、不写进任何公开文档或仓库。


- 每条达标线给出：出口 IP、城市、运营商/ASN、欺诈分、Ping0（风控值/共享人数/IP 类型）、HTTP 与 HTTPS 两个代理地址（用接口原样返回的 https_proxy_url，不要自己拼协议和端口）。
- 另附一个 TXT 导入文件：一行一个 http://令牌@主机:端口（UR 的代理用户名是令牌、密码为空）。
- 交付时必须说明：钉住的是提供商设备，不是独享静态 IP，对方重启或下线出口会变；所有评分都是检测时点的结果。
```

---

## 第二部分：完整功能手册（AI 执行参考）

### 1. 这是什么

URnetwork（BringYour）是一个 P2P 住宅代理网络：出口 IP 由全球普通用户贡献的家庭宽带/移动网络提供。免费层经实测的真实参数（与官方宣传有出入，以实测为准）：

| 项目 | 实测值 |
|---|---|
| 同时持有的代理数 | **1 个/账号**（建第 2 个返回 `client_limit_exceeded`；多条线要多开账号，一号一线） |
| 流量 | 约 30 GB/天/账号 |
| 新建速率 | 最多约 5 个/分钟 |
| 回收 | 约 30 天不用的代理可能被回收 |
| 钉住某个提供商 | 免费可用，不需要 Pro |
| 速度 | 家宽出口约 0.5–3 Mbps，只适合注册/登录/验证类用途 |

每个代理由三部分组成：入口主机（如 `by-us-fmt-5-edge-1.bringyour.com`）、端口（71xx）、`auth_token`（一长串字符，既是代理用户名，密码为空）。

### 2. 拿长期 API Key（每个账号做一次）

1. 用户在浏览器登录 ur.io，打开 `https://ur.io/app/account/settings` 生成授权码（auth code）。
- 授权码一次性、约 5 分钟过期，必须最后一步才生成、生成后立刻使用。
- **坑**：设置页列表视图只显示截断的前约 100 字符，必须读输入框里的完整值（以 `=` 结尾，约 500 字符），抄截断版会报 `Invalid auth code`。
2. 授权码换 JWT：
`POST https://api.bringyour.com/auth/code-login`，body `{"auth_code": "<授权码>"}`，返回里的 `by_jwt`。
3. JWT 换长期 Key：
`POST https://api.bringyour.com/account/api-key`，header `Authorization: Bearer <JWT>`，body `{"name": "my-agent"}`，返回里 `urn_` 开头的那串就是长期 API Key。
4. Key 存本地文件、权限 600。之后所有接口都带 header `Authorization: Bearer <API_KEY>`。

### 3. API 参考（全部实测可用）

基础地址 `https://api.bringyour.com`，JSON 请求/响应。

| 接口 | 方法 | 用途 |
|---|---|---|
| `/auth/code-login` | POST | 授权码换 JWT，body `{"auth_code":...}` |
| `/account/api-key` | POST | JWT 换长期 Key，body `{"name":...}` |
| `/network/provider-locations` | GET | 各国位置 ID 与提供商数量（无需 Key） |
| `/network/proxies` | GET | 查看当前账号持有的代理列表 |
| `/network/auth-client` | POST | 建代理（平抽或钉住，见下） |
| `/network/remove-client` | POST | 删代理，body `{"client_id":...}` |
| `/network/find-providers2` | POST | 枚举某国的提供商（钉住用） |

常用位置 ID（拉 `/network/provider-locations` 可核对，池子大小会变）：

| 国家 | location_id | 池子规模（2026-12-07） |
|---|---|---|
| 美国 | `018bab1d-60e8-27a7-3757-6b11fd7e747c` | 约 24,000–50,000（各口径不一，反正最大） |
| 日本 | `018bab1d-602c-3952-cc71-7573a687fe34` | 仅 18 个 |
| 英国 | `018bab1d-6148-7905-b87f-0f9a95d31cac` | 约 221 |
| 新加坡 | `018bab1d-72ce-3373-16b8-99bb0c4a4fea` | 约 49，几乎全机房，不推荐 |

**建代理（平抽，按国家随机分配）**：

```json
POST /network/auth-client
{"proxy_config": {"initial_device_state": {"location": {"connect_location_id": {"location_id": "<位置ID>"}}}}}
```

**建代理（钉住某个提供商）**：把 `location_id` 换成提供商的 `client_id`：

```json
POST /network/auth-client
{"proxy_config": {"initial_device_state": {"location": {"connect_location_id": {"client_id": "<提供商client_id>"}}}}}
```

返回结构：顶层有 `client_id`（这条代理的 ID，删除时用），代理详情在嵌套的 `proxy_config_result` 里，含 `http_proxy_url`、`https_proxy_url`、`proxy_host`、`http_proxy_port`、`https_proxy_port`、`auth_token`。注意返回的 `http_proxy_url` 不带 token，使用时要拼成 `http://<auth_token>@<host>:<port>`；`https_proxy_url` 是把 token 编进子域名的形式（如 `https://<token小写>.<host>:<port+1>`），交付时原样使用接口返回值。

**枚举提供商（钉住的前置步骤）**：

```json
POST /network/find-providers2
{"specs": [{"location_id": "<位置ID>"}], "count": 200}
```

- 请求体必须是这个 `specs` 数组形状，写错形状返回空列表（先查形状，不要怀疑账号）。
- 翻页：把已拿到的全部 `client_id` 放进请求体的 `exclude_client_ids` 数组再请求，就能拿下一批（单次 count 上限约 200–300；美国池实测可翻到 3,600+ 个）。
- 返回字段：每个提供商有 `client_id`、`tier`（等级，越小越优）、`estimated_bytes_per_second`（预估带宽）、`location`（country/region/city）。
- **提供商的城市/tier 元数据不可信**：标着小镇的提供商，出口经常落在外州的机房或代理网上；不同州的提供商甚至会共用同一个代理网出口。一切以实测出口为准。

**挑候选的规则**：
- 先按城市聚类计数：同一城市在池里出现很多次的（纽约、Fremont、Richardson 等）是设备农场/机房重灾区；**优先抽「散户」——全池只出现 1–3 次的小城市提供商**。
- 排序：tier 小优先 → 目标运营商覆盖地区优先（想要 AT&T 就优先德州、加州、佛州、伊利诺伊等 AT&T 覆盖州）→ 带宽大优先。

**删除代理**：`POST /network/remove-client`，body `{"client_id": "<代理的client_id>"}`。免费层只有 1 个槽位，建新代理前必须先删旧的，删后等约 2 秒再建。

### 4. 测出口：最容易翻车的一步

代理建好只是入口，真实出口 IP 必须经代理请求外部服务才能测到：

```bash
curl -s -m 20 --proxy "http://<host>:<port>" --proxy-user "<auth_token>:" https://api.ipify.org
```

（token 后面的冒号不能省，密码为空。）连测 3 次：全同 = 稳定；不同 = 轮换淘汰；全失败 = 提供商不在线，淘汰。

**致命陷阱（实测栽过，整批结论作废）**：如果你的运行环境本身就在代理/VPN 后面，不要用「链式代理」（先走你自己的代理、再走 UR 代理）测出口——某些环境里链式请求会静默绕过 UR 代理，你测到的其实是自己环境的出口 IP，而且看起来还很像真住宅 IP。**任何测法上线前必须做对照实验：把 token 改成乱写的假 token 再测一次——假 token 必须失败；如果假 token 还能测出 IP，这个测法测的根本不是 UR 出口，全部结果作废。**

可靠的测法（任选其一）：
- 在用户本人的设备/指纹浏览器里挂上代理访问 ipify 类页面，人或截图回报 IP。
- 用一个与你自身网络无关的外部执行环境测，例如 GitHub Actions：建一个小号 + 私有仓库，放一个 workflow，输入 `proxy_url`，用 curl 经代理请求 ipify 3 次并输出日志。先跑一次错误 token 的对照组确认测法有效，再正式用。

### 5. 三查判定（顺序执行，任一硬项不过即淘汰）

**第一查 · ip-api（运营商粗筛，免费无 Key）**：

```bash
curl -s "http://ip-api.com/json/<出口IP>?fields=isp,org,as,hosting,proxy,country,regionName,city,reverse"
```

`hosting=true` 或 `proxy=true` → 淘汰。运营商是云厂商/托管商（Oracle、AWS、DigitalOcean、RackNerd/ColoCrossing、HostPapa、Hydra、Zouter 等）→ 淘汰。反查域名（reverse）带家宽特征是强正面信号：AT&T 的 `*.lightspeed.*.sbcglobal.net`、Comcast 的 `c-*.hsd1.*.comcast.net`、Spectrum 的 `*.res.spectrum.com`、Verizon 的 `pool-*.fios.verizon.net`。

**第二查 · Scamalytics（欺诈分）**：目标页 `https://scamalytics.com/ip/<出口IP>`，看 Fraud Score 和标记（VPN/Tor/Server/Public Proxy/Web Proxy/Residential Proxy）。注意：普通 curl/UA 经常抓到空壳或被拦，用带浏览器 TLS 指纹模拟的抓取工具（如 Scrapling 的 Fetcher、curl-impersonate）抓页面文本再提取 `Fraud Score: N`。欺诈分 >10 淘汰；标记里任一为 Yes 原则上淘汰（Residential Proxy 标记单独为 Yes 且分数极低时，记录下来交用户裁量，不要自行放行）。

**第三查 · Ping0（风控与共享人数）**：`https://ping0.cc/ip/<出口IP>` 是 JS 渲染页，且有 Cloudflare Turnstile + 阿里云验证码双层盾，**从机房 IP 直接访问永远过不了盾**（这不是工具问题，是出口信誉问题）。正确姿势：让浏览器经一条「已验过的住宅出口」出去再访问（例如本地起一个无认证 CONNECT 中转：浏览器 → 本地中转 → 你的出口代理 → 已验住宅 UR 代理 → 目标站），页面会直接打开。看三项：IP 类型（须为家庭宽带 IP）、风控值（越低越好）、共享人数（须 1–10 档）。

### 6. 已知坏网络名单（见了直接淘汰，省时间）

这些是实测反复出现的机房/代理网络，出口 IP 换来换去但 ASN 不变：

| 网络 | ASN | 特征 |
|---|---|---|
| GoCodeIT | AS835 | 出口常在 23.246.184.0/24，欺诈 64，Web Proxy 标记 Yes |
| Compatible Network | AS402410 | 出口常在 143.203.107.0/24，proxy=true |
| Zouter | AS205548 | 日本池重灾区，出口 216.23.0.0/16 一带，proxy=true |
| RackNerd / ColoCrossing（HostPapa 名义） | AS36352 | hosting=true，反查带 colocrossing.com |
| Hydra Communications | AS58325 | 东京出口，欺诈 51 |
| Oracle Cloud | AS31898 | hosting=true |
| Bocchi Network / Burstx Telecom | AS218613 | 小众电信名义，Ping0 实测类型为 IDC 机房 IP |
| OVH / Caliber Node | — | 机房 |
| Sparklight / Cable One | AS11492 | 真有线运营商，但其号段被代理业务用烧了（实测欺诈 64、proxy=true），按段淘汰 |

### 7. 实测规律（帮你少走弯路）

- **逐个 IP 差异极大**：同一运营商（AT&T）不同 IP，Ping0 共享人数从 1–10 到 10000+ 都有，欺诈分从 6 到 71 都有。不能按运营商一刀切，只能逐个实测。
- **固定家宽的欺诈分普遍卡在 12–18**：实测 Cox 12、Spectrum 12、Comcast 16/18、Verizon Fios 16/16——很多是号段级评分，同一运营商连败两次同分就换方向。
- **移动网络出口命中率最高**：两条最快达标的线分别是 T-Mobile（美国）和 Three（英国）移动出口；移动 CGNAT 段在各数据库里反而干净。
- **日本池极小且质量差**：全池 18 个提供商实测无一达标（NURO 是真家宽但 Ping0 共享 10000+；其余或不在线或是 Zouter/Oracle 机房）。想要日本线要有长期磨的心理准备，或直接放弃换美国池。
- **美国池极大**：可枚举 3600+ 提供商，散户候选 100+，弹药充足，磨下去总能出。
- **达标率参考**：按完整标准，约每 8–10 个认真候选出 1 条达标线；一个账号磨 3–8 轮是常态。
...[truncated 6150 chars]
### 8. 技巧清单（实测沉淀，新 AI 重点看这一节）

1. **对照实验定生死**：任何新的测出口方法，先用错误 token 测一遍。错误凭据还能测出 IP = 方法在测别的东西，全部结论作废。这是整套流程可信度的根基。
2. **同段跳过**：一个 /24 段里已有一条被判死的（机房/代理网/高欺诈），同段其他 IP 大概率同命，见了直接跳过，省一轮测试。典型：GoCodeIT 的 23.246.184.0/24、Zouter 的 216.23.0.0/16 一带。
3. **段级分识别**：同一运营商连着两条都是同一个欺诈分（如 Fios 连续 16），说明 Scamalytics 给的是号段分，继续抽同运营商同地区意义不大，换运营商或换地区。
4. **散户优先**：枚举结果先按城市聚类，设备扎堆的城市是农场/机房重灾区，优先抽全池只出现 1–3 次的散户城市。
5. **候选排序**：tier 小 → 目标运营商覆盖地区 → 带宽大。这个顺序决定先试谁，命中率差别很大。
6. **移动出口值得多试**：最快达标的线来自移动网络（T-Mobile、Three）。抽到移动号段（如 172.56/172.58、100.32.0.0/10 的 CGNAT 段）优先完整走完三查，别在粗筛阶段丢掉。
7. **时段技巧**：挑目标国家当地深夜抽。教程作者实测：美国池白天 148 抽 0 干净，当地凌晨 27 抽出 1 个。提供商设备在深夜更可能在线且空闲。
8. **近失线保护**：只差一项的线是资产。换钉 = 先删后建，删了回不来。动它之前先问用户，这是流程里唯一需要停下来确认的删除。
9. **Ping0 中转链**：查 Ping0 不要从机房 IP 硬闯（Turnstile 拦死）。用一条已验住宅线做上游中转，浏览器经它出去，页面直接打开。链路慢（单次 20 秒级）是正常的，第一下超时先重试再下结论。
10. **Scamalytics 别用普通爬虫**：普通 UA 抓到的是空壳。用带 TLS 指纹模拟的抓取方式，抓不到就老实记「未查」。
11. **账本驱动**：候选、结论、淘汰原因全部落盘成账本再往下走。抽到第 20 个还靠脑子记，必然重复测、重复踩坑。
12. **多账号并行**：免费层一号一线，多条线的需求 = 多个账号并行推进，互不影响；每个账号的 Key 分开存、分开记账。
13. **复测节奏**：钉住后立刻测 3 次 + 隔 10 分钟再测 3 次，两次一致才算钉牢；长期使用每周复测一次，出口变了就按账本顺序重钉下一个候选。

### 9. 交付格式

每条达标线在报告里写清：

- 出口 IP、城市/州、运营商与 ASN
- Scamalytics 欺诈分与标记结果
- Ping0：风控值、共享人数、IP 类型
- HTTP 地址：`http://<auth_token>@<host>:<http_port>`
- HTTPS 地址：接口原样返回的 `https_proxy_url`（token 在子域名里、端口通常为 HTTP 端口 +1，不要自己改写）

TXT 导入文件：纯文本，一行一个 HTTP 地址（`http://令牌@主机:端口`），客户端导入时类型选 HTTP、用户名 = 令牌、**密码留空**。若用户的客户端不认 URL 形式，再改成 `主机:端口:用户名:密码` 冒号格式（密码位留空）。

客户端配置注意：71xx 端口是明文 HTTP，FlClash/Mihomo 的 YAML 里必须写 `tls: false`，写 true 会直接连不上。

### 10. 红线与故障排查

红线：
- 任何收费、绑卡、开 Pro、买 VPS 的步骤，先停下来问用户。
- API Key、auth_token 不进聊天、不进公开仓库、不进截图。
- 不借用/共用别人的账号和 Key。
- 查不到就写「未查」，不许把「没查到问题」写成「安全」。

常见故障：

| 现象 | 原因与处理 |
|---|---|
| `Invalid auth code` | 授权码过期（约 5 分钟）或抄了截断版；回设置页重新生成，读输入框完整值，立刻用 |
| `client_limit_exceeded` | 免费层已有 1 个代理；先删旧的再建 |
| find-providers2 返回空 | 请求体形状错了；必须是 `specs` 数组形状 |
| 代理连测全超时 | 提供商不在线；淘汰换下一个（约 1/4 的候选如此） |
| 客户端导入后某条超时、另一条正常 | 多半是那条的密码栏被填了东西（必须留空），或本地网络到那个 edge 节点不通；先查密码栏，再换入口重试，不要急着判线死——从外部复测确认再说 |
| 出口 IP 与之前不同 | 提供商重启/换 IP 或已下线；按账本重钉下一个候选 |
| Ping0 打不开/一直验证 | 你的出口是机房 IP；换住宅出口中转（见技巧 9） |

### 附录：2026-12-07 实测战绩（供校准预期，不含任何凭据）

5 个账号全部拿到全项达标线，共抽测 17 轮、33 个候选：

| 账号线 | 运营商 | 欺诈分 | Ping0 风控 | 共享 |
|---|---|---|---|---|
| 线 1 | T-Mobile（美国移动） | 8 | 3% | 1–10 |
| 线 2 | AT&T（休斯顿） | 6 | 1% | 1–10 |
| 线 3 | AT&T（奥斯汀） | 9 | 10% | 1–10 |
| 线 4 | Three（英国移动） | 7 | 10% | 1–10 |
| 线 5 | Spectrum（洛杉矶） | 8 | 5% | 1–10 |

配套文件：`SKILL.md` 是逐步操作版全流程（含客户端配置与订阅制作），`ur.py` 是可直接运行的抽测流水线脚本（授权码换 Key → 平抽 → 粗筛 → 删 → 枚举 → 钉住），`METHOD.md` 是方法要点与历史修正记录。三份文件与本文档同仓库，配合使用。
