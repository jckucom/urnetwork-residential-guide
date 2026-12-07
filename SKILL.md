---
name: urnetwork-residential
description: Use URnetwork's free tier to draw, test, filter and pin a clean residential exit (AT&T, T-Mobile, Comcast, etc.) via its official API. Covers registering, getting a long-term API key, drawing proxies, testing exits, checking ISP and fraud score, pinning to a specific provider, and building FlClash / v2rayN / Shadowrocket configs. Use when the user wants a free residential IP for registration, login or verification, or asks how URnetwork's free tier works.
---

# URnetwork 免费住宅 IP「抽卡」全流程

## 这是什么

URnetwork（官网 `ur.io`，也叫 BringYour）是一个 P2P 住宅代理网络：出口 IP 是全球普通用户用自己家的宽带贡献出来的，所以你能「借」到真实的家庭宽带 IP。

免费版（UR Free）权益（按官方与教程说法）：最多同时持有 5 个代理、每天 30GB 流量、永久免费、不用绑卡。

> **实测修正（2026-12-06）**：免费档实际同时只能持有 **1 个代理**。建第 2 个时接口返回 `client_limit_exceeded`（"Your plan's limit of 1 active proxy is reached"）。所以下面的流程要一个一个抽：抽 1 个 → 测 → 删 → 再抽。不要按教程原文一次建 3~4 个。

你抽到的每个代理长这样：一个地址（形如 `http://fireside.bringyour.com:7142`）+ 一个用户名（叫 `auth_token`，一长串字符）。把它填进代理软件，就能从这个家庭宽带 IP 出去上网。

**这东西有什么用**：注册账号、登录、过验证码这类「看 IP 干不干净」的关键动作，家宽 IP 通过率远高于机房 IP。

**这东西不能干什么（先有心理准备，免得白忙）**：

- **慢**：家宽出口速度天花板约 3 Mbps，只够注册/登录/验证，刷视频看网页别用它。
- **会轮换**：免费抽到的出口 IP，过一阵可能自己换掉（实测最快约 30 分钟）。解决办法在第 11 步「钉住」，那是本攻略的核心。
- **大部分是垃圾**：池子里机房 IP 占绝大多数，抽 10 个可能 9 个不能用。「抽卡」就是反复抽、反复淘汰，直到撞上一个干净的。

**全程你只需要三样东西**：浏览器、记事本、命令行工具（Windows 自带 `curl.exe`，macOS/Linux 自带 `curl`，不用安装）。

## 第 0 步：先搞清你在干什么（3 分钟，必看）

见上文。记住三点：免费、慢、会轮换。目标是抽到一个干净的家宽出口，再把它钉住。

## 第 1 步：准备工作（10 分钟）

- **网络**：打开浏览器访问 `https://ur.io`。能打开 → 继续。打不开 → 先挂上你平时用的梯子再打开。本攻略全程（注册、调接口、测出口）都可以在挂梯子状态下进行，不影响结果（原因第 6 步会讲）。
- **邮箱**：准备一个你能正常收邮件的邮箱（注册验证要用）。
- **建一个记账本**：在桌面新建一个文本文档，命名 `UR抽卡账本.txt`。后面每抽一个代理就记一行，格式先写好表头：

```
编号 | 端点地址 | 用户名(token) | 第1次出口IP | 第2次 | 第3次 | 运营商 | 欺诈分 | 结论(留/删)
```

不记账的人抽到第 20 个就全乱了，这是实测教训。

- **认识命令行**：后面要复制粘贴几条命令。Windows：按 `Win + R` → 输入 `cmd` → 回车，弹出一个黑窗口。macOS/Linux：打开终端即可。本攻略所有命令都在命令行里粘贴执行：复制命令 → 粘贴 → 回车。命令里的 `curl` 是系统自带的联网小工具，不用安装（Windows 下写作 `curl.exe`，其余系统写作 `curl`）。

## 第 2 步：注册账号（5 分钟）

浏览器打开 `https://ur.io`，点页面上的注册按钮（Sign up / Get started）。

用邮箱注册：填邮箱、设密码、提交。去邮箱收验证邮件，点邮件里的验证链接。回到 `ur.io` 登录。登录成功、能看到控制台（Dashboard）页面 = 注册完成。

什么都不用再开通：新账号默认就是免费层（UR Free），不用绑卡、不用点任何付费升级。看到任何收费页面直接关掉，全部用不上。

## 第 3 步：拿「长期 API Key」（全程最关键，分 4 小步）

