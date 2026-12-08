# 山屿智控

运行在飞牛 fnOS 上的局域网唤醒 / 广播指令 / 远程关机控制台。界面简洁直观：桌面端是左侧图标导航 + 圆形线性图标磁贴 + 右侧指令编辑面板，手机端自动切换为 App 形态
（吸顶标题栏 + 底部标签栏 + 卡片列表），支持明亮 / 暗色双主题。

每个按钮都可以自定义名称、图标、颜色、分组、MAC 地址、广播地址、端口与发送次数，
也可以直接写入任意自定义广播指令（HEX 魔术包）。

## 功能

- **一键唤醒**：点击按钮即向目标网段广播 Wake-on-LAN 魔术包（6×FF + MAC×16，可选 SecureOn 密码）
- **自定义广播指令**：按钮可切换为「自定义广播指令」模式，直接填写任意 HEX 负载
- **内置使用文档**（1.4.6）：文档模块离线内置两篇指南——「常见主板开启网络唤醒（WOL）」「获取广播地址与远程关机设置」
- **按钮自定义**：名称、图标（emoji）、主题色、分组、备注、发送次数（1–20）
- **手机 / 平板 App 形态界面**（1.4.0）：窄屏自动切换为「吸顶标题栏 + 底部标签栏（设备 / 分组 / 农场 / 接口 / 文档）+ 卡片列表 + 底部抽屉弹窗」，
  适配 iOS 安全区（刘海屏 / 底部横条），输入框字号 ≥16px 不会触发 Safari 自动放大，
  触屏下磁贴的「更多」「立即唤醒」按钮常显（没有 hover 也能点到）
- **分组管理**：自动按分组分区展示，支持「唤醒本组」与「一键唤醒全部」
- **远程关机（SSH）**：按设备系统分类内置关机指令，面板一键发送 —— 适用于电脑 / NAS / 服务器
- **在线状态探测**：为按钮填写检测主机即可显示在线 / 离线；依次尝试 **端口 TCP 握手 → 局域网 ARP / IPv6 NDP → ICMP/ICMPv6 ping**，
  并在磁贴上标注判定方式与命中的端口（如 `在线 · TCP 22`），鼠标悬停还能看到结论
  - **TCP 握手：有响应就算在线**（1.3.0）——端口开放（`open`）或对方回了一个 RST（`refused`）都判定在线，
    不再要求「必须某个端口有服务」。候选端口 = 手动「在线检测端口」→「SSH 端口（默认 22）」→ 兜底端口 9 / 445，
    所以只要机器开着，随便一个端口的回包就能确认在线（关机则没有任何回应）
  - **ARP 严格 + 深度确认**：只认内核确认 `REACHABLE` 的邻居，过期 ARP 缓存（STALE）**不算在线**
    （1.2.2 起不再把关机设备误报成在线）；1.3.0 起会先让内核立刻重新解析该地址，并把内核的
    地址解析周期等完，所以刚开机 / 缓存过期的设备也不会再被误判成离线。全程不需要 root /
    CAP_NET_RAW，适合飞牛 / Docker 这类没有 ICMP 权限的环境，仅对同网段设备有效
  - **手动「刷新状态」按钮**（设备列表右上角，侧栏刷新图标同效）：点一下对所有设备做一次完整连通测试，
    逐台列出结果（在线 / 离线 + 判定结论）；磁贴右键菜单里还能单台「检测在线状态」
  - 主机名依次用 **DNS → mDNS → NetBIOS** 解析（解决 Windows 能识别 `DESKTOP-XXX`、Linux 不识别的问题）
  - 按钮编辑页的「测试」按钮会列出每个端口、ARP 邻居状态是否通过，方便自查
- **视图记忆**：刷新页面后自动回到上次所在的面板、分组与选中的按钮
- **网卡广播地址自动发现**：一键获取 NAS 各网卡 IPv4 广播地址与 IPv6 `ff02::1` 组播目标，避免填错
- **IPv6 适配**：Web 面板默认 IPv4/IPv6 双栈监听；广播目标、在线探测、SSH 关机、网卡扫描均支持 IPv6 地址
- **明暗主题**：跟随系统 / 浅色 / 深色，桌面端与手机端自适应
- **配置导入导出**：面板内导出 / 导入 JSON，重装不丢配置
- **智慧农场**：环境监测面板（空气温湿度 / 光照 / CO₂ / 土壤湿度·温度·EC·pH / 土壤健康指数），
  趋势曲线、节点管理、控制指令下发与回执，**接口已预留可立即对接局域网开发板**
