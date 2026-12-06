#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""智慧农场 · 预留业务模块

后续由局域网开发板（ESP32 / ESP8266 / Pico W / 树莓派等）对接：
    1. 开发板上电后调用 POST /api/farm/nodes 注册节点
    2. 定时上报传感器数据 POST /api/farm/telemetry
    3. 轮询待执行指令 GET /api/farm/commands
    4. 执行完成后回执 POST /api/farm/commands/{id}/ack

面板侧负责：观测作物环境数据（温湿度 / 土壤健康等）、下发控制指令、查看 API 文档。
"""

from __future__ import annotations

import ipaddress
import json
import os
import random
import threading
import time
import uuid
from datetime import datetime

APP_ID = "ShanYu-Collection"

# --------------------------------------------------------------------------- #
# 指标定义（前端与后端共用同一份元数据）
# --------------------------------------------------------------------------- #
METRICS = [
    {"key": "airTemp", "label": "空气温度", "unit": "°C", "icon": "thermo",
     "min": 0, "max": 45, "good": [18, 30], "group": "气象"},
    {"key": "airHumidity", "label": "空气湿度", "unit": "%", "icon": "droplet",
     "min": 0, "max": 100, "good": [40, 75], "group": "气象"},
    {"key": "light", "label": "光照强度", "unit": "lux", "icon": "sun",
     "min": 0, "max": 60000, "good": [8000, 45000], "group": "气象"},
    {"key": "co2", "label": "CO₂ 浓度", "unit": "ppm", "icon": "cloud",
     "min": 300, "max": 2000, "good": [400, 1200], "group": "气象"},
    {"key": "soilMoisture", "label": "土壤湿度", "unit": "%", "icon": "layers",
     "min": 0, "max": 100, "good": [35, 70], "group": "土壤"},
    {"key": "soilTemp", "label": "土壤温度", "unit": "°C", "icon": "thermo",
     "min": 0, "max": 40, "good": [15, 28], "group": "土壤"},
    {"key": "soilEc", "label": "土壤电导率", "unit": "mS/cm", "icon": "gauge",
     "min": 0, "max": 4, "good": [0.5, 2.5], "group": "土壤"},
    {"key": "soilPh", "label": "土壤 pH", "unit": "", "icon": "flask",
     "min": 3, "max": 10, "good": [5.5, 7.5], "group": "土壤"},
    {"key": "npk", "label": "氮磷钾", "unit": "", "icon": "leaf",
     "min": 0, "max": 100, "good": [40, 100], "group": "土壤"},
    {"key": "rssi", "label": "信号强度", "unit": "dBm", "icon": "wifi",
     "min": -95, "max": -30, "good": [-70, -30], "group": "节点"},
]

METRIC_KEYS = [m["key"] for m in METRICS]

COMMAND_PRESETS = [
    {"action": "read_sensors", "label": "读取全部传感器", "params": {}},
    {"action": "irrigate", "label": "灌溉（滴灌 / 水泵）", "params": {"seconds": 30}},
    {"action": "light", "label": "补光灯控制", "params": {"on": True, "seconds": 600}},
    {"action": "vent", "label": "通风 / 风扇", "params": {"on": True, "seconds": 300}},
    {"action": "set_interval", "label": "设置上报间隔", "params": {"seconds": 60}},
    {"action": "reboot", "label": "重启节点", "params": {}},
    {"action": "raw", "label": "自定义 JSON 指令", "params": {}},
]

MAX_TELEMETRY = 2000
MAX_COMMANDS = 300


def now_str() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def _num(value):
    try:
        num = float(value)
    except (TypeError, ValueError):
        return None
    if num != num:  # NaN
        return None
    return num


# --------------------------------------------------------------------------- #
# 存储
# --------------------------------------------------------------------------- #
class FarmStore:
    def __init__(self, path: str):
        self.path = path
        self.lock = threading.RLock()
        self.data = self._load()

    def _default(self) -> dict:
        return {"version": 1, "nodes": [], "telemetry": [], "commands": [], "updatedAt": now_str()}

    def _load(self) -> dict:
        os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)
        if os.path.isfile(self.path):
            try:
                with open(self.path, "r", encoding="utf-8") as fh:
                    data = json.load(fh)
                if isinstance(data, dict):
                    data.setdefault("nodes", [])
                    data.setdefault("telemetry", [])
                    data.setdefault("commands", [])
                    return data
            except (ValueError, OSError):
                pass
        data = self._default()
        self._write(data)
        return data

    def _write(self, data: dict) -> None:
        tmp = "%s.tmp.%d" % (self.path, os.getpid())
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(data, fh, ensure_ascii=False, indent=2)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, self.path)

    def save(self) -> dict:
        with self.lock:
            self.data["updatedAt"] = now_str()
            self._write(self.data)
            return self.data

    # ---- 节点 ----
    def nodes(self) -> list:
        with self.lock:
            return json.loads(json.dumps(self.data.get("nodes") or []))

    def find_node(self, node_id: str):
        with self.lock:
            for node in self.data.get("nodes") or []:
                if node.get("id") == node_id or node.get("name") == node_id:
                    return node
        return None

    def upsert_node(self, payload: dict):
        with self.lock:
            nodes = self.data.setdefault("nodes", [])
            node_id = (payload.get("id") or payload.get("node") or "").strip()
            node = None
            if node_id:
                for item in nodes:
                    if item.get("id") == node_id:
                        node = item
                        break
            if node is None:
                node = {
                    "id": node_id or uuid.uuid4().hex[:10],
                    "createdAt": now_str(),
                }
                nodes.append(node)
            for key in ("name", "model", "ip", "location", "note", "secret", "fwVersion"):
                if payload.get(key) is not None:
                    node[key] = str(payload[key])[:60]
            node["name"] = node.get("name") or node["id"]
            node["updatedAt"] = now_str()
            self.data["updatedAt"] = now_str()
            self._write(self.data)
            return json.loads(json.dumps(node))

    def delete_node(self, node_id: str) -> bool:
        with self.lock:
            nodes = self.data.get("nodes") or []
            left = [n for n in nodes if n.get("id") != node_id]
            if len(left) == len(nodes):
                return False
            self.data["nodes"] = left
            self.data["updatedAt"] = now_str()
            self._write(self.data)
            return True

    # ---- 遥测 ----
    def add_telemetry(self, node: str, payload: dict, source_ip: str = "") -> dict:
        with self.lock:
            row = {"ts": now_str(), "tsEpoch": time.time(), "node": node, "ip": source_ip, "data": {}}
            for key in METRIC_KEYS:
                if key in payload:
                    value = _num(payload.get(key))
                    if value is not None:
                        row["data"][key] = round(value, 2)
            for key, value in (payload.get("extra") or {}).items():
                if isinstance(value, (int, float, str)):
                    row["data"][str(key)[:24]] = value
            telemetry = self.data.setdefault("telemetry", [])
            telemetry.append(row)
            if len(telemetry) > MAX_TELEMETRY:
                del telemetry[:len(telemetry) - MAX_TELEMETRY]
            for item in self.data.setdefault("nodes", []):
                if item.get("id") == node or item.get("name") == node:
                    item["lastSeen"] = row["ts"]
                    if source_ip:
                        item["ip"] = source_ip
            self.data["updatedAt"] = now_str()
            self._write(self.data)
            return json.loads(json.dumps(row))

    def telemetry(self, node: str = "", limit: int = 200) -> list:
        with self.lock:
            rows = json.loads(json.dumps(self.data.get("telemetry") or []))
        if node:
            rows = [r for r in rows if r.get("node") == node]
        limit = max(1, min(int(limit or 200), MAX_TELEMETRY))
        return rows[-limit:]

    def latest(self, node: str = "") -> dict:
        rows = self.telemetry(node=node, limit=MAX_TELEMETRY)
        result = {}
        for row in rows:
            result[row.get("node")] = row
        if node:
            return {node: result.get(node)}
        return result

    # ---- 指令 ----
    def add_command(self, node: str, action: str, payload: dict) -> dict:
        with self.lock:
            command = {
                "id": uuid.uuid4().hex[:12],
                "node": node,
                "action": action,
                "payload": payload or {},
                "status": "pending",
                "result": None,
                "createdAt": now_str(),
                "updatedAt": now_str(),
            }
            commands = self.data.setdefault("commands", [])
            commands.append(command)
            if len(commands) > MAX_COMMANDS:
                del commands[:len(commands) - MAX_COMMANDS]
            self.data["updatedAt"] = now_str()
            self._write(self.data)
            return json.loads(json.dumps(command))

    def commands(self, node: str = "", status: str = "", limit: int = 50) -> list:
        with self.lock:
            rows = json.loads(json.dumps(self.data.get("commands") or []))
        if node:
            rows = [c for c in rows if c.get("node") == node]
        if status:
            rows = [c for c in rows if c.get("status") == status]
        limit = max(1, min(int(limit or 50), MAX_COMMANDS))
        return rows[-limit:][::-1]

    def ack_command(self, command_id: str, ok: bool, result=None):
        with self.lock:
            for command in self.data.get("commands") or []:
                if command.get("id") == command_id:
                    command["status"] = "done" if ok else "failed"
                    command["result"] = result
                    command["updatedAt"] = now_str()
                    self.data["updatedAt"] = now_str()
                    self._write(self.data)
                    return json.loads(json.dumps(command))
        return None

    def mark_sent(self, rows: list) -> None:
        ids = {r.get("id") for r in rows}
        if not ids:
            return
        with self.lock:
            changed = False
            for command in self.data.get("commands") or []:
                if command.get("id") in ids and command.get("status") == "pending":
                    command["status"] = "sent"
                    command["updatedAt"] = now_str()
                    changed = True
            if changed:
                self._write(self.data)


# --------------------------------------------------------------------------- #
# 接口文档（供前端「API 查看」面板渲染）
# --------------------------------------------------------------------------- #
def api_docs() -> list:
    return [
        {"group": "系统 / 面板", "items": [
            {"method": "GET", "path": "/api/health", "desc": "健康检查，返回应用标识与版本",
             "params": [], "board": False},
            {"method": "GET", "path": "/api/state", "desc": "一次性获取应用信息、设置与全部唤醒按钮",
             "params": [], "board": False},
            {"method": "PUT", "path": "/api/settings", "desc": "更新面板设置（主题、默认广播参数、列数等）",
             "params": [{"name": "theme", "type": "string", "desc": "auto | light | dark"},
                        {"name": "defaultBroadcast", "type": "string", "desc": "默认广播地址"},
                        {"name": "defaultPort", "type": "number", "desc": "默认端口，如 9"},
                        {"name": "probeEnabled", "type": "boolean", "desc": "是否探测在线状态"}],
             "body": {"theme": "dark", "defaultPort": 9}},
            {"method": "POST", "path": "/api/rooms",
             "desc": "分组管理：改名（renames）、删除（deleted，设备并入「默认」）、排序（order），一次写入",
             "params": [{"name": "order", "type": "string[]", "desc": "分组名按显示顺序排列"},
                        {"name": "renames", "type": "object", "desc": "旧分组名 → 新分组名"},
                        {"name": "deleted", "type": "string[]", "desc": "要删除的分组名"}],
             "body": {"order": ["客厅", "书房"], "renames": {"客厅": "客厅区"}, "deleted": ["旧分组"]}},
            {"method": "GET", "path": "/api/network", "desc": "列出 NAS 网卡 IP 与网段广播地址",
             "params": [], "board": False},
            {"method": "GET", "path": "/api/status",
             "desc": "批量探测设备在线状态：按「候选端口 TCP 握手（检测端口 → SSH 端口 → 兜底端口）"
                     "→ 局域网 ARP → ICMP ping」依次尝试。TCP 有响应即在线（端口开放，或对方回了 RST）；"
                     "ARP 是严格判定（只认内核确认 REACHABLE，过期缓存不算在线），无需 ICMP 权限，仅对同网段有效。"
                     "返回 status（按钮ID → 是否在线）、methods（tcp / arp / ping）、ports（命中的端口）"
                     "与 notes（一句话结论）",
             "params": [], "board": False},
            {"method": "POST", "path": "/api/status/refresh",
             "desc": "「刷新状态」按钮对应的接口：对设备做一次完整连通测试（TCP 握手 → 局域网 ARP → ICMP ping），"
                     "ARP 会多等一会儿把内核的地址解析等完，结论更硬。返回 status / methods / ports / notes "
                     "以及 details（每台设备每一步的结果，可直接展示在界面上）",
             "params": [{"name": "id", "type": "string", "desc": "只测这一台（按钮 ID），留空测全部"}],
             "body": {"id": "dev_xxx"}},
            {"method": "GET", "path": "/api/export", "desc": "导出全部配置（JSON 文件下载）",
             "params": [], "board": False},
        ]},
        {"group": "唤醒按钮 · 广播", "items": [
            {"method": "GET", "path": "/api/devices", "desc": "获取全部唤醒按钮", "params": [], "board": False},
            {"method": "POST", "path": "/api/devices", "desc": "新增唤醒按钮",
             "params": [{"name": "name", "type": "string", "required": True, "desc": "按钮名称"},
                        {"name": "mode", "type": "string", "desc": "wol | raw"},
                        {"name": "mac", "type": "string", "desc": "22:31:4d:04:a8:1f"},
                        {"name": "payload", "type": "string", "desc": "自定义 HEX 指令（raw 模式必填）"},
                        {"name": "broadcast", "type": "string", "desc": "广播地址"},
                        {"name": "port", "type": "number", "desc": "端口，常用 9"},
                        {"name": "repeat", "type": "number", "desc": "重复发送次数 1-20"}],
             "body": {"name": "客厅主机", "mode": "wol", "mac": "22:31:4d:04:a8:1f", "port": 9}},
            {"method": "PUT", "path": "/api/devices/{id}", "desc": "修改指定按钮（字段同上，可部分更新）",
             "params": [{"name": "id", "type": "string", "required": True, "desc": "按钮 ID（路径参数）"}],
             "body": {"name": "客厅主机", "port": 7}},
            {"method": "DELETE", "path": "/api/devices/{id}", "desc": "删除指定按钮",
             "params": [{"name": "id", "type": "string", "required": True, "desc": "按钮 ID"}], "board": False},
            {"method": "PUT", "path": "/api/devices/order", "desc": "调整按钮顺序",
             "params": [{"name": "ids", "type": "string[]", "required": True, "desc": "按新顺序排列的按钮 ID"}],
             "body": {"ids": ["d1", "d2", "d3"]}},
            {"method": "POST", "path": "/api/devices/{id}/wake", "desc": "按按钮配置发送广播唤醒包",
             "params": [{"name": "broadcast", "type": "string", "desc": "覆盖广播地址"},
                        {"name": "port", "type": "number", "desc": "覆盖端口"},
                        {"name": "repeat", "type": "number", "desc": "覆盖次数"}],
             "body": {}},
            {"method": "POST", "path": "/api/wake", "desc": "临时广播（不落库），支持 raw 自定义指令",
             "params": [{"name": "mode", "type": "string", "desc": "wol | raw"},
                        {"name": "mac", "type": "string", "desc": "目标 MAC（wol 模式）"},
                        {"name": "payload", "type": "string", "desc": "HEX 指令（raw 模式）"},
                        {"name": "broadcast", "type": "string", "desc": "广播地址"},
                        {"name": "port", "type": "number", "desc": "端口"}],
             "body": {"mode": "raw", "payload": "FFFFFFFFFFFF22314D04A81F", "broadcast": "192.168.1.255", "port": 9}},
            {"method": "POST", "path": "/api/wake/room", "desc": "按分组批量唤醒",
             "params": [{"name": "room", "type": "string", "desc": "分组名，留空表示全部"}], "body": {"room": "客厅"}},
            {"method": "POST", "path": "/api/wake/all", "desc": "一次性唤醒全部按钮", "params": [], "body": {}},
            {"method": "POST", "path": "/api/probe",
             "desc": "探测单个主机是否在线，并返回每一步的细节（每个端口的握手结果、ARP 邻居状态、ping、"
                     "解析到的 IP、netlink / ICMP 是否可用），用于排查状态显示不对",
             "params": [{"name": "host", "type": "string", "required": True, "desc": "IP 或域名（主机名会依次用 DNS / mDNS / NetBIOS 解析）"},
                        {"name": "ports", "type": "number[]", "desc": "候选端口，如 [22, 3389]；不传则按「检测端口 → SSH 端口 → 兜底端口」自动组"},
                        {"name": "port", "type": "number", "desc": "检测端口"},
                        {"name": "sshPort", "type": "number", "desc": "SSH 端口（默认 22）"},
                        {"name": "deep", "type": "boolean", "desc": "是否深度确认（ARP 多等一会儿）"},
                        {"name": "mode", "type": "string", "desc": "auto / tcp / arp / ping"}],
             "body": {"host": "192.168.1.10", "sshPort": 22, "deep": True, "mode": "auto"}},
            {"method": "POST", "path": "/api/import", "desc": "导入配置（replace 覆盖 / merge 追加）",
             "params": [{"name": "mode", "type": "string", "desc": "replace | merge"},
                        {"name": "data", "type": "object", "required": True, "desc": "导出的整份 JSON"}],
             "body": {"mode": "replace", "data": {"devices": [], "settings": {}}}},
        ]},
        {"group": "远程关机 · SSH", "items": [
            {"method": "GET", "path": "/api/shutdown/os",
             "desc": "内置关机指令预设（Windows / Linux / macOS / 群晖 / QNAP / TrueNAS / Unraid / OpenWrt / PVE / ESXi 等）",
             "params": [], "board": False},
            {"method": "POST", "path": "/api/devices/{id}/shutdown",
             "desc": "对指定按钮执行 SSH 远程关机（使用按钮里保存的 SSH 配置）",
             "params": [{"name": "id", "type": "string", "required": True, "desc": "按钮 ID（路径参数）"},
                        {"name": "host", "type": "string", "desc": "覆盖目标 IP"},
                        {"name": "user", "type": "string", "desc": "覆盖 SSH 用户名"},
                        {"name": "password", "type": "string", "desc": "覆盖 SSH 密码"},
                        {"name": "sshPort", "type": "number", "desc": "覆盖 SSH 端口"},
                        {"name": "osType", "type": "string", "desc": "覆盖系统类型预设"},
                        {"name": "command", "type": "string", "desc": "覆盖关机命令"}],
             "body": {},
             "note": "要求目标机开启 SSH：电脑 → Windows「OpenSSH 服务器」；NAS → 控制面板里打开 SSH；服务器 → sshd 放行"},
            {"method": "POST", "path": "/api/shutdown",
             "desc": "临时 SSH 关机（不落库），适合调试",
             "params": [{"name": "host", "type": "string", "required": True, "desc": "目标 IP / 域名"},
                        {"name": "user", "type": "string", "required": True, "desc": "SSH 用户名"},
                        {"name": "password", "type": "string", "desc": "SSH 密码（留空则用密钥认证）"},
                        {"name": "sshPort", "type": "number", "desc": "SSH 端口，默认 22"},
                        {"name": "osType", "type": "string", "desc": "系统类型预设 ID"},
                        {"name": "command", "type": "string", "desc": "自定义关机命令（{PASSWORD} 占位符会替换为密码）"}],
             "body": {"host": "192.168.1.10", "user": "root", "osType": "linux_sudo"},
             "note": "面板不保存任何明文密码到日志；密码通过环境变量传给 ssh，不出现在进程命令行里"},
        ]},
        {"group": "智慧农场 · 开发板对接", "board": True, "items": [
            {"method": "GET", "path": "/api/farm/metrics", "desc": "获取传感器指标元数据（单位、量程、健康区间）",
             "params": [], "board": True},
            {"method": "GET", "path": "/api/farm/state", "desc": "获取农场总览：节点列表、最新一条数据与指标元数据",
             "params": [], "board": True},
            {"method": "POST", "path": "/api/farm/nodes", "desc": "注册 / 更新节点（开发板上电后调用）",
             "params": [{"name": "id", "type": "string", "desc": "节点 ID，建议用 MAC 末 6 位"},
                        {"name": "name", "type": "string", "desc": "节点名称"},
                        {"name": "model", "type": "string", "desc": "硬件型号，如 ESP32-C3"},
                        {"name": "ip", "type": "string", "desc": "节点 IP"}],
             "body": {"id": "node-a1", "name": "大棚 1 号节点", "model": "ESP32-C3", "ip": "192.168.1.66"},
             "board": True},
            {"method": "GET", "path": "/api/farm/nodes", "desc": "获取全部节点", "params": [], "board": False},
            {"method": "PUT", "path": "/api/farm/nodes/{id}", "desc": "更新节点资料",
             "params": [{"name": "id", "type": "string", "required": True, "desc": "节点 ID"}], "board": False},
            {"method": "DELETE", "path": "/api/farm/nodes/{id}", "desc": "删除节点",
             "params": [{"name": "id", "type": "string", "required": True, "desc": "节点 ID"}], "board": False},
            {"method": "POST", "path": "/api/farm/telemetry", "desc": "上报传感器数据（核心接口）",
             "params": [{"name": "node", "type": "string", "required": True, "desc": "节点 ID"},
                        {"name": "data", "type": "object", "required": True, "desc": "指标键值对，见 /api/farm/metrics"},
                        {"name": "extra", "type": "object", "desc": "自定义附加字段"}],
             "body": {"node": "node-a1", "data": {"airTemp": 26.4, "airHumidity": 58, "soilMoisture": 46,
                                                  "soilTemp": 21.5, "soilEc": 1.4, "soilPh": 6.6,
                                                  "light": 18000, "co2": 640}},
             "board": True},
            {"method": "GET", "path": "/api/farm/telemetry", "desc": "查询历史遥测数据",
             "params": [{"name": "node", "type": "string", "desc": "按节点过滤"},
                        {"name": "limit", "type": "number", "desc": "返回条数，默认 200"}],
             "board": False},
            {"method": "GET", "path": "/api/farm/commands", "desc": "轮询待执行指令（开发板每隔几秒拉取）",
             "params": [{"name": "node", "type": "string", "desc": "节点 ID"},
                        {"name": "status", "type": "string", "desc": "pending | sent | done | failed"}],
             "board": True},
            {"method": "POST", "path": "/api/farm/command", "desc": "面板下发控制指令",
             "params": [{"name": "node", "type": "string", "required": True, "desc": "目标节点"},
                        {"name": "action", "type": "string", "required": True, "desc": "read_sensors | irrigate | light | vent | set_interval | reboot | raw"},
                        {"name": "payload", "type": "object", "desc": "指令参数"}],
             "body": {"node": "node-a1", "action": "irrigate", "payload": {"seconds": 30}},
             "board": False},
            {"method": "POST", "path": "/api/farm/commands/{id}/ack", "desc": "指令执行回执",
             "params": [{"name": "id", "type": "string", "required": True, "desc": "指令 ID"},
                        {"name": "ok", "type": "boolean", "desc": "是否执行成功"},
                        {"name": "result", "type": "any", "desc": "返回内容，如最新读数"}],
             "body": {"ok": True, "result": {"airTemp": 26.4}},
             "board": True},
            {"method": "POST", "path": "/api/farm/simulate", "desc": "生成一条演示数据（无硬件时预览面板用）",
             "params": [{"name": "node", "type": "string", "desc": "节点 ID，默认 demo-node"}],
             "body": {"node": "demo-node"}, "board": False},
            {"method": "GET", "path": "/api/docs", "desc": "获取本页接口清单（结构化数据）",
             "params": [], "board": False},
        ]},
    ]


# --------------------------------------------------------------------------- #
# 路由处理
# --------------------------------------------------------------------------- #
class FarmAPI:
    def __init__(self, path: str):
        self.store = FarmStore(path)

    def log(self, msg: str) -> None:
        print("[%s] %s" % (time.strftime("%Y-%m-%d %H:%M:%S"), msg), flush=True)

    @staticmethod
    def client_ip(handler) -> str:
        """规范化来源 IP：兼容 IPv6、IPv4-mapped 与 X-Forwarded-For 链。"""
        text = (handler.headers.get("X-Forwarded-For") or "").split(",")[0].strip() \
            or handler.client_address[0]
        text = str(text or "").strip()
        if text.startswith("["):
            end = text.find("]")
            if end > 0:
                text = text[1:end]
        try:
            obj = ipaddress.ip_address(text)
        except ValueError:
            return text
        mapped = getattr(obj, "ipv4_mapped", None)
        return str(mapped) if mapped else str(obj)

    def dispatch(self, handler, method: str, path: str, body: dict) -> None:
        store = self.store

        if path == "/api/farm/metrics" and method == "GET":
            handler._ok({"metrics": METRICS, "commands": COMMAND_PRESETS})
            return

        if path == "/api/farm/state" and method == "GET":
            nodes = store.nodes()
            latest = store.latest()
            handler._ok({
                "nodes": nodes,
                "latest": latest,
                "metrics": METRICS,
                "commands": COMMAND_PRESETS,
                "queue": store.commands(limit=8),
                "updatedAt": now_str(),
            })
            return

        if path == "/api/farm/nodes":
            if method == "GET":
                handler._ok({"nodes": store.nodes()})
            elif method == "POST":
                node = store.upsert_node(body or {})
                self.log("农场节点注册：%s（%s）" % (node.get("name"), node.get("id")))
                handler._ok({"node": node})
            else:
                handler._fail("方法不被支持", 405, "method_not_allowed")
            return

        if path.startswith("/api/farm/nodes/"):
            node_id = path[len("/api/farm/nodes/"):]
            if method == "PUT":
                payload = dict(body or {})
                payload["id"] = node_id
                node = store.upsert_node(payload)
                handler._ok({"node": node})
            elif method == "DELETE":
                if store.delete_node(node_id):
                    handler._ok({"deleted": node_id})
                else:
                    handler._fail("节点不存在", 404, "not_found")
            else:
                handler._fail("方法不被支持", 405, "method_not_allowed")
            return

        if path == "/api/farm/telemetry":
            if method == "GET":
                handler._ok({"telemetry": store.telemetry(
                    node=(body or {}).get("node") or "",
                    limit=(body or {}).get("limit") or 200)})
            elif method == "POST":
                payload = body or {}
                node = str(payload.get("node") or "").strip()
                if not node:
                    handler._fail("缺少 node 字段", 400, "bad_request")
                    return
                data = payload.get("data")
                if not isinstance(data, dict) or not data:
                    handler._fail("data 必须是非空对象", 400, "bad_request")
                    return
                row = store.add_telemetry(node, data, self.client_ip(handler))
                handler._ok({"telemetry": row, "receivedAt": row["ts"]})
            else:
                handler._fail("方法不被支持", 405, "method_not_allowed")
            return

        if path == "/api/farm/command" and method == "POST":
            payload = body or {}
            node = str(payload.get("node") or "").strip()
            action = str(payload.get("action") or "").strip()
            if not node or not action:
                handler._fail("缺少 node 或 action", 400, "bad_request")
                return
            command = store.add_command(node, action, payload.get("payload") or {})
            self.log("下发农场指令：%s -> %s %s" % (action, node, command.get("payload")))
            handler._ok({"command": command})
            return

        if path == "/api/farm/commands" and method == "GET":
            rows = store.commands(node=(body or {}).get("node") or "",
                                  status=(body or {}).get("status") or "",
                                  limit=(body or {}).get("limit") or 50)
            store.mark_sent(rows)
            handler._ok({"commands": rows})
            return

        if path.startswith("/api/farm/commands/") and path.endswith("/ack") and method == "POST":
            command_id = path[len("/api/farm/commands/"):-len("/ack")]
            payload = body or {}
            command = store.ack_command(command_id, bool(payload.get("ok", True)), payload.get("result"))
            if not command:
                handler._fail("指令不存在", 404, "not_found")
            else:
                handler._ok({"command": command})
            return

        if path == "/api/farm/simulate" and method == "POST":
            payload = body or {}
            node = str(payload.get("node") or "demo-node").strip()
            store.upsert_node({"id": node, "name": node, "model": "SIMULATOR", "location": "演示"})
            data = {
                "airTemp": round(random.uniform(18, 31), 1),
                "airHumidity": round(random.uniform(38, 78), 1),
                "light": int(random.uniform(3000, 46000)),
                "co2": int(random.uniform(420, 1150)),
                "soilMoisture": round(random.uniform(28, 72), 1),
                "soilTemp": round(random.uniform(14, 27), 1),
                "soilEc": round(random.uniform(0.4, 2.6), 2),
                "soilPh": round(random.uniform(5.2, 7.6), 2),
            }
            row = store.add_telemetry(node, data, "127.0.0.1")
            handler._ok({"telemetry": row})
            return

        handler._fail("未知接口：%s" % path, 404, "not_found")