后面所有操作（抽代理、删代理、钉住）都通过「接口」完成，而调用接口需要一把钥匙，叫 API Key。控制台里没有直接创建 Key 的按钮，必须走下面这条官方授权码流程，一次搞定，永久有效。

### 3.1 生成授权码（只能你本人做）

保持登录状态，在浏览器打开：`https://ur.io/app/account/settings`

在设置页找到生成授权码（auth code）的入口，点击生成。

⚠️ **授权码一次性、5 分钟就过期。所以这一步必须放到最后做**：先把 3.2 的命令准备好（复制到记事本里、只差填码），再回来点生成。生成后立刻复制，马上进行 3.2。

⚠️ **大坑（实测）**：设置页上授权码有两种显示——列表视图里只显示被截断的前约 100 个字符，**不要抄那个**，抄了去换会报 `Invalid auth code`。要读授权码输入框里的**完整值**（以 `=` 结尾，约 500 字符），逐字核对后再用。

如果后面提示 `Invalid auth code`，99% 是码过期了或抄错了：回设置页重新生成一个，立刻再试即可，不是账号出问题。

### 3.2 用授权码换 JWT

在桌面新建文本文档，粘贴下面内容，把 `<刚才的授权码>` 换成你刚复制的码，保存为 `code.json`（保存时注意：记事本默认存成 `code.json.txt` 是错的——保存对话框里「保存类型」选「所有文件」，文件名写 `code.json`）：

```json
{"auth_code": "<刚才的授权码>"}
```

打开命令行黑窗口，先进入桌面文件夹（路径按你自己的用户名改）：

```bash
cd C:\Users\你的用户名\Desktop
```

粘贴执行这条命令：

```bash
curl.exe -s -X POST https://api.bringyour.com/auth/code-login -H "Content-Type: application/json" -d @code.json
```

回车后会返回一串内容，里面有 `"by_jwt": "一长串字符"`。把引号里那一长串完整复制下来，存进账本文件顶部，标注「JWT（临时，只用一次）」。

报错或返回空 → 先查授权码是不是过期（回 3.1 重新生成再试），再查 `code.json` 文件名是不是多了 `.txt`。

### 3.3 用 JWT 换长期 API Key

再建一个文件 `key.json`（同样注意别多 `.txt`），内容如下，名字随便起（比如就叫 `my-agent`）：

```json
{"name": "my-agent"}
```

命令行执行（把 `<JWT>` 换成 3.2 拿到的那串）：

```bash
curl.exe -s -X POST https://api.bringyour.com/account/api-key -H "Content-Type: application/json" -H "Authorization: Bearer <JWT>" -d @key.json
```

返回内容里有 `urn_` 开头的一长串，就是你的长期 API Key。

立刻把它存进账本文件顶部，标注「API Key（长期，保密）」。后面每条命令里的 `<你的API_KEY>` 都指它。

**安全须知**：这把 Key 等于你账号的操作权，谁拿到都能操作你的代理。只存自己电脑，不发给任何人、不截图外传。JWT 用完就没用了，不用管。

从这一步起，后面所有命令都带同一个请求头：`-H "Authorization: Bearer <你的API_KEY>"`，照抄即可。

## 第 4 步：拿「位置 ID」（3 分钟）

抽哪个国家的代理，要用那个国家的「位置 ID」。先拉一次完整名单：

命令行执行（这条不用 Key）：

```bash
curl.exe -s https://api.bringyour.com/network/provider-locations
```

返回一大坨内容，里面每个国家有一项，记下你要的国家的 `location_id` 和 `provider_count`（池子里有多少个节点）。

实测常用值（建议自己拉一遍核对，池子大小会变）：

| 国家 | location_id | 池子大小 | 说明 |
|---|---|---|---|
| 美国 | `018bab1d-60e8-27a7-3757-6b11fd7e747c` | 约 35,000（2026-12-06 实测约 49,927） | 池子最大，但机房占比极高 |
| 日本 | `018bab1d-602c-3952-cc71-7573a687fe34` | 约 10~16（2026-12-06 实测 5） | 池子极小，但出过极品干净家宽 |
| 新加坡 | `018bab1d-72ce-3373-16b8-99bb0c4a4fea` | 约 149 | 实测几乎全是机房，不推荐 |
| 香港 | `018bab1d-7f43-4aa4-662e-fc393d0546a6` | 约 161 | — |
| 台湾 | `018bab1d-5794-57ff-bc30-f35d2b9b5df3` | 约 27 | — |