- **API 中心**：面板内置全部 HTTP 接口清单（参数、请求体、curl 示例）与
  ESP32 / MicroPython / Python / cURL 四种**开发板对接示例代码**，可一键复制
- **命令行工具**：`target/bin/shanyu-wol` 支持在终端直接唤醒、扫描网卡
- **账号登录与安全防护**：面板所有接口均需登录后才能调用（按钮唤醒、远程关机、配置读写全在内），
  密码使用 PBKDF2-SHA256 加盐存储（18 万轮迭代），服务端不保存明文；
  会话默认 12 小时，可勾选「记住我」延长到 30 天；同一 IP 连续输错 5 次密码锁定 10 分钟；
  安装向导一步设置管理员账号，升级后也能在面板「设置 → 账号与安全」里改账号、改密码、重新生成设备令牌

## 目录结构

```
shanyu/
├── app/                      # 打包后 → target（TRIM_APPDEST）
│   ├── server/
│   │   ├── shanyu_server.py  # Python3 标准库 HTTP 服务（API + 静态资源）
│   │   └── shanyu_farm.py    # 智慧农场模块（节点 / 遥测 / 指令队列 / 接口文档）
│   ├── bin/
│   │   └── shanyu-wol        # 命令行唤醒工具
│   ├── www/                  # Web 控制面板
│   │   ├── index.html
│   │   ├── styles.css
│   │   ├── app.js
│   │   └── favicon.png
│   └── ui/                   # fnOS 桌面图标配置
│       ├── config
│       └── images/icon-{64,256}.png
├── cmd/                      # 生命周期脚本
├── config/                   # privilege + resource
├── wizard/                   # 安装 / 配置 / 卸载向导
├── manifest
├── ICON.PNG
└── ICON_256.PNG
```

## 技术说明

- 后端仅依赖 **Python 3 标准库**（`http.server` + `socket`），无需 pip 安装任何第三方包
- 服务监听端口固定为 **8899**（`manifest.service_port`），fnOS 桌面点击图标直接打开
- 按钮配置存放在共享目录 `shares/shanyu-data/data.json`（卸载、升级都会被保留），
  共享目录不可用时自动回落到 `var/data/data.json`
- 农场数据与指令队列存放在同目录的 `farm.json`（遥测保留最近 2000 条、指令 300 条）
- 权限模式为 `run-as: package`，UDP 广播不需要 root 权限
- 管理员凭据保存在数据目录的 `auth.json`（只存随机盐 + PBKDF2-SHA256 哈希），与应用数据同目录，
  升级、重装都不会丢失；**忘记密码时删除该文件并重启应用，即可重新创建管理员账号**
  （未设置账号时，远端访问需在应用启动后 30 分钟内完成初始化，NAS 本机 `127.0.0.1` / `[::1]` 访问不受限制）
- 除会话 Cookie 外，开发板类上报接口额外支持 `Authorization: Bearer <设备令牌>` 或 `X-ShanYu-Token` 请求头，
  令牌在「设置 → 账号与安全」中查看 / 复制 / 重新生成
- 广播地址建议填写 NAS 所在网段的广播地址（如 `192.168.1.255`），
  `255.255.255.255` 在部分多网卡环境下可能只从默认路由发出

## IPv6 适配

- **双栈访问**：服务默认监听 `::` 并关闭 `IPV6_V6ONLY`，同一端口 8899 同时接受 IPv4 / IPv6 连接；
  若系统禁用 IPv6 会自动回退到 `0.0.0.0`。可用环境变量 `SHANYU_BIND_HOST` 指定单一协议族。
  IPv6 访问地址写法为 `http://[2001:db8::10]:8899/`（必须带方括号），本机可用 `http://[::1]:8899/`。
- **WOL 目标**：Wake-on-LAN 本质是二层以太网魔术包，IPv6 网络没有广播地址，
  可填写链路本地全节点组播 `ff02::1`；多网卡时建议写成 `ff02::1%eth0` 指定出口网卡
  （`eth0` 换成 NAS 上实际的网卡名，可从「网卡自动」列表里选）。原 IPv4 广播写法继续有效。
