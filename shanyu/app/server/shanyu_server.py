#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""山屿智控 · 后端服务

仅依赖 Python 3 标准库，提供：
  * 静态 Web 资源服务（app/www）
  * 唤醒按钮（设备）的增删改查与排序
  * Wake-on-LAN 魔术包广播发送 / 自定义 HEX 广播指令
  * 主机在线状态探测、网卡广播地址自动发现
  * 设置持久化（主题、默认广播地址、默认端口等）
"""

from __future__ import annotations

import argparse
import errno
import hashlib
import hmac
import ipaddress
import json
import os
import re
import secrets
import shlex
import shutil
import socket
import struct
import subprocess
import sys
import threading
import time
import uuid
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import shanyu_farm

try:  # fcntl 仅 Linux 可用；缺失时降级为有限的网卡信息
    import fcntl
except ImportError:  # pragma: no cover - 非 Linux 环境
    fcntl = None

APP_ID = "ShanYu-Collection"
APP_NAME = "山屿智控"
VERSION = "1.4.6"
DATA_VERSION = 1
DEFAULT_MAC = "22:31:4d:04:a8:1f"
MAX_PAYLOAD_BYTES = 4096

# ---- 账号与鉴权 ----
AUTH_FILE = "auth.json"                 # 凭据文件（保存在数据目录，升级/重装都不丢）
SESSION_COOKIE = "shanyu_sid"           # 会话 Cookie 名
PBKDF2_ROUNDS = 180000                  # PBKDF2-SHA256 迭代轮数
SESSION_TTL = 12 * 3600                 # 普通会话有效期（秒）
REMEMBER_TTL = 30 * 24 * 3600           # 「记住我」有效期（秒）
SETUP_WINDOW = 30 * 60                  # 无账号时的初始设置窗口（秒）
LOGIN_MAX_FAILS = 5                     # 连续失败多少次锁定
LOGIN_LOCK_TIME = 10 * 60               # 锁定时长（秒）
USERNAME_RE = re.compile(r"^[A-Za-z0-9_.@-]{3,32}$")
MIN_PASSWORD_LEN = 8

# 无需登录即可访问的接口（其余 /api/* 一律要求会话或设备令牌）
PUBLIC_GET = ("/api/health", "/api/auth/state")
PUBLIC_POST = ("/api/login", "/api/logout", "/api/auth/setup")

# 允许开发板用「设备令牌」访问的上报类接口（method, path）
BOARD_ROUTES = {
    ("GET", "/api/farm/metrics"),
    ("GET", "/api/farm/state"),
    ("POST", "/api/farm/nodes"),
    ("POST", "/api/farm/telemetry"),
    ("GET", "/api/farm/commands"),
    ("POST", "/api/farm/commands/"),
}

SIOCGIFADDR = 0x8915
SIOCGIFBRDADDR = 0x8919
SIOCGIFNETMASK = 0x891B

MIME_MAP = {
    ".html": "text/html; charset=utf-8",
    ".htm": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".gif": "image/gif",
    ".ico": "image/x-icon",
    ".woff2": "font/woff2",
    ".txt": "text/plain; charset=utf-8",
}

MAC_RE = re.compile(r"^[0-9a-fA-F]{2}([:\-\.\s]?[0-9a-fA-F]{2}){5}$")
# 主机名 / 普通 IP 字面量的白名单（IPv6 字面量另外走 parse_ip 校验）
HOST_RE = re.compile(r"^[A-Za-z0-9]([A-Za-z0-9\-_.]*[A-Za-z0-9])?$")
# IPv6 没有广播地址，链路本地组播 ff02::1（所有节点）作为 WOL 目标的等价替代
IPV6_ALL_NODES = "ff02::1"
IPV6_MDNS = "ff02::fb"


# --------------------------------------------------------------------------- #
# 工具函数
# --------------------------------------------------------------------------- #
def now_str() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def log(msg: str) -> None:
    print("[%s] %s" % (time.strftime("%Y-%m-%d %H:%M:%S"), msg), flush=True)


def normalize_mac(value: str) -> str:
    """把各种写法的 MAC 规范成 aa:bb:cc:dd:ee:ff，非法返回空串。"""
    if not isinstance(value, str):
        return ""
    raw = value.strip()
    if not MAC_RE.match(raw):
        return ""
    hexs = re.sub(r"[^0-9a-fA-F]", "", raw)
    if len(hexs) != 12:
        return ""
    return ":".join(hexs[i:i + 2] for i in range(0, 12, 2)).lower()


def mac_to_bytes(mac: str) -> bytes:
    return bytes.fromhex(mac.replace(":", ""))


def build_magic_packet(mac: str, secureon: str = "") -> bytes:
    """构造标准 Wake-on-LAN 魔术包：6 字节 0xFF + MAC × 16（+ SecureOn 6 字节）。"""
    packet = b"\xff" * 6 + mac_to_bytes(mac) * 16
    if secureon:
        packet += secureon_to_bytes(secureon)
    return packet


def secureon_to_bytes(secureon: str) -> bytes:
    hexs = re.sub(r"[^0-9a-fA-F]", "", secureon or "")
    if len(hexs) not in (0, 12):
        raise ValueError("SecureOn 密码必须是 6 字节（12 位十六进制）")
    return bytes.fromhex(hexs) if hexs else b""


def parse_hex_payload(payload: str) -> bytes:
    """解析自定义广播指令（HEX），允许空格/冒号/横杠分隔，也可带 0x 前缀。"""
    if not isinstance(payload, str):
        raise ValueError("自定义指令必须是字符串")
    text = payload.strip().lower()
    text = re.sub(r"^0x", "", text)
    text = re.sub(r"[^0-9a-f]", "", text)
    if not text:
        raise ValueError("自定义指令不能为空")
    if len(text) % 2 != 0:
        raise ValueError("自定义指令的十六进制长度必须为偶数")
    data = bytes.fromhex(text)
    if len(data) > MAX_PAYLOAD_BYTES:
        raise ValueError("自定义指令过长（最大 %d 字节）" % MAX_PAYLOAD_BYTES)
    return data


def parse_ip(value, allow_zone: bool = True):
    """解析 IP 字面量，返回 (family, 规范地址, zone)；非 IP 返回 (0, "", "")。

    family 为 4 / 6；IPv6 允许写 fe80::1%eth0 这样的网卡作用域，
    [2001:db8::1] 这种带方括号的写法也会被接受（浏览器地址栏常见格式）。
    """
    text = str(value or "").strip()
    if text.startswith("[") and text.endswith("]"):
        text = text[1:-1].strip()
    if not text:
        return 0, "", ""
    parts = text.split("%", 1)
    addr_text = parts[0].strip()
    zone = parts[1].strip() if len(parts) > 1 else ""
    try:
        obj = ipaddress.ip_address(addr_text)
    except ValueError:
        return 0, "", ""
    if obj.version == 4 and zone:
        return 0, "", ""
    return obj.version, str(obj), (zone if allow_zone else "")


def is_ipv6(value) -> bool:
    return parse_ip(value)[0] == 6


def is_ip_literal(value) -> bool:
    return parse_ip(value)[0] != 0


def valid_host(value) -> bool:
    """检测主机 / SSH 主机：主机名、IPv4、IPv6（可带 %zone 或方括号）都合法。"""
    text = str(value or "").strip()
    if not text or len(text) > 128:
        return False
    if parse_ip(text)[0]:
        return True
    return bool(HOST_RE.match(text))


def socket_address(host: str, port: int):
    """把带 zone 的 IPv6 地址转成 socket 可直接使用的地址元组。"""
    family, addr, zone = parse_ip(host)
    if family == 6:
        scope = 0
        if zone:
            try:
                scope = socket.if_nametoindex(zone)
            except OSError:
                try:
                    scope = int(zone)
                except ValueError:
                    scope = 0
        return (addr, int(port), 0, scope)
    return (str(host), int(port))


def display_host(host: str) -> str:
    """展示用：IPv6 目标加方括号，带 zone 的原样保留。"""
    family, addr, zone = parse_ip(host)
    if family == 6:
        return "[%s%s]" % (addr, ("%" + zone) if zone else "")
    return str(host)


def neigh_name(ip: str) -> str:
    """邻居解析协议名：IPv4 = ARP，IPv6 = NDP（邻居发现）。"""
    return "NDP" if is_ipv6(ip) else "ARP"


def normalize_client_ip(value) -> str:
    """规范化来源 IP：去掉 X-Forwarded-For 链、方括号和端口，IPv4-mapped 折叠为 IPv4。"""
    text = str(value or "").strip()
    if "," in text:
        text = text.split(",")[0].strip()
    if text.startswith("["):
        end = text.find("]")
        if end > 0:
            text = text[1:end]
    family, addr, _zone = parse_ip(text)
    if not family and text.count(":") == 1:
        maybe, _port = text.rsplit(":", 1)
        family, addr, _zone = parse_ip(maybe)
    if family == 4:
        return addr
    if family == 6:
        mapped = getattr(ipaddress.ip_address(addr), "ipv4_mapped", None)
        return str(mapped) if mapped else addr
    return text


def send_broadcast(payload: bytes, host: str, port: int, repeat: int = 1) -> dict:
    """向目标地址发送 UDP 广播/组播包（IPv4 广播，IPv6 组播或单播）。"""
    if not payload:
        raise ValueError("广播内容为空")
    if not host:
        raise ValueError("广播地址为空")
    port = int(port)
    if port < 1 or port > 65535:
        raise ValueError("端口号不合法")
    repeat = max(1, min(int(repeat or 1), 20))
    family, addr, zone = parse_ip(host)
    if not family:
        raise ValueError("广播目标必须是合法的 IPv4/IPv6 地址（IPv6 可写 fe80::1%eth0）")

    sent = 0
    target = socket_address(host, port)
    if family == 6:
        sock = socket.socket(socket.AF_INET6, socket.SOCK_DGRAM)
        try:
            if ipaddress.ip_address(addr).is_multicast:
                # IPv6 没有广播：组播包默认只走系统选中网卡；带 %zone 时固定出口
                try:
                    ifindex = socket.if_nametoindex(zone) if zone else 0
                    if ifindex:
                        sock.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_MULTICAST_IF, ifindex)
                except (OSError, AttributeError):
                    pass
                try:
                    sock.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_MULTICAST_HOPS, 1)
                except OSError:
                    pass
            for _ in range(repeat):
                sock.sendto(payload, target)
                sent += 1
        finally:
            sock.close()
    else:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            for _ in range(repeat):
                sock.sendto(payload, target)
                sent += 1
        finally:
            sock.close()
    shown = display_host(host)
    return {"sent": sent, "bytes": len(payload), "target": "%s:%d" % (shown, port),
            "family": family}


ARP_SUPPORTED = os.name != "nt"
ARP_TABLE = "/proc/net/arp"
# 内核把「过期缓存（STALE）」重新确认为 REACHABLE 最多要 5s（delay_first_probe_time）+ 一轮请求，
# 所以要等够时间，否则开机的设备会被误判成离线。
ARP_TIMEOUT = 6.0
# 手动「刷新状态」时再多给一点时间：这样连「已关机 → FAILED」也能等出来，结论更硬
ARP_TIMEOUT_DEEP = 9.0
# 单台设备的总时间预算：超预算就跳过剩下的步骤并以当前结论收尾，
# 保证每台设备都能在批量探测的超时时间内给出结果（界面不会一直停在「检测中」）
PROBE_BUDGET_FAST = 8.0
PROBE_BUDGET_DEEP = 17.0
# 设备没来得及返回时的兜底结论
PROBE_TIMEOUT_NOTE = "探测超时，没能在这轮拿到结果，点「刷新状态」重试一次"
# 兜底握手端口：不需要对方真的监听服务，任何端口回一个 RST 都能确认「设备在线」
GENERIC_PROBE_PORTS = (9, 445)
# 邻居（ARP）状态位：只有 REACHABLE 才是内核「刚刚确认过对方存在」
NUD_INCOMPLETE = 0x01
NUD_REACHABLE = 0x02
NUD_STALE = 0x04
NUD_DELAY = 0x08
NUD_PROBE = 0x10
NUD_FAILED = 0x20
ZERO_MAC = "00:00:00:00:00:00"

# netlink（Linux 无需 root，即可读邻居表 + 让内核立刻重新解析 ARP）
NETLINK_ROUTE = 0
RTM_NEWNEIGH = 28
RTM_GETNEIGH = 30
NLMSG_ERROR = 2
NLMSG_DONE = 3
NLM_F_REQUEST = 0x01
NLM_F_ROOT = 0x100
NLM_F_MATCH = 0x200
# dump 请求（NLM_F_ROOT|NLM_F_MATCH）：一次取回整张邻居表。
# 注意：少了这行会直接抛 NameError，导致整个 ARP 步骤失败（1.3.0 那个「一直检测中」就是它）
NLM_F_DUMP = NLM_F_ROOT | NLM_F_MATCH
NDA_DST = 1
NDA_LLADDR = 2
NTF_USE = 0x01

_ICMP_STATE = {"4": {"checked": False, "ok": True, "at": 0.0}}
_NET_STATE = {"at": 0.0, "nets": []}
_NET6_STATE = {"at": 0.0, "nets": []}
_NL_WARNED = {"done": False}          # netlink 出错提示只打一次
# Linux 才有 netlink（用来读邻居表的真实状态，并让内核立刻重新解析 ARP）
HAS_NETLINK = ARP_SUPPORTED and hasattr(socket, "AF_NETLINK")

# 本机 ping 不可用时（fnOS / Docker 常缺 CAP_NET_RAW），自动提示一次
_ICMP_WARNED = {"done": False}


def ip_to_int(text: str):
    """IPv4 字符串转整数，非法返回 None。"""
    try:
        return struct.unpack("!I", socket.inet_aton(str(text)))[0]
    except OSError:
        return None


def route_subnets() -> list:
    """ioctl 拿不到网卡信息时，退回读 /proc/net/route 里的直连路由。"""
    nets = []
    try:
        with open("/proc/net/route", "r", encoding="utf-8", errors="ignore") as fh:
            next(fh, None)  # 表头
            for line in fh:
                cols = line.split()
                if len(cols) < 8:
                    continue
                try:
                    dest = int(cols[1], 16)
                    gateway = int(cols[2], 16)
                    mask = int(cols[7], 16)
                except ValueError:
                    continue
                if gateway == 0 and mask:      # 无网关 = 直连网段
                    nets.append((dest & mask, mask))
    except OSError:
        return []
    return nets


def local_subnets() -> list:
    """本机 IPv4 网段 [(网络号, 掩码)]，用来判断目标是否和 NAS 在同一局域网。"""
    nets = []
    if fcntl is not None:
        for item in list_network_interfaces():
            if item.get("family") == "ipv6":
                continue
            addr = ip_to_int(item.get("address") or "")
            mask = ip_to_int(item.get("netmask") or "")
            if addr is None or not mask:
                continue
            nets.append((addr & mask, mask))
    return nets or route_subnets()


def subnets_cached() -> list:
    """网段 60 秒缓存一次，避免每 30 秒一轮探测都重新 ioctl。"""
    now = time.time()
    if not _NET_STATE["nets"] or now - _NET_STATE["at"] > 60:
        _NET_STATE["nets"] = local_subnets()
        _NET_STATE["at"] = now
    return _NET_STATE["nets"]


def ipv6_subnets() -> list:
    """读 /proc/net/ipv6_route 取得直连（无网关）IPv6 网段。"""
    nets = []
    try:
        with open("/proc/net/ipv6_route", "r", encoding="utf-8", errors="ignore") as fh:
            for line in fh:
                cols = line.split()
                if len(cols) < 10:
                    continue
                try:
                    prefix = int(cols[1], 16)
                    gateway = bytes.fromhex(cols[4])
                    if any(gateway) or prefix > 128:
                        continue
                    nets.append(ipaddress.IPv6Network((bytes.fromhex(cols[0]), prefix), strict=False))
                except (ValueError, OSError):
                    continue
    except OSError:
        return []
    return nets


def ipv6_subnets_cached() -> list:
    now = time.time()
    if not _NET6_STATE["nets"] or now - _NET6_STATE["at"] > 60:
        _NET6_STATE["nets"] = ipv6_subnets()
        _NET6_STATE["at"] = now
    return _NET6_STATE["nets"]


def in_lan(ip: str) -> bool:
    """目标 IP 是否与本机同一二层网段（ARP/NDP 只在二层可达时有意义）。

    拿不到本机网段时（容器里 ioctl 受限）不拦截： neighbour 查询本身是无害的，
    交给内核判断——它只会对同网段的目标维护邻居表。
    """
    family, addr, _zone = parse_ip(ip)
    if family == 6:
        obj = ipaddress.ip_address(addr)
        if obj.is_link_local or obj.is_private or obj.is_loopback:
            return True
        nets = ipv6_subnets_cached()
        if not nets:
            return True
        return any(obj in net for net in nets)
    value = ip_to_int(ip)
    if value is None:
        return False
    nets = subnets_cached()
    if not nets:
        return True
    for net, mask in nets:
        if value & mask == net:
            return True
    return False


def arp_entries() -> dict:
    """读 /proc/net/arp：{IP: (MAC, 状态位)}。netlink 不可用时的兜底。"""
    table = {}
    try:
        with open(ARP_TABLE, "r", encoding="utf-8", errors="ignore") as fh:
            next(fh, None)  # 丢弃表头
            for line in fh:
                cols = line.split()
                if len(cols) < 4:
                    continue
                try:
                    flags = int(cols[2], 16)
                except ValueError:
                    flags = 0
                table[cols[0]] = (cols[3].lower(), flags)
    except OSError:
        return {}
    return table


def _nl_fail(exc) -> None:
    """netlink 出问题：只提示一次（避免刷日志），调用方自动回退 /proc/net/arp。"""
    if _NL_WARNED["done"]:
        return
    _NL_WARNED["done"] = True
    log("提示：netlink 读取邻居表失败（%s），已回退 /proc/net/arp" % exc)


def _rtattr(kind: int, data: bytes) -> bytes:
    """拼一个 netlink 属性（长度按 4 字节对齐）。"""
    length = 4 + len(data)
    return struct.pack("=HH", length, kind) + data + b"\x00" * ((-length) % 4)


def _nl_messages(buf: bytes) -> list:
    """把 netlink 应答切成 [(消息类型, 载荷, 标志)]。"""
    out = []
    offset = 0
    while offset + 16 <= len(buf):
        length, kind, flags, _seq, _pid = struct.unpack_from("=IHHII", buf, offset)
        if length < 16 or offset + length > len(buf):
            break
        out.append((kind, buf[offset + 16:offset + length], flags))
        offset += (length + 3) & ~3
    return out


def _nl_request(msg_type: int, payload: bytes, timeout: float = 0.6,
                dump: bool = False) -> list:
    """发一条 netlink 请求并收完应答（Linux 上普通用户即可用）。"""
    if not HAS_NETLINK:
        return []
    sock = None
    try:
        flags = NLM_F_REQUEST | (NLM_F_DUMP if dump else 0)
        sock = socket.socket(socket.AF_NETLINK, socket.SOCK_RAW, NETLINK_ROUTE)
        sock.settimeout(timeout)
        sock.sendto(struct.pack("=IHHII", 16 + len(payload), msg_type, flags, 1, 0)
                    + payload, (0, 0))
        replies = []
        while True:
            try:
                data = sock.recv(65535)
            except socket.timeout:
                break
            if not data:
                break
            msgs = _nl_messages(data)
            replies.extend(msgs)
            if any(kind == NLMSG_DONE for kind, _b, _f in msgs):
                break                       # dump 结束
            if not dump and msgs:
                break                       # 单条查询：一条应答就够
        return replies
    except Exception as exc:  # noqa: BLE001 —— netlink 出任何问题都只当「不支持」，不能拖垮探测
        _nl_fail(exc)
        return []
    finally:
        if sock is not None:
            try:
                sock.close()
            except OSError:
                pass


def _parse_neigh(payload: bytes):
    """解析 RTM_NEWNEIGH 载荷，返回 (IP, MAC, 状态位, ifindex)，兼容 IPv4/IPv6。"""
    if len(payload) < 12:
        return None
    family = payload[0]
    if family not in (socket.AF_INET, socket.AF_INET6, 0):
        return None
    ifindex, state = struct.unpack_from("=iH", payload, 4)
    ip, mac = "", ""
    offset = 12
    while offset + 4 <= len(payload):
        alen, akind = struct.unpack_from("=HH", payload, offset)
        if alen < 4:
            break
        body = payload[offset + 4:offset + alen]
        if akind == NDA_DST:
            if len(body) == 4:
                ip = socket.inet_ntoa(body)
            elif len(body) == 16:
                ip = socket.inet_ntop(socket.AF_INET6, body)
        elif akind == NDA_LLADDR and len(body) >= 6:
            mac = ":".join("%02x" % byte for byte in body[:6])
        offset += (alen + 3) & ~3
    if not ip:
        return None
    return ip, mac, state, ifindex


NEIGH_STATE_TEXT = {
    NUD_INCOMPLETE: "INCOMPLETE（已发出询问，无人应答）",
    NUD_REACHABLE: "REACHABLE（内核已确认在线）",
    NUD_STALE: "STALE（旧缓存，对方可能已关机）",
    NUD_DELAY: "DELAY（等待确认）",
    NUD_PROBE: "PROBE（正在重新探测）",
    NUD_FAILED: "FAILED（内核确认无人应答）",
}


def neigh_state_text(state: int) -> str:
    """把邻居状态位翻成人话，便于在面板上排查。"""
    if not state:
        return "无记录"
    for bit in (NUD_REACHABLE, NUD_FAILED, NUD_STALE, NUD_PROBE, NUD_DELAY, NUD_INCOMPLETE):
        if state & bit:
            return NEIGH_STATE_TEXT[bit]
    return "0x%x" % state


def neigh_dump() -> dict:
    """netlink dump 邻居表（相当于 `ip neigh show`）：{IP: (MAC, 状态位, ifindex)}。

    用 dump 而不是「单条查询」的原因：单条 RTM_GETNEIGH 必须带网卡序号，否则内核
    查不到（返回 ENOENT）；dump 会一次性返回所有网卡的邻居，HTTP 无权限也能用。
    """
    global HAS_NETLINK
    table = {}
    try:
        # AF_UNSPEC：一次取回 IPv4(ARP) + IPv6(NDP) 全部邻居条目
        payload = struct.pack("=BBHiHBB", 0, 0, 0, 0, 0, 0, 0)
        replies = _nl_request(RTM_GETNEIGH, payload, timeout=0.6, dump=True)
    except Exception as exc:  # noqa: BLE001
        _nl_fail(exc)
        HAS_NETLINK = False
        return table
    if not HAS_NETLINK:
        return table
    if not replies:
        # 完全没有应答：说明这个环境不允许 netlink，之后直接走 /proc 兜底
        HAS_NETLINK = False
        log("提示：当前环境不支持 netlink，邻居表改用 /proc/net/arp 读取")
        return table
    for kind, body, _flags in replies:
        if kind != RTM_NEWNEIGH:
            continue
        parsed = _parse_neigh(body)
        if parsed:
            table[parsed[0]] = (parsed[1], parsed[2], parsed[3])
    return table


def neigh_trigger(ip: str, ifindex: int) -> bool:
    """让内核「立刻」重新解析该 IP（IPv4 走 ARP，IPv6 走 NDP）。

    带 NTF_USE 的 RTM_GETNEIGH 会触发内核重新发询问：条目不是「已连接」状态时，
    内核马上探测，几毫秒内就能拿到真实结果——这样就不用死等内核默认的 5 秒延迟。
    """
    if not ifindex:
        return False
    try:
        family, addr, _zone = parse_ip(ip)
        sock_family = socket.AF_INET6 if family == 6 else socket.AF_INET
        payload = struct.pack("=BBHiHBB", sock_family, 0, 0, ifindex, 0, NTF_USE, 0)
        payload += _rtattr(NDA_DST, socket.inet_pton(sock_family, addr))
    except Exception as exc:  # noqa: BLE001
        _nl_fail(exc)
        return False
    return bool(_nl_request(RTM_GETNEIGH, payload, timeout=0.5))


def arp_poke(ip: str) -> bool:
    """向目标发一个 UDP 空包，触发内核立刻做 ARP / NDP 解析。"""
    family = parse_ip(ip)[0] or 4
    try:
        sock = socket.socket(socket.AF_INET6 if family == 6 else socket.AF_INET,
                             socket.SOCK_DGRAM)
        try:
            sock.sendto(b"\x00", socket_address(ip, 9))
        finally:
            sock.close()
        return True
    except OSError:
        return False


def arp_probe_detail(ip: str, timeout: float = ARP_TIMEOUT) -> dict:
    """同网段在线判定（严格）：只认内核确认「REACHABLE」的邻居。

    旧实现「ARP 表里有 MAC 就算在线」会把过期条目（STALE，对方关机后 MAC 还留着）
    误判成在线，所以现在必须等内核给出结果：
      · REACHABLE → 对方刚回应了 ARP → 在线
      · STALE / DELAY / PROBE 到超时仍未 REACHABLE → 不在线（宁可漏报，不可误报）
      · FAILED → 内核已确认无人应答 → 不在线
    全程不需要 root / CAP_NET_RAW：UDP 发包 + netlink 读邻居表即可（飞牛 / Docker 可用）。
    """
    info = {"online": False, "state": 0, "mac": "", "note": "", "family": 4}
    family, canonical, _zone = parse_ip(ip)
    if family:
        ip = canonical
        info["family"] = family
    if not ARP_SUPPORTED or not family:
        info["note"] = "不是可识别的 IPv4/IPv6 地址"
        return info
    if not in_lan(ip):
        info["note"] = "与 NAS 不在同一网段，%s 不适用" % neigh_name(ip)
        return info
    netlink = HAS_NETLINK
    if netlink:
        # netlink 只是「加速」，任何异常都不该让这一步失败，失败就回退 /proc/net/arp
        try:
            entry = neigh_dump().get(ip)
            netlink = HAS_NETLINK
            if entry and entry[0] and entry[1] & NUD_REACHABLE:
                info.update({"online": True, "state": entry[1], "mac": entry[0],
                             "note": "内核确认在线（%s）" % entry[0]})
                return info
            if entry:
                neigh_trigger(ip, entry[2])   # 不是新鲜状态 → 让内核立刻重新问一次
        except Exception as exc:  # noqa: BLE001
            _nl_fail(exc)
            netlink = False
    if not arp_poke(ip):               # 条目不存在时靠这个包触发 ARP
        info["note"] = "无法向该地址发送探测包"
        return info
    deadline = time.time() + timeout
    while True:
        mac = ""
        if netlink:
            entry = neigh_dump().get(ip)
            state = entry[1] if entry else 0
            mac = entry[0] if entry else ""
        elif family == 4:
            raw_mac, flags = arp_entries().get(ip, ("", 0))
            state = flags if raw_mac and raw_mac != ZERO_MAC else 0
            mac = raw_mac if state else ""
        else:
            state, mac = 0, ""   # IPv6 邻居表没有 /proc/net/arp 等价文件
        if state & NUD_REACHABLE:
            info.update({"online": True, "state": state, "mac": mac or "已确认",
                         "note": "内核确认在线" + ("（%s）" % mac if mac else "")})
            return info
        if state & NUD_FAILED:
            info.update({"state": state, "note": "内核确认无人应答（对方已关机）"})
            return info
        if time.time() >= deadline:
            if not netlink and family == 6:
                info["note"] = "netlink 不可用，无法读取 IPv6 邻居（NDP）状态"
            elif not netlink:
                info["note"] = "netlink 不可用，无法读取邻居状态（已回退 /proc/net/arp）"
            else:
                info["note"] = "邻居状态为 %s，未确认在线" % neigh_state_text(state)
            info["state"] = state
            return info
        # 0.25 秒看一眼就够（且每次都要 dump 一遍邻居表，太密反而更慢）
        time.sleep(0.25)


def arp_probe(ip: str, timeout: float = ARP_TIMEOUT) -> bool:
    """同网段在线判定，只返回结果。"""
    return arp_probe_detail(ip, timeout)["online"]


def icmp_usable(ip: str = "127.0.0.1") -> bool:
    """本机 ping（ICMP/ICMPv6）是否真的可用，按协议族分别缓存 5 分钟。"""
    if os.name == "nt":
        return True
    family = parse_ip(ip)[0] or 4
    key = "6" if family == 6 else "4"
    state = _ICMP_STATE.setdefault(key, {"checked": False, "ok": True, "at": 0.0})
    if state["checked"] and time.time() - state["at"] < 300:
        return state["ok"]
    ok = False
    target = "::1" if family == 6 else "127.0.0.1"
    try:
        proc = subprocess.run(["ping", "-6" if family == 6 else "-4", "-c", "1",
                               "-W", "1", target],
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              timeout=4, text=True, errors="ignore")
        ok = proc.returncode == 0 and "ttl=" in (proc.stdout or "").lower()
    except (OSError, ValueError, subprocess.SubprocessError):
        ok = False
    state.update({"checked": True, "ok": ok, "at": time.time()})
    if not ok and not _ICMP_WARNED["done"]:
        _ICMP_WARNED["done"] = True
        log("提示：本机 ping（ICMP/ICMPv6）不可用（缺少 ping 命令或 RAW socket 权限），"
            "在线检测改用 TCP + 局域网邻居探测")
    return ok


def ping_host(host: str, timeout: float = 2.0) -> bool:
    """ICMP / ICMPv6 兜底探测（严格判定）。

    注意：Windows 的 ping 在收到「Destination host unreachable / 无法访问目标主机」
    时退出码仍可能是 0，因此必须校验输出里是否真的出现 TTL（真实回包才有），
    否则不存在的 IP 会被误判成在线。
    """
    if not valid_host(host):
        return False
    flag = "-6" if is_ipv6(host) else "-4"
    if os.name == "nt":  # Windows ping 参数不同（便于本地调试，fnOS 走 Linux 分支）
        cmd = ["ping", flag, "-n", "1", "-w", str(int(timeout * 1000)), host]
    else:
        cmd = ["ping", flag, "-c", "1", "-W", str(max(1, int(timeout))), host]
    try:
        proc = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=timeout + 2.0,
            text=True,
            errors="ignore",
        )
    except (OSError, ValueError, subprocess.SubprocessError):
        return False
    if proc.returncode != 0:
        return False
    out = (proc.stdout or "").lower()
    for bad in ("unreachable", "无法访问", "timed out", "超时", "100% loss", "100% packet loss"):
        if bad in out:
            return False
    return "ttl=" in out


def dns_name_bytes(name: str) -> bytes:
    """把域名编成 DNS 报文里的 Name 字段。"""
    raw = b""
    for part in name.split("."):
        if not part:
            continue
        chunk = part.encode("utf-8")[:63]
        raw += bytes([len(chunk)]) + chunk
    return raw + b"\x00"


def _dns_read_name(data: bytes, offset: int):
    """解析 DNS 名称（支持压缩指针），返回 (名称, 新的偏移)。"""
    parts = []
    end = offset
    for _ in range(8):
        if offset >= len(data):
            break
        length = data[offset]
        if length & 0xC0 == 0xC0:  # 压缩指针
            pointer = ((length & 0x3F) << 8) | data[offset + 1]
            tail, _ = _dns_read_name(data, pointer)
            if tail:
                parts.append(tail)
            end = offset + 2
            break
        if length == 0:
            end = offset + 1
            break
        parts.append(data[offset + 1:offset + 1 + length].decode("utf-8", "ignore"))
        offset += 1 + length
        end = offset
    return ".".join(p for p in parts if p), end


def _dns_first_addr(data: bytes, want_ipv6: bool = False) -> str:
    """从 DNS / mDNS 报文中取出第一个 A / AAAA 记录。"""
    rtype_want, rdlen_want = (28, 16) if want_ipv6 else (1, 4)
    try:
        qcount, acount, ncount, ecount = struct.unpack(">HHHH", data[4:12])
        offset = 12
        for _ in range(qcount):
            _, offset = _dns_read_name(data, offset)
            offset += 4
        for _ in range(acount + ncount + ecount):
            _, offset = _dns_read_name(data, offset)
            if offset + 10 > len(data):
                return ""
            rtype, rclass, _ttl, rdlen = struct.unpack(">HHIH", data[offset:offset + 10])
            offset += 10
            if rtype == rtype_want and rclass == 1 and rdlen == rdlen_want \
                    and offset + rdlen <= len(data):
                if want_ipv6:
                    return socket.inet_ntop(socket.AF_INET6, data[offset:offset + rdlen])
                return socket.inet_ntoa(data[offset:offset + rdlen])
            offset += rdlen
    except (struct.error, IndexError, OSError):
        return ""
    return ""


def _dns_first_a(data: bytes) -> str:
    """兼容旧调用：取第一个 IPv4 地址。"""
    return _dns_first_addr(data, False)


def mdns_resolve(name: str, timeout: float = 1.5, ipv6: bool = False) -> str:
    """组播查询 <name>.local（IPv4 224.0.0.251 / IPv6 ff02::fb，不依赖 avahi）。"""
    qname = str(name or "").strip().lower()
    base = qname[:-6] if qname.endswith(".local") else qname
    if not base or not valid_host(base):
        return ""
    qname = base + ".local"
    qtype = 28 if ipv6 else 1
    packet = (b"\x00\x00\x00\x00\x00\x01\x00\x00\x00\x00\x00\x00"
              + dns_name_bytes(qname) + struct.pack(">HH", qtype, 1))
    try:
        sock = socket.socket(socket.AF_INET6 if ipv6 else socket.AF_INET, socket.SOCK_DGRAM)
        if ipv6:
            try:
                sock.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_MULTICAST_HOPS, 1)
            except OSError:
                pass
        sock.settimeout(timeout)  # 用 settimeout 而不是 SO_RCVTIMEO：跨 Linux / Windows 都正确
        try:
            sock.sendto(packet, (IPV6_MDNS if ipv6 else "224.0.0.251", 5353))
            deadline = time.time() + timeout
            while time.time() < deadline:
                try:
                    data, _addr = sock.recvfrom(2048)
                except socket.timeout:
                    break
                if data[:2] == b"\x00\x00":  # mDNS 报文的事务 ID 必须为 0
                    ip = _dns_first_addr(data, ipv6)
                    if ip:
                        return ip
        finally:
            sock.close()
    except OSError:
        return ""
    return ""


def _nbns_ip(data: bytes) -> str:
    """从 NetBIOS 名称查询应答里取出第一个 IPv4。"""
    if len(data) < 16 or data[:2] != b"\x12\x34":
        return ""
    flags = struct.unpack(">H", data[2:4])[0]
    if not flags & 0x8000 or flags & 0x000F:   # 非应答 / 返回错误
        return ""
    qcount, acount = struct.unpack(">HH", data[4:8])
    offset = 12
    try:
        for _ in range(qcount):
            while offset < len(data) and data[offset] != 0x00:
                offset += 1
            offset += 5
        for _ in range(acount):
            while offset < len(data) and data[offset] != 0x00:
                offset += 1
            offset += 1
            if offset + 10 > len(data):
                break
            rtype, _rclass, _ttl, rdlen = struct.unpack(">HHIH", data[offset:offset + 10])
            offset += 10
            if rtype == 0x0020 and rdlen == 6 and offset + 6 <= len(data):
                return socket.inet_ntoa(data[offset + 2:offset + 6])
            offset += rdlen
    except struct.error:
        return ""
    return ""


def nbns_resolve(name: str, timeout: float = 1.5) -> str:
    """NetBIOS 名称查询（UDP 137），用于没有 DNS 时解析 Windows 主机名。

    Windows 能直接解析局域网里的「DESKTOP-XXX」这类名字，Linux / fnOS 默认不行，
    这正是「Windows 上正常、NAS 上显示离线」的常见原因之一。
    """
    short = (name or "").split(".")[0].upper()[:15]
    if not short:
        return ""
    encoded = b""
    for char in short.ljust(15, " ") + "\x00":   # 15 字符 + 类型字节
        raw = ord(char)
        encoded += bytes([0x41 + (raw >> 4), 0x41 + (raw & 0x0F)])
    packet = (struct.pack(">HHHHHH", 0x1234, 0x0110, 1, 0, 0, 0)
              + encoded + b"\x00" + struct.pack(">HH", 0x0020, 0x0001))
    targets = ["255.255.255.255"]
    for item in list_network_interfaces():
        broad = (item.get("broadcast")
                 or guess_broadcast(item.get("address") or "", item.get("netmask") or ""))
        if broad and broad not in targets:
            targets.append(broad)
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        sock.settimeout(timeout)
        try:
            for target in targets[:3]:
                try:
                    sock.sendto(packet, (target, 137))
                except OSError:
                    continue
            deadline = time.time() + timeout
            while time.time() < deadline:
                try:
                    data, _addr = sock.recvfrom(2048)
                except socket.timeout:
                    break
                ip = _nbns_ip(data)
                if ip:
                    return ip
        finally:
            sock.close()
    except OSError:
        return ""
    return ""


def resolve_hosts(host: str) -> list:
    """把「检测主机」解析为 IP 列表：字面量直接用，主机名按 DNS → mDNS → NetBIOS 依次尝试。

    同时返回 IPv4 与 IPv6（IPv4 优先以保持原有行为）；IPv6 字面量保留 %zone。
    """
    host = str(host or "").strip()
    if not host:
        return []
    family, addr, zone = parse_ip(host)
    if family:
        return [addr + (("%" + zone) if zone else "")]
    ips4, ips6 = [], []
    try:
        for info in socket.getaddrinfo(host, None):
            ip = info[4][0]
            fam = parse_ip(ip)[0]
            bucket = ips6 if fam == 6 else ips4
            if ip not in bucket:
                bucket.append(ip)
    except OSError:
        pass
    ips = ips4 + ips6
    if not ips:
        ip = mdns_resolve(host)
        if ip:
            ips.append(ip)
    if not ips:
        ip = mdns_resolve(host, ipv6=True)
        if ip:
            ips.append(ip)
    if not ips:
        ip = nbns_resolve(host)
        if ip:
            ips.append(ip)
    return ips[:3]


def resolve_ipv4(host: str) -> list:
    """兼容旧调用：现在会同时返回 IPv4 / IPv6。"""
    return resolve_hosts(host)


def tcp_check(ip: str, port: int, timeout: float = 1.2) -> bool:
    """端口是否有服务在监听。"""
    return tcp_handshake(ip, port, timeout) == "open"


# 握手结果：open（端口有服务）> refused（对方回了 RST，同样说明设备活着）> unreachable > timeout
TCP_RESULT_ORDER = {"open": 0, "refused": 1, "unreachable": 2, "timeout": 3}
TCP_NOTE = {
    "open": "端口有服务监听 → 设备在线",
    "refused": "设备有响应（该端口没有服务）→ 设备在线",
    "unreachable": "网络不可达（对方不在线或路由不通）",
    "timeout": "没有任何回应（可能已关机，也可能被防火墙静默丢弃）",
}


def tcp_handshake(ip: str, port: int, timeout: float = 1.2) -> str:
    """TCP 握手测试：判断设备是否在线最可靠的一步，不需要任何特权。

    关键点：**对方回 RST 也算在线**。一台开机的主机收到 SYN 后，即使端口没服务
    也会回一个 RST，所以随便挑一个端口就能测活，不必依赖 SSH / 共享目录等特定端口。

    返回：
      open        端口有服务在监听 —— 在线
      refused     对方回了 RST —— 设备在线，只是这个端口没人监听
      unreachable 内核直接报不可达（EHOSTUNREACH 等）—— 判定不在线
      timeout     没有任何回应 —— 不确定（可能关机，也可能被防火墙静默丢弃）
    """
    if not ip or not port:
        return "timeout"
    sock = None
    try:
        sock = socket.create_connection((ip, int(port)), timeout=timeout)
        return "open"
    except (ConnectionRefusedError, ConnectionResetError):
        return "refused"
    except OSError as exc:
        code = getattr(exc, "errno", None)
        if code in (errno.ECONNREFUSED, errno.ECONNRESET):
            return "refused"
        if code in (errno.EHOSTUNREACH, errno.ENETUNREACH, errno.EHOSTDOWN):
            return "unreachable"
        return "timeout"
    finally:
        if sock is not None:
            try:
                sock.close()
            except OSError:
                pass


def tcp_probe(ip: str, ports, timeout: float = 1.2) -> dict:
    """并发握手多个端口，返回 {端口: 结果}（并发是为了别把刷新拖慢）。"""
    cleaned = []
    for item in ports or []:
        try:
            num = int(item or 0)
        except (TypeError, ValueError):
            continue
        if 0 < num <= 65535 and num not in cleaned:
            cleaned.append(num)
    if not cleaned:
        return {}
    results = {}
    lock = threading.Lock()

    def work(port_num):
        outcome = tcp_handshake(ip, port_num, timeout)
        with lock:
            results[port_num] = outcome

    threads = [threading.Thread(target=work, args=(p,), daemon=True) for p in cleaned]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout + 1.0)
    return results


def normalize_mac(value) -> str:
    """把 MAC 统一成 aa:bb:cc:dd:ee:ff，便于比较。"""
    raw = re.sub(r"[^0-9a-fA-F]", "", str(value or ""))
    if len(raw) != 12:
        return ""
    return ":".join(raw[i:i + 2].lower() for i in range(0, 12, 2))


def mac_check_note(ip: str, expect_mac: str) -> dict:
    """刚 TCP 连通时邻居表必定是新鲜的，用它核对「这个 IP 现在到底是谁的」。

    防止 DHCP 把 IP 分给了别的设备时，仍按老配置显示在线。
    """
    expected = normalize_mac(expect_mac)
    if not expected or not HAS_NETLINK or not in_lan(ip):
        return {}
    info = arp_probe_detail(ip, timeout=0.8)
    seen = normalize_mac(info.get("mac"))
    if seen and seen != expected:
        return {"step": "mac", "ip": ip, "ok": False, "mac": seen,
                "note": "该 IP 当前是 %s 在用，与按钮里配置的 %s 不一致（可能被其它设备占用或换过网卡）"
                        % (seen, expected)}
    if seen:
        return {"step": "mac", "ip": ip, "ok": True, "mac": seen, "note": "MAC 与配置一致"}
    return {}


def device_probe_ports(device: dict) -> list:
    """确定在线检测要试的端口：手动「检测端口」→ SSH 端口。

    配了 SSH 远程关机的设备，SSH 端口（默认 22）只要开着，就说明机器是开机的，
    这是判断在线最准、最快的方式（TCP 握手不会像 ARP 那样受过期缓存影响）。
    """
    ports = []

    def add(value):
        try:
            num = int(value or 0)
        except (TypeError, ValueError):
            return
        if 0 < num <= 65535 and num not in ports:
            ports.append(num)

    add(device.get("probePort"))
    add(device.get("sshPort") or 22)
    for extra in GENERIC_PROBE_PORTS:   # 兜底端口：只要对方回一个 RST 就能确认在线
        add(extra)
    return ports


def probe_detail(host: str, ports=None, timeout: float = 1.2, mode: str = "auto",
                 port=None, expect_mac=None, deep: bool = False, budget: float = 0) -> dict:
    """完整探测，返回结果与每一步细节（方便排查状态不对的原因）。

    mode: auto（候选端口 TCP 握手 → 局域网 ARP → ICMP ping）/ tcp / arp / ping
    ports: 候选端口列表；port 为单个端口的兼容写法
    expect_mac: 按钮里配置的 MAC，用于核对这个 IP 现在是不是那台机器
    deep: 深度确认（ARP 多等一会儿，让内核把 ARP 探测跑完），手动刷新状态时开启
    budget: 整台设备的时间预算（秒），超过就跳过剩余步骤，保证一定给出结论
    """
    detail = {"online": False, "method": "", "ip": "", "port": 0, "mode": "",
              "note": "", "steps": []}
    steps = detail["steps"]
    host = str(host or "").strip()
    mode = str(mode or "auto").lower()
    if mode not in ("auto", "tcp", "arp", "ping"):
        mode = "auto"
    detail["mode"] = mode

    candidates = []
    for item in list(ports or []) + [port]:
        try:
            num = int(item or 0)
        except (TypeError, ValueError):
            continue
        if 0 < num <= 65535 and num not in candidates:
            candidates.append(num)
    detail["ports"] = candidates

    if not host:
        steps.append({"step": "host", "ok": False, "note": "未填写检测主机"})
        detail["note"] = "未填写检测主机"
        return detail

    ips = resolve_hosts(host)
    if not ips:
        steps.append({"step": "resolve", "ok": False, "note": "主机名无法解析，建议改用 IP 地址"})
        detail["note"] = "主机名无法解析"
        return detail
    detail["ip"] = ips[0]
    detail["family"] = parse_ip(ips[0])[0]

    # 整台设备的预算：到点就跳过剩下的步骤，宁可少一步也不能一直不给结论
    try:
        budget = float(budget or 0)
    except (TypeError, ValueError):
        budget = 0.0
    if budget <= 0:
        budget = PROBE_BUDGET_DEEP if deep else PROBE_BUDGET_FAST
    deadline = time.time() + budget

    for ip in ips:
        if mode in ("auto", "tcp"):
            if not candidates:
                steps.append({"step": "tcp", "ip": ip, "ok": False, "skip": True,
                              "note": "未设置检测端口"})
            outcomes = tcp_probe(ip, candidates, timeout)
            best_port, best = 0, "timeout"
            for port_num in candidates:
                outcome = outcomes.get(port_num, "timeout")
                steps.append({"step": "tcp", "ip": ip, "port": port_num,
                              "ok": outcome in ("open", "refused"),
                              "result": outcome, "note": TCP_NOTE.get(outcome, "")})
                if TCP_RESULT_ORDER.get(outcome, 9) < TCP_RESULT_ORDER.get(best, 9):
                    best, best_port = outcome, port_num
            if best in ("open", "refused"):
                note = mac_check_note(ip, expect_mac)
                if note:
                    steps.append(note)
                detail.update({"online": True, "method": "tcp", "ip": ip, "port": best_port,
                               "note": TCP_NOTE.get(best, "")})
                return detail
        if mode in ("auto", "arp"):
            neigh = neigh_name(ip).lower()   # IPv4 = arp，IPv6 = ndp
            if not ARP_SUPPORTED:
                steps.append({"step": neigh, "ip": ip, "ok": False, "skip": True,
                              "note": "邻居探测仅在 Linux（飞牛 / NAS）环境可用"})
            elif not in_lan(ip):
                steps.append({"step": neigh, "ip": ip, "ok": False, "skip": True,
                              "note": "不在同一局域网，跳过"})
            else:
                # 等内核把邻居解析跑完，但不能超过整台设备的预算
                wait = min(ARP_TIMEOUT_DEEP if deep else ARP_TIMEOUT,
                           max(0.4, deadline - time.time()))
                arp_info = arp_probe_detail(ip, timeout=wait)
                steps.append({"step": neigh, "ip": ip, "ok": arp_info["online"],
                              "mac": arp_info.get("mac") or "",
                              "state": arp_info.get("state") or 0,
                              "note": arp_info["note"]})
                if arp_info["online"]:
                    detail.update({"online": True, "method": neigh, "ip": ip,
                                   "note": arp_info["note"]})
                    return detail
        if mode in ("auto", "ping"):
            if not icmp_usable(ip):
                steps.append({"step": "ping", "ip": ip, "ok": False, "skip": True,
                              "note": "本机 ICMP 不可用（缺 ping 或权限），已跳过"})
            elif time.time() >= deadline:
                steps.append({"step": "ping", "ip": ip, "ok": False, "skip": True,
                              "note": "时间预算已用完，跳过 ICMP ping"})
            else:
                ok = ping_host(ip)
                icmp_label = "ICMPv6" if is_ipv6(ip) else "ICMP"
                steps.append({"step": "ping", "ip": ip, "ok": ok,
                              "note": "对方已回应 %s → 在线" % icmp_label if ok
                                      else "对方未回应 %s（可能已关机或禁 ping）" % icmp_label})
                if ok:
                    detail.update({"online": True, "method": "ping", "ip": ip,
                                   "note": "已回应 " + icmp_label})
                    return detail
    if time.time() >= deadline:
        steps.append({"step": "budget", "ok": False, "skip": True,
                      "note": "已用完 %.0f 秒时间预算，结论基于已跑完的步骤" % budget})
    detail["note"] = probe_summary(detail)
    return detail


def probe_payload(info: dict) -> dict:
    """探测结果 -> 给前端的精简结构（含每一步细节）。"""
    return {"online": info["online"], "method": info["method"],
            "port": info.get("port") or 0, "ip": info.get("ip") or "",
            "note": info.get("note") or probe_summary(info),
            "steps": info.get("steps") or []}


def probe_summary(info: dict) -> str:
    """把探测结果压缩成一句话，供磁贴 / 提示展示。"""
    if info.get("online"):
        label = {"tcp": "TCP", "arp": "ARP", "ndp": "NDP", "ping": "PING"}.get(
            info.get("method") or "", "已确认")
        port = info.get("port") or 0
        return "%s 在线%s" % (label, " · 端口 %d" % port if port else "")
    steps = info.get("steps") or []
    # 优先用「真正试过但失败」的一步；被跳过的步骤（缺权限等）只作为兜底说明
    failed = [s for s in steps if not s.get("ok") and s.get("note") and not s.get("skip")]
    if not failed:
        failed = [s for s in steps if s.get("note") and s.get("skip")]
    if failed:
        last = failed[-1]
        return "%s：%s" % (str(last.get("step") or "").upper(), last.get("note"))
    return "未确认在线"


def probe_host(host: str, port: int = 0, timeout: float = 1.2, mode: str = "auto",
               ports=None):
    """探测主机是否在线，返回 (是否在线, 探测方式 tcp / arp / ping / "")。"""
    info = probe_detail(host, ports=ports, port=port, timeout=timeout, mode=mode)
    return info["online"], info["method"]


# --------------------------------------------------------------------------- #
# 远程关机（SSH）
# --------------------------------------------------------------------------- #
SSH_USER_RE = re.compile(r"^[A-Za-z0-9._\-]{1,32}$")
IS_WINDOWS = os.name == "nt"
# Windows 下 ssh 无法直接执行 .sh，改用 .bat（OpenSSH for Windows 支持 SSH_ASKPASS）
ASKPASS_NAME = "shanyu-askpass.bat" if IS_WINDOWS else "shanyu-askpass.sh"
ASKPASS_BODY = ("@echo off\r\necho %SHANYU_SSH_PASSWORD%\r\n" if IS_WINDOWS
                else "#!/bin/sh\nprintf '%s\\n' \"$SHANYU_SSH_PASSWORD\"\n")


def ensure_askpass_helper(directory: str) -> str:
    """没有 sshpass 时，用 SSH_ASKPASS 机制喂密码（密码走环境变量，不暴露在命令行）。"""
    path = os.path.join(directory, ASKPASS_NAME)
    try:
        os.makedirs(directory, exist_ok=True)
        current = ""
        if os.path.isfile(path):
            with open(path, "r", encoding="utf-8") as fh:
                current = fh.read()
        if current != ASKPASS_BODY:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(ASKPASS_BODY)
            os.chmod(path, 0o700)
        return path
    except OSError:
        return ""


def ssh_run(host: str, port: int, user: str, password: str, command: str,
            workdir: str, timeout: int = 25) -> dict:
    """通过系统 ssh 在远端执行一条命令，返回 {ok, code, stdout, stderr, argv/method}。"""
    host = str(host or "").strip()
    if not valid_host(host):
        raise ValueError("主机地址不合法（IPv6 可写 2001:db8::1 或 [2001:db8::1]）")
    if not SSH_USER_RE.match(user or ""):
        raise ValueError("SSH 用户名不合法（只允许字母数字 . _ -）")
    try:
        port = int(port or 22)
    except (TypeError, ValueError):
        port = 22
    if not (0 < port <= 65535):
        raise ValueError("SSH 端口不合法")
    if not command or len(command) > 500:
        raise ValueError("关机命令为空或过长")

    null_dev = "NUL" if IS_WINDOWS else "/dev/null"
    args = [
        "ssh",
        "-6" if is_ipv6(host) else "-4",
        "-p", str(port),
        "-o", "StrictHostKeyChecking=no",
        "-o", "UserKnownHostsFile=%s" % null_dev,
        "-o", "GlobalKnownHostsFile=%s" % null_dev,
        "-o", "ConnectTimeout=8",
        "-o", "NumberOfPasswordPrompts=1",
        "-o", "LogLevel=ERROR",
    ]
    if password:
        args += ["-o", "PubkeyAuthentication=no",
                 "-o", "PreferredAuthentications=password,keyboard-interactive"]
    # OpenSSH 的 user@host 形式里，IPv6 必须加方括号；zone 名保留给链路本地地址
    args += ["%s@%s" % (user, display_host(host)), command]

    env = dict(os.environ)
    method = "key"
    argv = list(args)
    if password:
        sshpass = shutil.which("sshpass")
        if sshpass:
            method = "sshpass"
            env["SSHPASS"] = password
            argv = [sshpass, "-e"] + args
        else:
            helper = ensure_askpass_helper(workdir)
            if not helper:
                raise RuntimeError("未找到 sshpass，且无法创建 SSH_ASKPASS 辅助脚本")
            method = "askpass"
            env["SHANYU_SSH_PASSWORD"] = password
            env["SSH_ASKPASS"] = helper
            env["SSH_ASKPASS_REQUIRE"] = "force"
            env["DISPLAY"] = env.get("DISPLAY") or ":0"
            if shutil.which("setsid"):
                argv = ["setsid", "-w"] + args
    else:
        env["SSH_ASKPASS_REQUIRE"] = "never"

    try:
        proc = subprocess.run(argv, env=env, stdin=subprocess.DEVNULL,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              timeout=timeout, text=True, errors="ignore")
    except subprocess.TimeoutExpired:
        return {"ok": False, "code": -1, "method": method,
                "stdout": "", "stderr": "SSH 执行超时（%d 秒）" % timeout}
    except OSError as exc:
        return {"ok": False, "code": -1, "method": method, "stdout": "", "stderr": str(exc)}

    stdout = (proc.stdout or "").strip()[:2000]
    stderr = (proc.stderr or "").strip()[:2000]
    return {"ok": proc.returncode == 0, "code": proc.returncode, "method": method,
            "stdout": stdout, "stderr": stderr}


def _ioctl_ip(ifname: str, opcode: int) -> str:
    if fcntl is None:
        return ""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            buf = fcntl.ioctl(sock.fileno(), opcode, struct.pack("256s", ifname[:15].encode()))
            return socket.inet_ntoa(buf[20:24])
        finally:
            sock.close()
    except OSError:
        return ""


def _fallback_interfaces() -> list:
    """非 Linux 环境（如本地调试）下的简易网卡列表，含 IPv4 / IPv6。"""
    result = []
    seen = set()
    for family, label, broad in ((socket.AF_INET, "ipv4", "255.255.255.255"),
                                 (socket.AF_INET6, "ipv6", IPV6_ALL_NODES)):
        try:
            for info in socket.getaddrinfo(socket.gethostname(), None, family):
                ip = info[4][0]
                if (family == socket.AF_INET and ip.startswith("127.")) \
                        or (family == socket.AF_INET6 and ip == "::1") or ip in seen:
                    continue
                seen.add(ip)
                result.append({"name": "local", "address": ip, "broadcast": broad,
                               "netmask": "", "family": label})
        except OSError:
            pass
    return result


def _ipv6_interfaces() -> list:
    """读 /proc/net/if_inet6 列出 IPv6 地址；IPv6 用 ff02::1 组播代替广播。"""
    result = []
    try:
        with open("/proc/net/if_inet6", "r", encoding="utf-8", errors="ignore") as fh:
            for line in fh:
                cols = line.split()
                if len(cols) < 6:
                    continue
                try:
                    addr = socket.inet_ntop(socket.AF_INET6, bytes.fromhex(cols[0]))
                    prefix = int(cols[2], 16)
                except (OSError, ValueError):
                    continue
                if addr == "::1":
                    continue
                name = cols[5]
                result.append({
                    "name": name,
                    "address": addr,
                    "broadcast": "%s%%%s" % (IPV6_ALL_NODES, name),
                    "netmask": str(prefix),
                    "family": "ipv6",
                    "scope": cols[3],
                })
    except OSError:
        pass
    return result


def list_network_interfaces() -> list:
    """枚举本机网卡：IPv4（IP / 广播 / 掩码）+ IPv6（地址 / 前缀 / ff02::1）。"""
    result = []
    try:
        with open("/proc/net/dev", "r", encoding="utf-8", errors="ignore") as fh:
            lines = fh.readlines()[2:]
    except OSError:
        return _fallback_interfaces()
    for line in lines:
        name = line.split(":")[0].strip()
        if not name or name == "lo":
            continue
        ip = _ioctl_ip(name, SIOCGIFADDR)
        if not ip or ip.startswith("127."):
            continue
        result.append({
            "name": name,
            "address": ip,
            "broadcast": _ioctl_ip(name, SIOCGIFBRDADDR),
            "netmask": _ioctl_ip(name, SIOCGIFNETMASK),
            "family": "ipv4",
        })
    return result + _ipv6_interfaces()


def guess_broadcast(ip: str, netmask: str) -> str:
    """根据 IP 与掩码推算广播地址；IPv6 返回链路本地全节点组播地址。"""
    family, addr, zone = parse_ip(ip)
    if family == 6:
        return "%s%%%s" % (IPV6_ALL_NODES, zone) if zone else IPV6_ALL_NODES
    try:
        ip_n = struct.unpack("!I", socket.inet_aton(ip))[0]
        mask_n = struct.unpack("!I", socket.inet_aton(netmask))[0]
        return socket.inet_ntoa(struct.pack("!I", (ip_n & mask_n) | (~mask_n & 0xFFFFFFFF)))
    except OSError:
        return ""


# --------------------------------------------------------------------------- #
# 数据存储
# --------------------------------------------------------------------------- #
DEFAULT_SETTINGS = {
    "theme": "auto",
    "defaultBroadcast": "255.255.255.255",
    "defaultPort": 9,
    "defaultRepeat": 1,
    "probeEnabled": True,
    "confirmBeforeWake": False,
    "columns": 0,
    # 自定义分组顺序（分组名列表，决定上方分组按钮的排列）
    "roomOrder": [],
    # 设备令牌：开发板（ESP32 等）上报数据时使用，不依赖登录会话
    "deviceToken": "",
}

MAX_ROOMS = 40


def clean_room(value) -> str:
    """分组名清洗：去空白、限制长度。"""
    text = re.sub(r"\s+", " ", str(value or "").replace("\x00", "")).strip()
    return text[:24]


def clean_room_list(value) -> list:
    rooms, seen = [], set()
    if isinstance(value, (list, tuple)):
        for item in value:
            name = clean_room(item)
            if name and name not in seen:
                seen.add(name)
                rooms.append(name)
    return rooms[:MAX_ROOMS]

DEVICE_FIELDS = (
    "name", "icon", "color", "room", "mode", "mac", "broadcast", "port",
    "repeat", "secureon", "payload", "host", "probePort", "probeMode", "note",
    # 远程关机（SSH）
    "osType", "sshPort", "sshUser", "sshPassword", "sshCommand",
)

# 常见系统的关机指令预设（{PASSWORD} 会被替换为当前设备的 SSH 密码）
SHUTDOWN_PRESETS = [
    {"id": "windows", "label": "Windows 10 / 11 / Server",
     "command": "shutdown /s /t 0 /f",
     "note": "需在目标机开启 OpenSSH Server（设置 → 应用 → 可选功能）"},
    {"id": "linux", "label": "Linux（root 登录）",
     "command": "shutdown -h now", "note": "使用 root 或已授权的账号"},
    {"id": "linux_sudo", "label": "Linux / Ubuntu / Debian（sudo）",
     "command": "echo {PASSWORD} | sudo -S -p '' shutdown -h now",
     "note": "普通用户 + sudo，密码由面板下发"},
    {"id": "macos", "label": "macOS",
     "command": "echo {PASSWORD} | sudo -S -p '' shutdown -h now",
     "note": "需先在「系统设置 → 通用 → 共享」开启远程登录"},
    {"id": "synology", "label": "群晖 Synology DSM",
     "command": "echo {PASSWORD} | sudo -S -p '' synoshutdown -s",
     "note": "DSM 需开启 SSH 服务（控制面板 → 终端机和 SNMP）"},
    {"id": "qnap", "label": "威联通 QNAP QTS",
     "command": "echo {PASSWORD} | sudo -S -p '' poweroff", "note": "QTS 需在控制台开启 SSH"},
    {"id": "truenas", "label": "TrueNAS SCALE / CORE",
     "command": "echo {PASSWORD} | sudo -S -p '' shutdown -h now", "note": "需开启 SSH 服务"},
    {"id": "unraid", "label": "Unraid",
     "command": "powerdown -r", "note": "需安装 Unraid 的 powerdown 插件；未安装可改用 shutdown -h now"},
    {"id": "openwrt", "label": "OpenWrt / 路由器固件",
     "command": "poweroff", "note": "部分固件用 halt"},
    {"id": "pve", "label": "Proxmox VE",
     "command": "echo {PASSWORD} | sudo -S -p '' shutdown -h now", "note": "PVE 建议用 root（无需 sudo）"},
    {"id": "esxi", "label": "VMware ESXi",
     "command": "esxcli system shutdown poweroff -d 10 -r ShanYuCollection",
     "note": "需在 ESXi 主机客户端开启 SSH"},
    {"id": "freenas", "label": "FreeBSD / FreeNAS",
     "command": "echo {PASSWORD} | sudo -S -p '' shutdown -p now", "note": ""},
    {"id": "custom", "label": "自定义命令", "command": "", "note": "自行填写远端 shell 命令"},
]


def default_data() -> dict:
    return {
        "version": DATA_VERSION,
        "settings": dict(DEFAULT_SETTINGS),
        "devices": [
            {
                "id": uuid.uuid4().hex[:12],
                "name": "我的主机",
                "icon": "🖥️",
                "color": "#4f7cff",
                "room": "默认",
                "mode": "wol",
                "mac": DEFAULT_MAC,
                "broadcast": "255.255.255.255",
                "port": 9,
                "repeat": 1,
                "secureon": "",
                "payload": "",
                "host": "",
                "probePort": 0,
                "note": "示例按钮：点击即可广播唤醒魔术包",
                "createdAt": now_str(),
                "updatedAt": now_str(),
            }
        ],
        "updatedAt": now_str(),
    }


class Store:
    """线程安全的 JSON 数据存储（原子写入）。"""

    def __init__(self, path: str):
        self.path = path
        self.lock = threading.RLock()
        self.data = self._load()

    def _load(self) -> dict:
        os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)
        if os.path.isfile(self.path):
            try:
                with open(self.path, "r", encoding="utf-8") as fh:
                    data = json.load(fh)
                if isinstance(data, dict) and isinstance(data.get("devices"), list):
                    data.setdefault("settings", dict(DEFAULT_SETTINGS))
                    data.setdefault("version", DATA_VERSION)
                    if not str(data["settings"].get("deviceToken") or "").strip():
                        # 首次运行自动生成设备令牌，供开发板上报使用
                        data["settings"]["deviceToken"] = secrets.token_urlsafe(24)
                        self._write(data)
                    return data
                log("数据文件结构异常，将重新初始化")
            except (ValueError, OSError) as exc:
                log("读取数据文件失败：%s" % exc)
        data = default_data()
        self._write(data)
        return data

    def _write(self, data: dict) -> None:
        tmp = "%s.tmp.%d" % (self.path, os.getpid())
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(data, fh, ensure_ascii=False, indent=2)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, self.path)

    def snapshot(self) -> dict:
        with self.lock:
            return json.loads(json.dumps(self.data))

    def save(self) -> dict:
        with self.lock:
            self.data["updatedAt"] = now_str()
            self._write(self.data)
            return json.loads(json.dumps(self.data))

    def get_settings(self) -> dict:
        with self.lock:
            settings = dict(DEFAULT_SETTINGS)
            settings.update(self.data.get("settings") or {})
            settings["roomOrder"] = clean_room_list(settings.get("roomOrder"))
            return settings

    def update_settings(self, patch: dict) -> dict:
        with self.lock:
            settings = dict(DEFAULT_SETTINGS)
            settings.update(self.data.get("settings") or {})
            for key, value in (patch or {}).items():
                if key not in DEFAULT_SETTINGS:
                    continue
                if key == "roomOrder":
                    settings[key] = clean_room_list(value)
                else:
                    settings[key] = value
            self.data["settings"] = settings
            self.data["updatedAt"] = now_str()
            self._write(self.data)
            return dict(settings)

    def apply_rooms(self, payload: dict) -> dict:
        """一次性应用分组改名 / 删除 / 排序，并同步到各按钮的 room 字段。"""
        payload = payload if isinstance(payload, dict) else {}
        order = clean_room_list(payload.get("order"))
        renames = {}
        for src, dst in (payload.get("renames") or {}).items():
            old, new = clean_room(src), clean_room(dst)
            if old and new and old != new:
                renames[old] = new
        deleted = set()
        for item in payload.get("deleted") or []:
            name = clean_room(item)
            if name:
                deleted.add(name)
        with self.lock:
            devices = self.data.get("devices") or []
            for device in devices:
                room = clean_room(device.get("room")) or "默认"
                if room in deleted:
                    room = "默认"
                elif room in renames:
                    room = renames[room]
                device["room"] = room
            used = clean_room_list([d.get("room") for d in devices])
            merged = clean_room_list(order + used)
            settings = dict(DEFAULT_SETTINGS)
            settings.update(self.data.get("settings") or {})
            settings["roomOrder"] = merged
            self.data["settings"] = settings
            self.data["updatedAt"] = now_str()
            self._write(self.data)
            return self.snapshot()

    def list_devices(self) -> list:
        with self.lock:
            return json.loads(json.dumps(self.data.get("devices") or []))

    def find_device(self, device_id: str):
        with self.lock:
            for device in self.data.get("devices") or []:
                if device.get("id") == device_id:
                    return json.loads(json.dumps(device))
        return None

    def create_device(self, payload: dict) -> dict:
        with self.lock:
            device = self._sanitize(payload, new=True)
            device["id"] = uuid.uuid4().hex[:12]
            device["createdAt"] = now_str()
            device["updatedAt"] = now_str()
            self.data.setdefault("devices", []).append(device)
            self.data["updatedAt"] = now_str()
            self._write(self.data)
            return json.loads(json.dumps(device))

    def update_device(self, device_id: str, payload: dict):
        with self.lock:
            for index, device in enumerate(self.data.get("devices") or []):
                if device.get("id") == device_id:
                    merged = dict(device)
                    merged.update(payload or {})
                    merged["id"] = device_id
                    merged["createdAt"] = device.get("createdAt", now_str())
                    merged["updatedAt"] = now_str()
                    merged = self._sanitize(merged, new=False)
                    merged["id"] = device_id
                    merged["updatedAt"] = now_str()
                    self.data["devices"][index] = merged
                    self.data["updatedAt"] = now_str()
                    self._write(self.data)
                    return json.loads(json.dumps(merged))
        return None

    def delete_device(self, device_id: str) -> bool:
        with self.lock:
            devices = self.data.get("devices") or []
            left = [d for d in devices if d.get("id") != device_id]
            if len(left) == len(devices):
                return False
            self.data["devices"] = left
            self.data["updatedAt"] = now_str()
            self._write(self.data)
            return True

    def reorder(self, ids: list) -> list:
        with self.lock:
            devices = self.data.get("devices") or []
            table = {d.get("id"): d for d in devices}
            ordered = [table[i] for i in ids if i in table]
            for d in devices:
                if d not in ordered:
                    ordered.append(d)
            self.data["devices"] = ordered
            self.data["updatedAt"] = now_str()
            self._write(self.data)
            return json.loads(json.dumps(ordered))

    def replace_all(self, data: dict) -> dict:
        with self.lock:
            devices = data.get("devices") or []
            clean = [self._sanitize(d, new=True) for d in devices if isinstance(d, dict)]
            for d in clean:
                d.setdefault("id", uuid.uuid4().hex[:12])
                d.setdefault("createdAt", now_str())
                d.setdefault("updatedAt", now_str())
            self.data["devices"] = clean
            if isinstance(data.get("settings"), dict):
                settings = dict(DEFAULT_SETTINGS)
                settings.update(data["settings"])
                settings["roomOrder"] = clean_room_list(settings.get("roomOrder"))
                self.data["settings"] = settings
            self.data["updatedAt"] = now_str()
            self._write(self.data)
            return self.snapshot()

    @staticmethod
    def _sanitize(payload: dict, new: bool = True) -> dict:
        src = payload if isinstance(payload, dict) else {}
        device = {key: src.get(key) for key in DEVICE_FIELDS}
        device["name"] = (str(device.get("name") or "").strip())[:40] or "未命名按钮"
        device["icon"] = (str(device.get("icon") or "").strip())[:8] or "🔌"
        device["color"] = (str(device.get("color") or "").strip())[:16] or "#4f7cff"
        device["room"] = (str(device.get("room") or "").strip())[:24] or "默认"
        device["mode"] = "raw" if str(device.get("mode") or "").lower() == "raw" else "wol"
        device["mac"] = normalize_mac(str(device.get("mac") or ""))
        device["broadcast"] = str(device.get("broadcast") or "255.255.255.255").strip()[:128]
        if device["broadcast"] and not is_ip_literal(device["broadcast"]):
            raise ValueError("广播地址必须是合法的 IPv4/IPv6 地址（如 255.255.255.255 或 ff02::1）")
        device["secureon"] = str(device.get("secureon") or "").strip()
        device["payload"] = str(device.get("payload") or "").strip()
        device["host"] = str(device.get("host") or "").strip()[:128]
        if device["host"] and not valid_host(device["host"]):
            raise ValueError("检测主机 / SSH 主机地址不合法")
        device["note"] = (str(device.get("note") or "").strip())[:120]

        def _int(value, default, low, high):
            try:
                num = int(value)
            except (TypeError, ValueError):
                return default
            return max(low, min(high, num))

        device["port"] = _int(device.get("port"), 9, 1, 65535)
        device["repeat"] = _int(device.get("repeat"), 1, 1, 20)
        device["probePort"] = _int(device.get("probePort"), 0, 0, 65535)

        probe_mode = str(device.get("probeMode") or "auto").lower()
        device["probeMode"] = probe_mode if probe_mode in ("auto", "tcp", "arp", "ping") else "auto"

        os_type = str(device.get("osType") or "linux_sudo").strip()
        known = [p["id"] for p in SHUTDOWN_PRESETS]
        device["osType"] = os_type if os_type in known else "linux_sudo"
        device["sshPort"] = _int(device.get("sshPort"), 22, 1, 65535)
        device["sshUser"] = (str(device.get("sshUser") or "").strip())[:32]
        device["sshPassword"] = str(device.get("sshPassword") or "")[:128]
        device["sshCommand"] = (str(device.get("sshCommand") or "").strip())[:500]

        if device["mode"] == "wol":
            if not device["mac"]:
                raise ValueError("MAC 地址格式不正确，示例：22:31:4d:04:a8:1f")
            if device["secureon"]:
                secureon_to_bytes(device["secureon"])
        else:
            parse_hex_payload(device["payload"])
        return device


# --------------------------------------------------------------------------- #
# 账号与鉴权
# --------------------------------------------------------------------------- #
class AuthError(Exception):
    """带 HTTP 状态码的鉴权异常。"""

    def __init__(self, message: str, code: str = "auth_error", status: int = 401):
        super().__init__(message)
        self.code = code
        self.status = status


class Auth:
    """管理员账号（PBKDF2-SHA256）+ 会话 + 登录失败限流。

    凭据保存在数据目录的 auth.json 里（400 年后留存，不会被升级覆盖）；
    会话只存在进程内存中，重启后所有端都要重新登录。
    """

    def __init__(self, path: str, bootstrap_path: str = ""):
        self.path = path
        self.bootstrap_path = bootstrap_path or ""
        self.lock = threading.RLock()
        self.sessions = {}          # token -> {"user","exp","ip","ua","at"}
        self.fails = {}             # ip -> {"count","until"}
        self.started_at = time.time()
        self._consume_bootstrap()

    # ---------------------- 账号存储 ---------------------- #
    def account(self):
        if not os.path.isfile(self.path):
            return None
        try:
            with open(self.path, "r", encoding="utf-8") as fh:
                data = json.load(fh)
        except (OSError, ValueError):
            return None
        if not isinstance(data, dict) or not data.get("hash") or not data.get("salt"):
            return None
        return data

    def initialized(self) -> bool:
        return self.account() is not None

    def username(self) -> str:
        acc = self.account()
        return str(acc.get("username") or "") if acc else ""

    @staticmethod
    def _hash(password: str, salt: str, rounds: int) -> str:
        return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"),
                                   bytes.fromhex(salt), rounds).hex()

    def _persist(self, data: dict) -> None:
        os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)
        tmp = "%s.tmp.%d" % (self.path, os.getpid())
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(data, fh, ensure_ascii=False, indent=2)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, self.path)
        try:
            os.chmod(self.path, 0o600)
        except OSError:  # pragma: no cover - 部分文件系统不支持
            pass

    def create_account(self, username: str, password: str) -> dict:
        username = str(username or "").strip()
        if not USERNAME_RE.match(username):
            raise ValueError("用户名需为 3-32 位字母、数字或 . _ - @")
        self._check_password(password)
        salt = secrets.token_hex(16)
        data = {
            "username": username,
            "salt": salt,
            "hash": self._hash(str(password), salt, PBKDF2_ROUNDS),
            "iterations": PBKDF2_ROUNDS,
            "createdAt": now_str(),
            "updatedAt": now_str(),
        }
        with self.lock:
            self._persist(data)
        log("已创建管理员账号：%s" % username)
        return data

    def update_account(self, old_password: str, new_password: str = "",
                       username: str = "", keep_token: str = "") -> dict:
        acc = self.account()
        if not acc:
            raise ValueError("尚未初始化管理员账号")
        if not self.verify(str(acc.get("username") or ""), str(old_password or "")):
            raise ValueError("当前密码不正确")
        patch = dict(acc)
        if str(username or "").strip():
            name = str(username).strip()
            if not USERNAME_RE.match(name):
                raise ValueError("用户名需为 3-32 位字母、数字或 . _ - @")
            patch["username"] = name
        if str(new_password or ""):
            self._check_password(new_password)
            salt = secrets.token_hex(16)
            patch["salt"] = salt
            patch["hash"] = self._hash(str(new_password), salt, PBKDF2_ROUNDS)
            patch["iterations"] = PBKDF2_ROUNDS
        if not str(username or "").strip() and not str(new_password or ""):
            raise ValueError("没有需要更新的内容")
        patch["updatedAt"] = now_str()
        with self.lock:
            self._persist(patch)
            # 改了密码就踢掉其它会话，只保留当前这一次
            if keep_token and keep_token in self.sessions:
                self.sessions = {keep_token: self.sessions[keep_token]}
            else:
                self.sessions = {}
        log("管理员账号信息已更新")
        return patch

    @staticmethod
    def _check_password(password) -> None:
        if not isinstance(password, str) or len(password) < MIN_PASSWORD_LEN:
            raise ValueError("密码至少需要 %d 位" % MIN_PASSWORD_LEN)
        if len(password) > 128:
            raise ValueError("密码最多 128 位")

    def verify(self, username: str, password: str) -> bool:
        acc = self.account()
        if not acc:
            return False
        if not hmac.compare_digest(str(acc.get("username") or ""), str(username or "")):
            return False
        try:
            salt = str(acc.get("salt") or "")
            rounds = int(acc.get("iterations") or PBKDF2_ROUNDS)
            expect = str(acc.get("hash") or "")
        except (TypeError, ValueError):
            return False
        try:
            got = self._hash(str(password or ""), salt, rounds)
        except ValueError:
            return False
        return hmac.compare_digest(expect, got)

    # ---------------------- 会话 ---------------------- #
    def create_session(self, username: str, remember: bool = False,
                       ip: str = "", ua: str = "") -> tuple:
        token = secrets.token_urlsafe(32)
        ttl = REMEMBER_TTL if remember else SESSION_TTL
        with self.lock:
            self._purge_locked()
            self.sessions[token] = {
                "user": username,
                "exp": time.time() + ttl,
                "ip": ip,
                "ua": (ua or "")[:160],
                "at": now_str(),
            }
        return token, ttl

    def session_user(self, token: str) -> str:
        if not token:
            return ""
        with self.lock:
            info = self.sessions.get(token)
            if not info:
                return ""
            if info.get("exp", 0) <= time.time():
                self.sessions.pop(token, None)
                return ""
            return str(info.get("user") or "")

    def destroy(self, token: str) -> None:
        if token:
            with self.lock:
                self.sessions.pop(token, None)

    def _purge_locked(self) -> None:
        now = time.time()
        dead = [k for k, v in self.sessions.items() if v.get("exp", 0) <= now]
        for key in dead:
            self.sessions.pop(key, None)

    # ---------------------- 登录失败限流 ---------------------- #
    def _fail_info(self, ip: str) -> dict:
        return self.fails.setdefault(ip, {"count": 0, "until": 0})

    def ensure_allowed(self, ip: str) -> None:
        info = self._fail_info(ip)
        left = float(info.get("until") or 0) - time.time()
        if left > 0:
            raise AuthError("密码连续错误次数过多，请在 %d 秒后重试" % int(left + 0.999),
                            "rate_limited", 429)

    def note_fail(self, ip: str) -> None:
        info = self._fail_info(ip)
        info["count"] = int(info.get("count") or 0) + 1
        if info["count"] >= LOGIN_MAX_FAILS:
            info["until"] = time.time() + LOGIN_LOCK_TIME
            log("登录锁定：%s 连续失败 %d 次" % (ip, info["count"]))

    def note_ok(self, ip: str) -> None:
        self.fails.pop(ip, None)

    def remaining_attempts(self, ip: str) -> int:
        info = self._fail_info(ip)
        return max(0, LOGIN_MAX_FAILS - int(info.get("count") or 0))

    # ---------------------- 初始账号 ---------------------- #
    def setup_allowed(self, ip: str = "") -> bool:
        """无账号时是否允许创建初始管理员：本机访问随时可以，远端仅限启动后窗口期。"""
        if self.initialized():
            return False
        if normalize_client_ip(ip) in ("127.0.0.1", "::1"):
            return True
        return (time.time() - self.started_at) < SETUP_WINDOW

    def _consume_bootstrap(self) -> None:
        """安装向导写入的初始账号（明文）用一次就销毁。"""
        path = self.bootstrap_path
        if not path or not os.path.isfile(path):
            return
        data = None
        try:
            with open(path, "r", encoding="utf-8") as fh:
                data = json.load(fh)
        except (OSError, ValueError) as exc:
            log("读取初始账号文件失败：%s" % exc)
        user = str((data or {}).get("username") or "").strip()
        pwd = str((data or {}).get("password") or "")
        try:
            if user and len(pwd) >= MIN_PASSWORD_LEN and not self.initialized():
                self.create_account(user, pwd)
                log("已从安装向导导入管理员账号：%s" % user)
        except ValueError as exc:
            log("导入初始账号失败：%s" % exc)
        finally:
            try:
                os.remove(path)
            except OSError:  # pragma: no cover
                pass


# --------------------------------------------------------------------------- #
# HTTP 服务
# --------------------------------------------------------------------------- #
class ShanYuHandler(BaseHTTPRequestHandler):
    server_version = "ShanYuCollection/%s" % VERSION
    protocol_version = "HTTP/1.1"

    # ---- 基础 ----
    def log_message(self, fmt, *args):  # 精简访问日志
        pass

    def _send(self, status: int, body: bytes, content_type: str, extra: dict = None):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        for key, value in (extra or {}).items():
            self.send_header(key, value)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def _json(self, status: int, obj, extra: dict = None):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self._send(status, body, "application/json; charset=utf-8", extra)

    def _ok(self, obj=None, extra: dict = None):
        self._json(200, {"ok": True, "data": obj if obj is not None else {}}, extra)

    def _fail(self, message: str, status: int = 400, code: str = "error"):
        self._json(status, {"ok": False, "error": {"code": code, "message": message}})

    # ---- 鉴权辅助 ----
    def _client_ip(self) -> str:
        forwarded = (self.headers.get("X-Forwarded-For") or "").split(",")[0].strip()
        return normalize_client_ip(forwarded or self.client_address[0])

    def _cookie_token(self) -> str:
        raw = self.headers.get("Cookie") or ""
        for part in raw.split(";"):
            if "=" not in part:
                continue
            key, value = part.split("=", 1)
            if key.strip() == SESSION_COOKIE:
                return value.strip()
        return ""

    def _bearer_token(self) -> str:
        header = (self.headers.get("Authorization") or "").strip()
        if header.lower().startswith("bearer "):
            return header[7:].strip()
        return (self.headers.get("X-ShanYu-Token") or "").strip()

    @staticmethod
    def _cookie_header(token: str, ttl: int) -> dict:
        return {"Set-Cookie": "%s=%s; Path=/; Max-Age=%d; HttpOnly; SameSite=Lax"
                % (SESSION_COOKIE, token, ttl)}

    @staticmethod
    def _is_board_route(method: str, path: str) -> bool:
        if method == "POST" and path.startswith("/api/farm/commands/") and path.endswith("/ack"):
            return True
        return (method, path) in BOARD_ROUTES

    def _auth_passed(self, method: str, path: str) -> bool:
        auth = getattr(self.server, "auth", None)
        if not auth:
            return True
        if auth.session_user(self._cookie_token()):
            return True
        token = self._bearer_token()
        if token and self._is_board_route(method, path):
            expected = str(self.server.store.get_settings().get("deviceToken") or "")
            if expected and hmac.compare_digest(expected, token):
                return True
        return False

    def _guard(self, method: str = "GET", path: str = "") -> bool:
        """统一鉴权入口，返回 True 表示请求已被拦截且已响应。"""
        if not path.startswith("/api/"):
            return False
        if path in (PUBLIC_GET if method == "GET" else PUBLIC_POST):
            return False
        if self._auth_passed(method, path):
            return False
        if self.server.auth.initialized():
            self._fail("登录状态已失效，请重新登录", 401, "unauthorized")
        else:
            self._fail("尚未设置管理员账号", 401, "setup_required")
        return True

    def _read_body(self):
        length = int(self.headers.get("Content-Length") or 0)
        if length <= 0:
            return {}
        raw = self.rfile.read(length)
        try:
            return json.loads(raw.decode("utf-8"))
        except ValueError:
            raise ValueError("请求体不是合法的 JSON")

    def _serve_static(self, rel_path: str):
        www = self.server.www_dir
        if not rel_path or rel_path.endswith("/"):
            rel_path = (rel_path or "") + "index.html"
        safe = os.path.normpath(rel_path).lstrip("/\\")
        full = os.path.join(www, safe)
        if os.path.isdir(full):
            full = os.path.join(full, "index.html")
        if not os.path.abspath(full).startswith(os.path.abspath(www)):
            self._fail("非法路径", 403, "forbidden")
            return
        if not os.path.isfile(full):
            self._fail("资源不存在：%s" % rel_path, 404, "not_found")
            return
        ext = os.path.splitext(full)[1].lower()
        with open(full, "rb") as fh:
            self._send(200, fh.read(), MIME_MAP.get(ext, "application/octet-stream"))

    # ---- 路由 ----
    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        parsed = urlparse(self.path)
        path, query = parsed.path, parsed.query
        try:
            if self._guard("GET", path):
                return
            if path.startswith("/api/"):
                self._api_get(path, query)
            elif path in ("/favicon.ico",):
                self._serve_static("favicon.png")
            else:
                self._serve_static(path.lstrip("/") or "index.html")
        except Exception as exc:  # noqa: BLE001
            log("GET %s 失败：%s" % (path, exc))
            self._fail(str(exc), 500, "server_error")

    def do_POST(self):
        if self._guard("POST", urlparse(self.path).path):
            return
        self._dispatch(("POST",))

    def do_PUT(self):
        if self._guard("PUT", urlparse(self.path).path):
            return
        self._dispatch(("PUT",))

    def do_DELETE(self):
        if self._guard("DELETE", urlparse(self.path).path):
            return
        self._dispatch(("DELETE",))

    def _dispatch(self, methods):
        path = urlparse(self.path).path
        try:
            body = self._read_body()
        except ValueError as exc:
            self._fail(str(exc), 400, "bad_request")
            return
        try:
            self._api_write(self.command, path, body)
        except AuthError as exc:
            self._fail(str(exc), exc.status, exc.code)
        except ValueError as exc:
            self._fail(str(exc), 400, "bad_request")
        except Exception as exc:  # noqa: BLE001
            log("%s %s 失败：%s" % (self.command, path, exc))
            self._fail(str(exc), 500, "server_error")

    def _api_get(self, path: str, query: str):
        store = self.server.store
        if path == "/api/health":
            self._ok({"status": "ok", "app": APP_ID, "version": VERSION, "time": now_str()})
        elif path == "/api/auth/state":
            auth = self.server.auth
            user = auth.session_user(self._cookie_token())
            self._ok({
                "required": True,
                "initialized": auth.initialized(),
                "setupAllowed": auth.setup_allowed(self._client_ip()),
                "username": auth.username(),
                "signedIn": bool(user),
                "me": user or "",
                "deviceToken": (self.server.store.get_settings().get("deviceToken") or "") if user else "",
            })
        elif path == "/api/state":
            self._ok({
                "app": {"id": APP_ID, "name": APP_NAME, "version": VERSION},
                "settings": store.get_settings(),
                "devices": store.list_devices(),
            })
        elif path == "/api/devices":
            self._ok({"devices": store.list_devices()})
        elif path == "/api/shutdown/os":
            self._ok({"presets": SHUTDOWN_PRESETS})
        elif path == "/api/network":
            ifaces = list_network_interfaces()
            for item in ifaces:
                if not item["broadcast"] and item["netmask"]:
                    item["broadcast"] = guess_broadcast(item["address"], item["netmask"])
            self._ok({"interfaces": ifaces})
        elif path == "/api/status":
            self._ok(self._probe_all())
        elif path == "/api/docs":
            self._ok({
                "app": {"id": APP_ID, "name": APP_NAME, "version": VERSION},
                "base": "http://%s" % (self.headers.get("Host") or "127.0.0.1:8899"),
                "docs": shanyu_farm.api_docs(),
            })
        elif path.startswith("/api/farm/"):
            params = {k: v[0] for k, v in parse_qs(query, keep_blank_values=True).items()}
            self.server.farm.dispatch(self, "GET", path, params)
        elif path == "/api/export":
            data = store.snapshot()
            self._send(200, json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8"),
                       "application/json; charset=utf-8",
                       {"Content-Disposition": 'attachment; filename="shanyu-collection.json"'})
        else:
            self._fail("未知接口：%s" % path, 404, "not_found")

    # ---- 账号相关写接口 ----
    def _do_login(self, body: dict):
        auth = self.server.auth
        ip = self._client_ip()
        auth.ensure_allowed(ip)
        username = str((body or {}).get("username") or "").strip()
        password = str((body or {}).get("password") or "")
        if not auth.initialized():
            raise AuthError("尚未设置管理员账号", "setup_required", 401)
        if not username or not auth.verify(username, password):
            auth.note_fail(ip)
            left = auth.remaining_attempts(ip)
            raise AuthError("账号或密码不正确（还可尝试 %d 次）" % max(left, 0),
                            "bad_credentials", 401)
        auth.note_ok(ip)
        remember = bool((body or {}).get("remember"))
        token, ttl = auth.create_session(auth.username(), remember, ip,
                                         self.headers.get("User-Agent") or "")
        log("登录成功：%s（%s）" % (username, ip))
        self._ok({"username": auth.username(), "remember": remember, "ttl": ttl},
                 self._cookie_header(token, ttl))

    def _do_setup(self, body: dict):
        auth = self.server.auth
        if auth.initialized():
            self._fail("管理员账号已存在，请直接登录", 400, "already_initialized")
            return
        if not auth.setup_allowed(self._client_ip()):
            self._fail("初始账号设置窗口已关闭，请重启「山屿智控」应用后在 %d 分钟内完成设置"
                       % (SETUP_WINDOW // 60), 403, "setup_closed")
            return
        password = str((body or {}).get("password") or "")
        confirm = str((body or {}).get("confirm") or "")
        if confirm and confirm != password:
            self._fail("两次输入的密码不一致", 400, "password_mismatch")
            return
        account = auth.create_account(str((body or {}).get("username") or "").strip(), password)
        token, ttl = auth.create_session(account["username"], True, self._client_ip(),
                                         self.headers.get("User-Agent") or "")
        self._ok({"username": account["username"], "ttl": ttl}, self._cookie_header(token, ttl))

    def _do_logout(self):
        token = self._cookie_token()
        if token:
            self.server.auth.destroy(token)
        self._ok({"signedOut": True}, self._cookie_header("", 0))

    def _api_write(self, method: str, path: str, body: dict):
        store = self.server.store

        if path == "/api/login" and method == "POST":
            self._do_login(body or {})
            return

        if path == "/api/logout" and method == "POST":
            self._do_logout()
            return

        if path == "/api/auth/setup" and method == "POST":
            self._do_setup(body or {})
            return

        if path == "/api/auth/account" and method == "PUT":
            if not self.server.auth.initialized():
                self._fail("尚未设置管理员账号", 401, "setup_required")
                return
            account = self.server.auth.update_account(
                str((body or {}).get("oldPassword") or ""),
                str((body or {}).get("newPassword") or ""),
                str((body or {}).get("username") or ""),
                keep_token=self._cookie_token())
            self._ok({"username": account["username"]})
            return

        if path == "/api/auth/token" and method == "POST":
            new_token = secrets.token_urlsafe(24)
            self._ok({"deviceToken": store.update_settings({"deviceToken": new_token}).get("deviceToken")})
            return

        if path == "/api/settings" and method == "PUT":
            self._ok({"settings": store.update_settings(body or {})})
            return

        if path == "/api/rooms" and method == "POST":
            self._ok({"state": store.apply_rooms(body or {})})
            return

        if path == "/api/devices":
            if method == "POST":
                self._ok({"device": store.create_device(body or {})})
            else:
                self._fail("方法不被支持", 405, "method_not_allowed")
            return

        if path == "/api/devices/order" and method == "PUT":
            self._ok({"devices": store.reorder((body or {}).get("ids") or [])})
            return

        if path == "/api/status/refresh" and method == "POST":
            # 「刷新状态」按钮：对设备做一次完整连通测试（TCP 握手 → ARP → ping），
            # 并把每一步的细节一起返回，方便点开看到底是哪一步失败。
            device_id = (body or {}).get("id")
            if device_id:
                device = store.find_device(str(device_id))
                if not device:
                    self._fail("按钮不存在", 404, "not_found")
                    return
                try:
                    info = probe_detail(device.get("host") or "",
                                        ports=device_probe_ports(device),
                                        mode=device.get("probeMode") or "auto",
                                        expect_mac=device.get("mac"), deep=True)
                except Exception as exc:  # noqa: BLE001
                    log("探测 %s 失败：%s" % (device.get("host"), exc))
                    info = {"online": False, "method": "", "port": 0,
                            "ip": device.get("host") or "",
                            "note": "探测出错：%s" % exc,
                            "steps": [{"step": "error", "ok": False, "note": str(exc)}]}
                self._ok({"status": {device.get("id"): info["online"]},
                          "methods": {device.get("id"): info["method"]},
                          "ports": {device.get("id"): info.get("port") or 0},
                          "notes": {device.get("id"): info.get("note") or probe_summary(info)},
                          "at": datetime.now().strftime("%H:%M:%S"),
                          "details": {device.get("id"): probe_payload(info)}})
                return
            self._ok(self._probe_all(deep=True, with_detail=True))
            return

        if path.startswith("/api/devices/") and path.endswith("/wake") and method == "POST":
            device_id = path[len("/api/devices/"):-len("/wake")]
            device = store.find_device(device_id)
            if not device:
                self._fail("按钮不存在", 404, "not_found")
                return
            self._ok(self._wake_device(device, body or {}))
            return

        if path.startswith("/api/devices/") and path.endswith("/shutdown") and method == "POST":
            device_id = path[len("/api/devices/"):-len("/shutdown")]
            device = store.find_device(device_id)
            if not device:
                self._fail("按钮不存在", 404, "not_found")
                return
            self._ok(self._shutdown_device(device, body or {}))
            return

        if path.startswith("/api/devices/"):
            device_id = path[len("/api/devices/"):]
            if method == "PUT":
                device = store.update_device(device_id, body or {})
                if not device:
                    self._fail("按钮不存在", 404, "not_found")
                else:
                    self._ok({"device": device})
            elif method == "DELETE":
                if store.delete_device(device_id):
                    self._ok({"deleted": device_id})
                else:
                    self._fail("按钮不存在", 404, "not_found")
            else:
                self._fail("方法不被支持", 405, "method_not_allowed")
            return

        if path == "/api/wake" and method == "POST":
            self._ok(self._wake_custom(body or {}))
            return

        if path == "/api/wake/room" and method == "POST":
            room = str((body or {}).get("room") or "").strip()
            devices = [d for d in store.list_devices() if not room or d.get("room") == room]
            self._ok({"results": self._wake_many(devices)})
            return

        if path == "/api/wake/all" and method == "POST":
            self._ok({"results": self._wake_many(store.list_devices())})
            return

        if path == "/api/probe" and method == "POST":
            options = body or {}
            host = str(options.get("host") or "").strip()
            ports = options.get("ports")
            explicit = [p for p in ports if p] if isinstance(ports, list) else []
            if explicit:
                candidates = explicit
            else:
                # 与自动探测一致：手填端口 → SSH 端口（默认 22）→ 兜底端口
                candidates = device_probe_ports({"probePort": options.get("port"),
                                                 "sshPort": options.get("sshPort")})
            info = probe_detail(host, ports=candidates,
                                mode=str(options.get("mode") or "auto"),
                                expect_mac=options.get("mac"), deep=bool(options.get("deep")))
            info["host"] = host
            info["arpSupported"] = ARP_SUPPORTED
            info["netlinkUsable"] = HAS_NETLINK
            info["icmpUsable"] = icmp_usable()
            self._ok(info)
            return

        if path == "/api/shutdown" and method == "POST":
            self._ok(self._shutdown_target(body or {}))
            return

        if path == "/api/import" and method == "POST":
            incoming = (body or {}).get("data") or {}
            if not isinstance(incoming, dict):
                self._fail("导入数据格式不正确", 400, "bad_request")
                return
            if str((body or {}).get("mode") or "replace") == "merge":
                current = store.snapshot()
                current.setdefault("devices", []).extend(incoming.get("devices") or [])
                incoming = current
            self._ok({"state": store.replace_all(incoming)})
            return

        if path == "/api/reset" and method == "POST":
            store.data = default_data()
            self._ok({"state": store.save()})
            return

        if path.startswith("/api/farm/"):
            self.server.farm.dispatch(self, method, path, body)
            return

        self._fail("未知接口：%s" % path, 404, "not_found")

    # ---- 业务 ----
    def _payload_of(self, device: dict) -> tuple:
        """返回 (payload bytes, 说明文字)。"""
        if device.get("mode") == "raw":
            return parse_hex_payload(device.get("payload") or ""), "自定义指令"
        mac = normalize_mac(device.get("mac") or "")
        if not mac:
            raise ValueError("MAC 地址无效")
        return build_magic_packet(mac, device.get("secureon") or ""), "WOL 魔术包"

    def _wake_device(self, device: dict, options: dict) -> dict:
        payload, kind = self._payload_of(device)
        broadcast = str(options.get("broadcast") or device.get("broadcast") or "255.255.255.255")
        port = options.get("port") or device.get("port") or 9
        repeat = options.get("repeat") or device.get("repeat") or 1
        result = send_broadcast(payload, broadcast, port, repeat)
        record = {
            "id": device.get("id"),
            "name": device.get("name"),
            "kind": kind,
            "packet": payload.hex().upper(),
            "mac": normalize_mac(device.get("mac") or ""),
            "broadcast": broadcast,
            "port": int(port),
            "repeat": int(repeat),
            "at": now_str(),
        }
        record.update(result)
        log("唤醒 %s(%s) -> %s 共 %d 包 %d 字节" % (
            device.get("name"), device.get("mac"), broadcast, result["sent"], result["bytes"]))
        return record

    def _wake_custom(self, body: dict) -> dict:
        mode = str(body.get("mode") or "wol").lower()
        if mode == "raw":
            payload = parse_hex_payload(body.get("payload") or "")
            kind = "自定义指令"
        else:
            mac = normalize_mac(str(body.get("mac") or ""))
            if not mac:
                raise ValueError("MAC 地址格式不正确")
            payload = build_magic_packet(mac, str(body.get("secureon") or ""))
            kind = "WOL 魔术包"
        broadcast = str(body.get("broadcast") or "255.255.255.255")
        port = body.get("port") or 9
        repeat = body.get("repeat") or 1
        result = send_broadcast(payload, broadcast, port, repeat)
        record = {
            "kind": kind, "packet": payload.hex().upper(), "broadcast": broadcast,
            "port": int(port), "repeat": int(repeat), "at": now_str(),
        }
        record.update(result)
        log("临时广播 -> %s:%s 共 %d 包" % (broadcast, port, result["sent"]))
        return record

    def _shutdown_device(self, device: dict, options: dict) -> dict:
        record = self._shutdown_target({
            "host": options.get("host") or device.get("host"),
            "user": options.get("user") or device.get("sshUser"),
            "password": options.get("password") if options.get("password") is not None
            else device.get("sshPassword"),
            "sshPort": options.get("sshPort") or device.get("sshPort"),
            "osType": options.get("osType") or device.get("osType"),
            "command": options.get("command") or device.get("sshCommand"),
        })
        record["id"] = device.get("id")
        record["name"] = device.get("name")
        log("远程关机 %s(%s@%s) -> %s" % (device.get("name"), record["user"], record["host"],
                                        "成功" if record["ok"] else "失败：%s" % record["stderr"][:120]))
        return record

    def _shutdown_target(self, options: dict) -> dict:
        host = str(options.get("host") or "").strip()
        user = str(options.get("user") or "").strip()
        password = str(options.get("password") or "")
        os_type = str(options.get("osType") or "linux_sudo").strip()
        preset = None
        for item in SHUTDOWN_PRESETS:
            if item["id"] == os_type:
                preset = item
                break
        command = str(options.get("command") or "").strip()
        if not command:
            command = (preset or {}).get("command") or ""
        if not host:
            raise ValueError("未配置 SSH 主机地址（请填写目标机 IP）")
        if not user:
            raise ValueError("未配置 SSH 用户名")
        if not command:
            raise ValueError("关机命令为空：请选择系统类型，或填写自定义命令")

        raw_command = command
        display_command = command
        if "{PASSWORD}" in command:
            if not password:
                raise ValueError("该关机命令需要 SSH 密码，请先填写密码")
            command = command.replace("{PASSWORD}", shlex.quote(password))
        elif password and not re.search(r"(^|\s)-S(\s|$)", command):
            # 非交互 SSH 里 sudo 拿不到终端、无法弹密码框，自动补 -S 并用管道喂密码
            matched = re.match(r"^\s*sudo\s+(?P<rest>.+)$", command, re.S)
            if matched:
                rest = matched.group("rest").strip()
                command = "echo %s | sudo -S -p '' %s" % (shlex.quote(password), rest)
                display_command = "echo ****** | sudo -S -p '' %s" % rest

        result = ssh_run(host, user=user, password=password, command=command,
                         port=options.get("sshPort") or 22,
                         workdir=self.server.data_dir, timeout=25)
        record = {
            "host": host,
            "user": user,
            "port": int(options.get("sshPort") or 22),
            "osType": os_type,
            "osLabel": (preset or {}).get("label") or "自定义",
            "command": raw_command,
            "executed": display_command,
            "ok": result["ok"],
            "code": result["code"],
            "auth": result["method"],
            "stdout": result["stdout"],
            "stderr": result["stderr"],
            "at": now_str(),
        }
        if not result["ok"] and result["code"] == 255:
            record["hint"] = ("SSH 连接或认证失败：请确认目标机已开启 SSH 服务、"
                              "端口/用户名/密码正确，且密码登录未被禁用")
        return record

    def _wake_many(self, devices: list) -> list:
        results = []
        for device in devices:
            try:
                results.append({"ok": True, "result": self._wake_device(device, {})})
            except Exception as exc:  # noqa: BLE001
                results.append({"ok": False, "id": device.get("id"),
                                "name": device.get("name"), "error": str(exc)})
        return results

    def _probe_all(self, deep: bool = False, with_detail: bool = False) -> dict:
        """批量探测设备在线状态。

        deep=True 时会多给 ARP 一点时间（把内核的 ARP 探测等完），用于手动「刷新状态」，
        避免刚开机 / 缓存过期的设备被误判成离线。
        每台设备都有时间预算，**任何情况下都会返回它的结论**（没赶上就标「探测超时」），
        否则前端会一直停在「检测中」。
        """
        devices = [d for d in self.server.store.list_devices() if d.get("host")]
        status = {}
        methods = {}
        hit_ports = {}
        notes = {}
        details = {}
        lock = threading.Lock()
        started = time.time()

        def work(device):
            did = device.get("id")
            try:
                info = probe_detail(device.get("host"),
                                    ports=device_probe_ports(device),
                                    mode=device.get("probeMode") or "auto",
                                    expect_mac=device.get("mac"),
                                    deep=deep)
            except Exception as exc:  # noqa: BLE001 —— 单个设备出错不能拖垮整轮探测
                log("探测 %s 失败：%s" % (device.get("host"), exc))
                info = {"online": False, "method": "", "port": 0, "ip": device.get("host") or "",
                        "note": "探测出错：%s" % exc,
                        "steps": [{"step": "error", "ok": False, "note": str(exc)}]}
            with lock:
                status[did] = info["online"]
                methods[did] = info["method"]
                hit_ports[did] = info.get("port") or 0
                notes[did] = info.get("note") or probe_summary(info)
                if with_detail:
                    details[did] = probe_payload(info)

        threads = [threading.Thread(target=work, args=(d,), daemon=True) for d in devices]
        for t in threads:
            t.start()
        for t in threads:
            t.join(22 if deep else 12)

        # 兜底：没赶上时间的设备也补一条明确结论，别让界面一直停在「检测中」
        missing = [d for d in devices if d.get("id") not in status]
        for device in missing:
            did = device.get("id")
            status[did] = False
            methods[did] = ""
            hit_ports[did] = 0
            notes[did] = PROBE_TIMEOUT_NOTE
            if with_detail:
                details[did] = {"online": False, "method": "", "port": 0,
                                "ip": device.get("host") or "", "timeout": True,
                                "note": PROBE_TIMEOUT_NOTE, "steps": []}
        if missing:
            log("在线探测：%d 台设备未在超时内返回：%s"
                % (len(missing), "、".join(d.get("name") or d.get("host") or "?" for d in missing)))
        log("在线探测完成：%d 台，%s，耗时 %.1fs"
            % (len(devices), "深度确认" if deep else "快速轮询", time.time() - started))

        result = {"status": status, "methods": methods, "ports": hit_ports,
                  "notes": notes, "at": datetime.now().strftime("%H:%M:%S")}
        if with_detail:
            result["details"] = details
        return result


class ShanYuServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, address, handler, store: Store, www_dir: str, farm=None, auth: Auth = None):
        self.store = store
        self.www_dir = www_dir
        self.data_dir = os.path.dirname(os.path.abspath(store.path))
        self.farm = farm or shanyu_farm.FarmAPI(
            os.path.join(os.path.dirname(store.path), "farm.json"))
        self.auth = auth or Auth(os.path.join(self.data_dir, AUTH_FILE))
        host = address[0] if isinstance(address, (tuple, list)) else ""
        self.address_family = socket.AF_INET6 if host == "::" or is_ipv6(host) else socket.AF_INET
        super().__init__(address, handler)

    def server_bind(self):
        # IPv6 通配地址关闭 V6ONLY，实现 IPv4/IPv6 双栈监听（同一端口）
        if self.address_family == socket.AF_INET6 and hasattr(socket, "IPV6_V6ONLY"):
            try:
                self.socket.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 0)
            except OSError:
                pass
        return super().server_bind()


def apply_runtime_config(store: Store, etc_dir: str) -> None:
    """合并 cmd/config_callback 写入的运行时配置（安装向导的默认值）。"""
    if not etc_dir:
        return
    path = os.path.join(etc_dir, "runtime.json")
    if not os.path.isfile(path):
        return
    try:
        with open(path, "r", encoding="utf-8") as fh:
            cfg = json.load(fh)
    except (ValueError, OSError):
        return
    patch = {}
    if cfg.get("broadcast"):
        broad = str(cfg["broadcast"]).strip()
        if is_ip_literal(broad):
            patch["defaultBroadcast"] = broad
        else:
            log("忽略非法的默认广播地址：%s" % broad)
    if cfg.get("wolPort"):
        try:
            patch["defaultPort"] = max(1, min(65535, int(cfg["wolPort"])))
        except (TypeError, ValueError):
            pass
    if cfg.get("repeat"):
        try:
            patch["defaultRepeat"] = max(1, min(20, int(cfg["repeat"])))
        except (TypeError, ValueError):
            pass
    if cfg.get("theme") in ("auto", "light", "dark"):
        patch["theme"] = cfg["theme"]
    if isinstance(cfg.get("probeEnabled"), bool):
        patch["probeEnabled"] = cfg["probeEnabled"]
    if patch:
        store.update_settings(patch)
        log("已应用运行时配置：%s" % patch)


def wait_port(port: int, timeout: float = 10.0) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        for host in ("::1", "127.0.0.1"):
            try:
                with socket.create_connection((host, port), timeout=0.5):
                    return True
            except OSError:
                continue
        time.sleep(0.2)
    return False


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="山屿智控服务")
    parser.add_argument("--host", default=os.environ.get("SHANYU_BIND_HOST") or "::",
                        help="监听地址，默认 ::（IPv4/IPv6 双栈，失败自动回退 0.0.0.0）")
    parser.add_argument("--port", type=int, default=int(os.environ.get("TRIM_SERVICE_PORT") or 8899))
    parser.add_argument("--data", default=os.environ.get("SHANYU_DATA_DIR") or
                        os.path.join(os.environ.get("TRIM_PKGVAR", "."), "data"))
    parser.add_argument("--www", default=os.path.join(os.path.dirname(os.path.dirname(
        os.path.abspath(__file__))), "www"))
    parser.add_argument("--etc", default=os.environ.get("TRIM_PKGETC") or "")
    parser.add_argument("--bootstrap", default=os.environ.get("SHANYU_BOOTSTRAP") or "",
                        help="安装向导写入的初始账号文件（导入后立即删除）")
    args = parser.parse_args(argv)

    data_file = args.data if args.data.endswith(".json") else os.path.join(args.data, "data.json")
    data_dir = os.path.dirname(data_file)
    store = Store(data_file)
    apply_runtime_config(store, args.etc)
    farm = shanyu_farm.FarmAPI(os.path.join(data_dir, "farm.json"))
    auth = Auth(os.path.join(data_dir, AUTH_FILE), args.bootstrap)

    if not os.path.isdir(args.www):
        log("警告：Web 目录不存在 -> %s" % args.www)
    if not auth.initialized():
        log("安全提示：尚未设置管理员账号，请打开面板完成初始账号设置"
            "（远端访问需在启动后 %d 分钟内完成）" % (SETUP_WINDOW // 60))

    def make_server(host):
        return ShanYuServer((host, args.port), ShanYuHandler, store, args.www, farm, auth)

    try:
        server = make_server(args.host)
    except OSError as exc:
        if args.host == "::" or is_ipv6(args.host):
            log("IPv6 监听失败（%s），自动回退到 IPv4 0.0.0.0" % exc)
            args.host = "0.0.0.0"
            server = make_server(args.host)
        else:
            raise
    shown = display_host(args.host)
    suffix = "（IPv4/IPv6 双栈）" if shown == "[::]" else ""
    log("%s %s 启动：http://%s:%d%s  (数据: %s)"
        % (APP_NAME, VERSION, shown, args.port, suffix, data_file))
    try:
        server.serve_forever(poll_interval=0.5)
    except KeyboardInterrupt:
        pass
    finally:
        server.shutdown()
        server.server_close()
        log("服务已停止")
    return 0


if __name__ == "__main__":
    sys.exit(main())