**选国原则**：池子大小决定你抽的次数，干净程度只看抽到的单个 IP。新手建议从美国开始练手（池子大、抽得快、容易理解流程），或直接冲日本（池子小但命中率高）。

## 第 5 步：平抽——建你的第一批代理（10 分钟）

「平抽」= 让系统随机分配出口给你。一次建 1 个，我们一批建 3~4 个（上限 5 个，要留空位周转）。

> **实测修正**：免费档实测同时只能持有 1 个代理，建第 2 个就报 `client_limit_exceeded`。所以实际操作是一个一个抽：建 1 个 → 测完 → 删掉不合格的 → 再建下一个。

建文件 `draw.json`，内容如下（把 `<位置ID>` 换成第 4 步你选的国家）：

```json
{"proxy_config": {"initial_device_state": {"location": {"connect_location_id": {"location_id": "<位置ID>"}}}}}
```

命令行执行：

```bash
curl.exe -s -X POST https://api.bringyour.com/network/auth-client -H "Content-Type: application/json" -H "Authorization: Bearer <你的API_KEY>" -d @draw.json
```

返回内容里必须抄下三样，记进账本（编上号，比如第 1 个叫「抽-1」）：

- `client_id`：这个代理的身份证，后面删它、认它全靠它。
- `http_proxy_url`（或 `proxy_host` + `http_proxy_port` 拼起来）：代理地址，形如 `fireside.bringyour.com:7142`。
- `auth_token`：这个代理的用户名。

> **实测修正**：返回的 JSON 里这三样不在顶层，而在 `proxy_config_result` 这个对象里面（顶层只有 `by_client_jwt`、`client_id`、`proxy_config_result`）。`proxy_config_result` 里有 `http_proxy_url`、`https_proxy_url`、`proxy_host`、`http_proxy_port`、`auth_token` 等。

提示 `超过上限/5 个` 之类的错误 = 账上满了，先测完删掉不合格的再继续抽。

## 第 6 步：测出口——每个代理测 3 次（每个约 1 分钟）

建好的代理只是一个入口，真正的出口 IP 要测出来才知道。

对每个代理，在命令行执行下面这条（把地址和 token 换成账本里记的）：

```bash
curl.exe -s -m 20 --proxy "http://<地址host>:<端口>" --proxy-user "<auth_token>:" https://api.ipify.org
```

例：`curl.exe -s -m 20 --proxy "http://fireside.bringyour.com:7142" --proxy-user "abc123token:" https://api.ipify.org`

注意 token 后面有个冒号 `:`，冒号后面是密码位——密码留空，但冒号必须有。

返回的一串数字就是这次的出口 IP，记进账本对应行。

同一条命令连测 3 次（每次间隔几秒），3 个结果都记下来。

判读（先粗筛，能省很多时间）：

- 3 次 IP 全都一样 → 稳定，进第 7 步细查。
- 3 次 IP 不一样 → 轮换出口 → 直接淘汰（删，见第 8 步）。除非你抽到立刻就用，否则留着没意义。
- 3 次全都无返回/超时 → 死节点 → 淘汰。
- 中间偶尔一次失败、另两次一致 → 可以再补测 2 次，两次都一致才算稳定。

**关于梯子**：测出口时你挂不挂梯子，测出的 IP 都是 UR 代理的出口（因为请求最终是从代理出去的），梯子只影响「你能不能连上代理地址」。所以直连测不通时，就挂梯子再测，别纠结。

## 第 7 步：看运营商——淘汰机房（每个约 1 分钟）

对每个「稳定」的出口 IP，命令行执行：

```bash
curl.exe -s "http://ip-api.com/json/<出口IP>?fields=isp,org,as,hosting,proxy"
```

看返回里的 `isp`（运营商）和 `hosting`：

- `hosting` 是 `true` → 机房 → 淘汰。
- 运营商是云厂商名字（AWS、Oracle、DigitalOcean、Vultr、Linode、Akamai 等）→ 机房 → 淘汰。
- 运营商是当地家宽大牌（美国 AT&T / Comcast / Spectrum / Verizon / Cox；日本 ASAHI Net 等）→ 有戏，进第 9 步查干净度。

美国池「脸熟机房」名单（实测反复出现，见了直接删，别浪费核查次数）：GoCodeIT（IP `23.246.184.30` 和 `.33` 出现率最高）、Akamai/Linode、3xK Tech、Atlas、HostPapa、DigitalOcean。

## 第 8 步：删代理（30 秒一个）