- **在线探测**：检测主机可填 IPv6 字面量（含 `fe80::1%eth0`）；TCP 握手、ICMPv6 ping 自动按协议族处理，
  同网段 IPv6 主机走内核 **NDP**（邻居发现，需 netlink）确认，不会把 STALE 缓存误判成在线；
  主机名解析支持 DNS AAAA 与 IPv6 mDNS（`ff02::fb`）。
- **SSH 远程关机**：主机字段可填 `2001:db8::1`、`[2001:db8::1]` 或 `fe80::1%eth0`，
  面板会自动生成 `ssh -6 … user@[地址]` 命令。
- **命令行**：`shanyu-wol <MAC> ff02::1%eth0 9` 可直接向 IPv6 组播发魔术包；`--scan` 会同时列出 IPv4/IPv6 网卡。
- 便于排查：探测详情里 IPv6 邻居步骤显示为「NDP」，ping 步骤显示为「ICMPv6」。

## 远程关机（SSH）

唤醒按钮上可额外配置 SSH，实现「开机用魔术包、关机用 SSH」的完整闭环。
核心思路：**目标机开启 SSH 后，面板通过 ssh 登录并发送该系统的关机指令**，
同时 SSH 端口可达性本身就是最可靠的在线判断依据。

### 配置步骤

1. 目标机开启 SSH 服务
   - Windows：`设置 → 应用 → 可选功能 → OpenSSH 服务器`，并启动 `sshd` 服务
   - 群晖 / QNAP / TrueNAS：控制面板里打开「SSH / 终端机」
   - Linux / 服务器：确保 `sshd` 运行并允许密码登录（`PasswordAuthentication yes`）
2. 面板里编辑按钮 → 「远程关机（SSH）」区块：
   - **设备系统分类**（决定关机命令）
   - **SSH 端口**（默认 22）、**用户名**（如 `root` / `administrator`）
   - **密码**（留空则使用密钥认证）
   - **关机命令**：按分类自动填充，可修改；`{PASSWORD}` 会被替换为当前密码
3. 保存后，右侧面板出现「远程关机（<系统分类>）」按钮，磁贴「⋯」菜单里也有
4. 点击后二次确认，面板下发指令并提示结果（成功 / 退出码 / 失败原因）

### 内置系统分类与关机指令

| 分类 | 关机命令 | 备注 |
|------|----------|------|
| Windows 10 / 11 / Server | `shutdown /s /t 0 /f` | 需开启 OpenSSH 服务器 |
| Linux（root 登录） | `shutdown -h now` | root 或已授权账号 |
| Linux / Ubuntu / Debian（sudo） | `echo {PASSWORD} \| sudo -S -p '' shutdown -h now` | 普通用户 + sudo |
| macOS | 同上（sudo） | 需开启「远程登录」 |
| 群晖 DSM | `echo {PASSWORD} \| sudo -S -p '' synoshutdown -s` | 控制台开启 SSH |
| 威联通 QTS | `echo {PASSWORD} \| sudo -S -p '' poweroff` | |
| TrueNAS SCALE / CORE | `echo {PASSWORD} \| sudo -S -p '' shutdown -h now` | |
| Unraid | `powerdown -r` | 需安装 powerdown 插件 |
| OpenWrt / 路由器 | `poweroff` | 部分固件用 `halt` |
| Proxmox VE | `echo {PASSWORD} \| sudo -S -p '' shutdown -h now` | 建议直接用 root |
| VMware ESXi | `esxcli system shutdown poweroff -d 10 -r ShanYuCollection` | 需开启 ESXi SSH |
| FreeBSD / FreeNAS | `echo {PASSWORD} \| sudo -S -p '' shutdown -p now` | |
| 自定义 | 自行填写 | 可写任意远端 shell 命令 |

### 实现说明与安全

- 使用 NAS 自带的 `ssh` 客户端，不需要额外依赖
- 有 `sshpass` 时用 `sshpass -e`；没有则用 OpenSSH 的 `SSH_ASKPASS` 机制喂密码
- **密码通过环境变量传递，不会出现在进程命令行里**（`ps` 看不到）
- 主机地址与用户名做白名单校验，防止参数注入；命令长度限制 500 字符
- 密码明文保存在 NAS 本地数据文件（与按钮配置同目录），不会上传任何外部服务