淘汰的要马上删掉腾槽位（总共只有 5 个，实测是 1 个）。

建文件 `del.json`：

```json
{"client_id": "<要删的代理的client_id>"}
```

执行：

```bash
curl.exe -s -X POST https://api.bringyour.com/network/remove-client -H "Content-Type: application/json" -H "Authorization: Bearer <你的API_KEY>" -d @del.json
```

在账本里把这行划掉，标注删除原因（轮换/死/机房/不干净）。删完继续第 5 步抽下一批，如此循环。

## 第 9 步：查干净度——最后一关（每个约 2 分钟）

活下来的候选 IP，逐个用浏览器打开：`https://scamalytics.com/ip/<出口IP>`

合格（真家宽）要同时满足：

- 运营商是当地大牌家宽（同第 7 步）。
- 欺诈分（Fraud Score）≤ 10。
- 黑名单全 No：页面上 Firehol / IPsum / Spamhaus / X4Bnet 等各项都是 No。
- 主机名带家宽特征：如美国 AT&T 的 `*.lightspeed.*.sbcglobal.net`、Comcast 的 `c-*.hsd1.*.comcast.net`——这种一看就是居民区光纤/宽带的命名。
- 稳定复测：现在再测 3 次出口，10 分钟后又测 3 次，IP 不变。

> **命令行查分**：不用打开浏览器也可以查。`curl` 抓页面后搜 `Fraud Score: N` 即可（实测可行）：
>
> ```bash
> curl -s -m 25 -A 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36' 'https://scamalytics.com/ip/<出口IP>' | grep -oiE 'Fraud Score: [0-9]+'
> ```

**关于「Residential Proxy（住宅代理）」标记，一条重要实测修正**：

最理想是这个标记为 No，这种极品存在（实测抽到过欺诈 6 分、标记 No 的 AT&T）。

但只要在代理池里跑过的出口，几乎都会被某家池商标记成 Yes。所以 Yes 不一票否决：看它被谁标、标了多少天、分数多少——刚标几天、低分的可以接受；标了几百天、高分的坚决淘汰。判断顺序：欺诈分和运营商最重要，标记排最后看。

全部过关的，在账本里标「★合格」。但先别庆祝——平抽的合格 IP 也会轮换，必须做下一步。

## 第 10 步：抽卡节奏（决定你多久能出货）

- **时段决定命中率**：尽量挑目标国家当地的深夜抽。实测对比：美国池白天抽 148 个，0 干净；当地凌晨抽 27 个，出 1 个。日本池小，深夜 3 抽出过 1 个。
- **批量节奏**：每批 3~4 个 → 测 3 次 → 删不合格 → 再抽下一批（实测免费档 1 个槽位，改为 1 个 1 个循环）。账本记清楚，别靠脑子记。
- **心态预期**：美国出一个「标记 No 的极品」可能要抽几十上百个；出一个「能用的干净家宽」（允许标记 Yes 但低分）通常十几到几十个。日本池子只有十几个提供商，反而可能几抽就中。这是体力活，流程对了就是时间问题。

## 第 11 步（核心）：把出口「钉死」

平抽的出口会轮换，哪怕现在干净，半小时后可能就变成机房。解决办法不是开 Pro（付费功能 `unique_exit` 免费账号调了会被明确拒绝），而是把代理直接绑到某一个具体提供商（提供商 = 贡献这条家宽的那台设备/那户人家）。免费版亲测可用，这是全攻略最值钱的一步。

### 11.1 枚举提供商

建文件 `find.json`（`<位置ID>` 换成目标国家）：

```json
{"specs": [{"location_id": "<位置ID>"}], "count": 200}
```

执行：

```bash
curl.exe -s -X POST https://api.bringyour.com/network/find-providers2 -H "Content-Type: application/json" -H "Authorization: Bearer <你的API_KEY>" -d @find.json
```

返回的是提供商列表，每个有：`client_id`（提供商身份证，钉住要用）、所在城市、`tier`（等级，数字越小越优）、预估带宽 `estimated_bytes_per_second`。位置信息在 `location` 对象里：`country`、`country_code`、`region`（州/省）、`city`。

⚠️ **最大的坑**：请求体形状写错就返回空。必须是上面这个 `specs` 数组形状。返回空先查形状，不要怀疑账号。

**翻页**：一批最多 200 个。想拿更多，把已拿到的提供商 `client_id` 全部放进请求体的 `exclude_client_ids` 数组里再请求一次，就能拿下一批（实测美国翻 3 轮拿到 600 个）。

> **实测补充**：美国池第一页 200 个提供商里约 85% 在纽约州（2026-12-06 实测 170/200），AT&T 覆盖州（德州、俄克拉荷马、堪萨斯、佐治亚等）的提供商在第一页极少。**按 `location.region`（州）筛，不要只按城市名筛**；第一页没有就翻页，或者直接接受其他 AT&T 覆盖州（加州、佛州、伊利诺伊、俄亥俄等）。

**挑选顺序**（决定先试谁）：`tier` 小的优先 → 目标运营商覆盖地区优先（例：想要 AT&T，优先德州、俄克拉荷马、堪萨斯、佐治亚等 AT&T 覆盖州的提供商）→ 同组里 `estimated_bytes_per_second` 大的优先。把候选按这个顺序抄进账本。

### 11.2 钉住建代理

和第 5 步是同一个接口，只是把「国家 ID」换成「提供商 client_id」：

建文件 `pin.json`：

```json
{"proxy_config": {"initial_device_state": {"location": {"connect_location_id": {"client_id": "<提供商的client_id>"}}}}}
```

执行（同第 5 步命令，换成 `pin.json`）：

```bash
curl.exe -s -X POST https://api.bringyour.com/network/auth-client -H "Content-Type: application/json" -H "Authorization: Bearer <你的API_KEY>" -d @pin.json
```

照第 5 步抄下三样（新代理的 `client_id`、地址、token），账本里标注「钉住-提供商XX」。

### 11.3 验证钉住

按第 6 步测 3 次出口。

等 10 分钟，再测 3 次。

两次 IP 和运营商完全一致 = 钉住成立。再按第 9 步查干净度，全过关 = 这就是你的最终成品。

不一致或查出机房 = 这个提供商不行，删掉（第 8 步），换账本里下一个候选提供商，重复 11.2~11.3。

注意：钉住不是永固——提供商本人关机下线，出口还是会变。长期用要定期（比如每周）复测一次。

## 第 12 步：做成代理软件能用的配置

成品代理有三个信息：地址 HOST:PORT、用户名 TOKEN（auth_token）、密码空。下面三种主流软件任选：

### 12.1 FlClash（电脑/安卓，推荐）

新建一个文本文件，后缀改成 `.yaml`，内容如下（把 HOST、PORT、TOKEN 换成你的）：

```yaml
proxies:
  - name: "UR-家宽"
    type: http
    server: HOST
    port: PORT
    username: TOKEN
    password: ""
    tls: false
```

把文件导入 FlClash（选「从文件导入」），选中这个节点即可用。

⚠️ **大坑**：`tls: false` 必须这么写。71xx 这类端口是明文 HTTP，不支持 TLS，写成 `true` 会瞬间连接失败（实测栽过）。

### 12.2 v2rayN / v2rayNG

每个代理写成一行：

```
http://TOKEN@HOST:PORT#UR-家宽
```

把这行粘贴进软件的「从剪贴板导入」即可。多个代理就一行一个。

### 12.3 Shadowrocket（小火箭，iPhone）

建代理时选类型 HTTP，填服务器 HOST、端口 PORT、用户名 TOKEN、密码留空。或用接口返回里的 `https_proxy_url` 那一行导入。

## 第 13 步：（可选）做成订阅链接 + 二维码

想在多台设备共用、或发给别人用时，才需要这步。自己一台电脑用，第 12 步就够了。

把第 12 步的配置文件（`.yaml` 或一行一代理的 txt）传到一个能「公开直链下载」的地方（自己的文件分享服务、对象存储都行），拿到直链 URL。

要求：打开链接直接返回文件原文，不能是预览页、不能要登录。

自检：在命令行执行 `curl.exe -s <你的直链>` ，确认返回内容和本地文件一字不差。

生成二维码：用任意二维码生成工具，内容填订阅链接 URL 本身，导出 PNG。

⚠️ **大坑**：千万别把 YAML 配置原文编进二维码——FlClash 扫码不认原文，会报「二维码里面没有配置」。必须编链接，软件扫码后自己去拉配置（实测栽过）。

自检二维码：用手机扫一遍自己生成的码，确认解出来的就是那条链接、且能成功导入。

附一张「验货截图」：在 scamalytics 查这个出口 IP 的结果页截图（能看到运营商、欺诈分、地区），和二维码放一起，成色一目了然。

提醒：公开直链谁拿到都能用、会烧你的每日 30GB。给别人时标好有效期，过期就换新链接、重新生成二维码。