### 接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/shutdown/os` | 返回内置的系统分类与关机指令预设 |
| POST | `/api/devices/{id}/shutdown` | 对该按钮执行 SSH 关机（可临时覆盖 host/user/password/port/osType/command） |
| POST | `/api/shutdown` | 临时 SSH 关机（不落库，便于调试） |

> 关机失败排查：提示「SSH 连接或认证失败」时，确认目标机 SSH 已开、端口/用户名/密码正确、
> 且未禁用密码登录；若是 sudo 目录权限问题，可改用 root 登录后直接 `shutdown -h now`。

## 智慧农场 · 开发板对接

面板左侧「🌱 智慧农场」用于观测作物环境数据并下发指令，「🔌 API」页提供完整接口与示例代码。
通信采用**纯 HTTP + JSON 轮询**，无需 MQTT、无需外网，ESP32 / ESP8266 / Pico W / 树莓派均可直接对接。

### 对接流程

1. 开发板上电连上 WiFi 后 `POST /api/farm/nodes` 注册节点（建议用 MAC 末 6 位作为节点 ID）
2. 定时 `POST /api/farm/telemetry` 上报传感器数据
3. 每 3~5 秒 `GET /api/farm/commands?node=<节点ID>` 轮询待执行指令（拉到后状态自动变为 `sent`）
4. 执行完成 `POST /api/farm/commands/{id}/ack` 回执

### 预留接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/farm/metrics` | 传感器指标元数据（单位 / 量程 / 健康区间） |
| GET | `/api/farm/state` | 农场总览：节点、最新数据、指标元数据、指令队列 |
| POST | `/api/farm/nodes` | 注册 / 更新节点 |
| GET | `/api/farm/nodes` | 节点列表 |
| PUT / DELETE | `/api/farm/nodes/{id}` | 修改 / 删除节点 |
| POST | `/api/farm/telemetry` | **上报传感器数据**（核心接口） |
| GET | `/api/farm/telemetry?node=&limit=` | 查询历史遥测 |
| POST | `/api/farm/command` | 面板下发控制指令 |
| GET | `/api/farm/commands?node=&status=` | 开发板轮询指令 |
| POST | `/api/farm/commands/{id}/ack` | 指令回执 |
| POST | `/api/farm/simulate` | 生成演示数据（无硬件时预览） |
| GET | `/api/docs` | 结构化接口清单 |

### 上报示例

```bash
curl -X POST "http://<NAS_IP>:8899/api/farm/telemetry" \
  -H "Content-Type: application/json" \
  -d '{"node":"greenhouse-01","data":{"airTemp":26.4,"airHumidity":58.2,
       "soilMoisture":46,"soilTemp":21.5,"soilEc":1.4,"soilPh":6.6,
       "light":18000,"co2":640}}'
```

内置指标（`data` 的键，缺省的项面板显示「—」）：
`airTemp` `airHumidity` `light` `co2` `soilMoisture` `soilTemp` `soilEc` `soilPh` `npk` `rssi`

内置指令预设：`read_sensors` `irrigate` `light` `vent` `set_interval` `reboot` `raw`（可自定义 JSON）

## 打包

```bash
# 项目根目录（本文件所在目录）执行
fnpack build -d .
```

生成的 `.fpk` 可在 fnOS「应用中心 → 手动安装」中安装。

> `manifest` 中 `platform=x86`，若 NAS 为 ARM 架构，请改为 `platform=arm` 后重新打包。

## 使用提示

1. 被唤醒的主机需在 BIOS / 网卡驱动中启用 **Wake on LAN**（部分机型需开启「网络唤醒 / PCI-E 唤醒」）
2. 手机端浏览器可直接访问 `http://<NAS_IP>:8899/`（IPv6 写作 `http://[<NAS_IPv6>]:8899/`），也可在飞牛 App 中打开桌面图标
3. 首次安装向导中填写的默认广播地址、端口、主题会作为新建按钮的默认值
4. 想批量调整可在「设置」中修改；已有按钮不会被覆盖

## 常见问题

| 现象 | 排查方向 |
|------|---------|
| 点按钮提示唤醒成功但主机没开机 | 检查 BIOS 是否开启 WOL；广播地址是否为 NAS 同网段广播地址；网卡是否在关机后仍供电 |
| 安装时报「未检测到 Python3」 | 系统缺少 python3，需先在飞牛系统内安装 |
| 安装时报「端口 8899 已被占用」 | 关闭占用该端口的程序后重新安装 |
| 面板不显示在线状态 | 需要在按钮里填写「检测主机」（端口可选）；确认设置里「在线状态探测」是开启状态，可点侧栏刷新图标手动刷新（每 30 秒自动刷新一次） |
| 磁贴一直显示「检测中」 | 1.3.1 起不会再出现：每台设备都会给出结论（在线 / 离线 / 探测超时）。若显示「未确认 / 探测失败」，点右上角「刷新状态」重试，浮窗与磁贴悬停提示会说明原因；仍然不对时把提示内容发出来即可定位 |
| 提示「探测出错：name 'NLM_F_DUMP' is not defined」 | 1.3.2 已修复（Linux 读邻居表时少定义了一个常量，导致 ARP 这一步直接报错）。升级到 1.3.2 即可；期间可先把「在线检测方式」设成 TCP 正常用 | 每台设备有 8 秒（自动轮询）/ 17 秒（手动刷新）预算，超时会给「探测超时」结论而不是一直转圈；若总是超时，说明 NAS 到目标机的探测都被丢弃了，看磁贴悬停的结论（ARP 是否同网段、TCP 是否超时） |
| 主机已开机但显示离线 | 先点「设备列表右上角 → 刷新状态」（或侧栏刷新图标）做一次完整连通测试，结论会直接列出来：① TCP 全部超时 → 对方系统或防火墙把探测包静默丢弃（DROP），可把「在线检测端口」填成一台确定会回包的端口（22 / 445 / 3389 / 80）或开启 SSH；② ARP 显示 `STALE / PROBE` → 目标与 NAS 不在同一网段，或地址解析还没完成，再刷一次通常会变 `REACHABLE`；③ 名称解析失败 → 检测主机请填 IP 而不是主机名 |
| 主机已关机但仍显示在线 | 1.2.2 起 ARP 已改为严格判定（只认内核确认 `REACHABLE`），若仍显示在线，多半是**该 IP 已被另一台设备占用**（DHCP 重新分配）：点磁贴菜单「检测在线状态」，用「测试」里的 MAC 核对一行比对目标机网卡 MAC |
| 忘记登录密码 | SSH 登录 NAS，删除数据目录下的 `auth.json`（默认在 `/vol1/@appshare/.../shanyu-data/` 或 `var/data/`），重启应用后会重新进入管理员初始化页面 |
| 开发板无法上报数据 | 在「设置 → 账号与安全」复制设备令牌，请求头加 `Authorization: Bearer <令牌>`；令牌重新生成后旧令牌立即失效 |

---

**山屿智控** · 作者 / 发布者：**李茂杉**

## 界面预览

![设备管理](screenshots/01-设备管理.png)

![智慧农场](screenshots/02-智慧农场.png)

![接口中心](screenshots/03-接口中心.png)

## GitHub 仓库说明

- shanyu/：主版本源码（1.4.6，包名 ShanYu-Collection，显示名「山屿智控」）
- legacy/：旧版本源码（1.3.6）备份
- releases/：作者使用飞牛开发者证书签名的 FPK 安装包
- PRIVACY.md：应用内隐私协议
- LICENSE：MIT 开源许可证，支持学习、Fork 与二次开发

### 二次开发与发布说明

欢迎基于本仓库进行学习、Fork 和二次开发。`releases/` 中的 FPK 使用作者的开发者证书签名，包名 `ShanYu-Collection` 已在飞牛开发者后台注册并绑定作者账号；他人无法用同名包名通过应用市场审核（签名证书与包名归属不匹配）。请勿直接将仓库内安装包提交到应用市场。

如需自行发布，请 Fork 后修改 `manifest` 中的 `appname` 与 `desktop_applaunchname`，使用你自己的开发者证书重新签名，并以自己的注册包名提交审核。仓库不包含开发者私钥。