## 第 14 步：（可选进阶）VPS 中继——没有服务器可跳过

如果你有一台 VPS，可以把钉住的 UR 代理藏到 VPS 后面，客户端连 VPS 的普通节点入口、实际出口是 UR 家宽，用起来和普通节点无区别：

VPS 上的 Xray 加一个 outbound：类型 http，指向 UR 代理的 HOST:PORT，用户名 TOKEN、密码空。

给某个入站单独一条路由规则，把它的流量送去这个 outbound。

没有 VPS 完全不影响使用，跳过即可。

## 第 15 步：日常使用与维护

- **只干正事**：这个 IP 只用于注册、登录、过验证。日常上网走你自己的普通节点（慢，而且 30GB/天要省着用）。
- **用前复测**：每次办正事前，先按第 6 步测 1 次出口，确认还是账本里那个干净 IP 再动手（钉住的也测，防提供商下线）。
- **槽位管理**：5 个槽位很金贵（实测是 1 个）。抽新国家之前先想好淘汰谁，别把在用的干净出口误删了。
- **账本持续更新**：每次复测结果、每次删除原因都记上。你的账本就是你的资产清单。

## 第 16 步：故障排查（全是实测踩过的坑）

| 现象 | 先查什么 | 怎么办 |
|---|---|---|
| 提示 Invalid auth code | 授权码过期（只有 5 分钟）或抄的是截断显示 | 回设置页重新生成，读输入框完整值，立刻用 |
| find-providers2 返回空 | 请求体形状错了 | 对照 11.1，必须是 specs 数组形状 |
| 代理测速/连接失败 | YAML 里 tls 写成了 true | 改回 tls: false（71xx 是明文端口） |
| 代理突然无响应 | 提供商设备掉线或卡住 | 等一等常能恢复；长期不恢复就删掉，钉住的换下一个提供商重钉 |
| 出口 IP 变了 | 平抽的必然轮换；钉住的变了 = 提供商下线 | 平抽改钉住；钉住的重新枚举、钉新的 |
| 手机上直连代理全失败 | 手机网络直连 bringyour 的地址不可靠 | 先挂上自己的主节点再用，或走第 14 步中继 |
| 3 次测出 2 个不同 IP | 出口在轮换 | 淘汰，别留恋 |
| 命令返回一坨看不懂的报错 | 多半是 json 文件名多了 .txt，或引号抄漏 | 检查文件名是 xxx.json 不是 xxx.json.txt；命令整条重新复制粘贴，不要手改 |
| 建第 2 个代理报 client_limit_exceeded | 免费档同时只能持有 1 个代理 | 先删掉现有的再建（见第 5 步实测修正） |

## 红线（务必遵守）

- **凭据保密**：API Key 和每个代理的 auth_token 都是凭据，不外传、不发群、不截图给人看。
- **用自己的账号**：全程只用你本人注册的账号操作。不要借用、共用别人的账号和 Key——免费层就 5 个槽位（实测 1 个），共用必乱套，出事还连累对方。
- **速度预期**：家宽天花板约 3 Mbps，负载高时还会超时。达不到预期是这条路的物理上限，不是你操作错了。
- **合法合规**：只用于你自己的正常注册与验证需求。

## 一页速查（贴墙版）

注册登录 → 设置页生成授权码（最后一步做，5 分钟内用完，读输入框完整值）→ code-login 换 JWT → api-key 换长期 Key → 拉位置 ID → 平抽每批 3~4 个（实测 1 个 1 个循环）→ 每个测 3 次出口 → 删轮换/死/机房 → Scamalytics 按标准筛 → find-providers2 枚举同运营商提供商 → 钉住重建 → 隔 10 分钟复测验证 → 做 YAML/配置导入 → 用前复测、只干正事。

## 来源与实测说明

- 教程主体来自公开的 X 文章《URnetwork 免费住宅 IP「抽卡」全流程攻略》（@auauo_0，2026-12-04），作者自述累计抽测 300+ 个出口。
- 「实测修正 / 实测补充」是 2026-12-06 按本教程操作时验证到的变化：免费档 1 个代理上限、`proxy_config_result` 嵌套、授权码截断显示、美国池纽约州占比、Scamalytics 命令行查分。接口随时可能再变，以实测为准。
- 本文档不含任何个人账号、密钥、token、client_id 或出口 IP；里面的地址、IP、运营商名均为教程原文示例或公开池统计，任何人按步骤操作即可复现。
