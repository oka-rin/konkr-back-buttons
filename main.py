"""Decky backend for the two KONKR Pocket FIT Elite grip buttons."""
import asyncio
import time
from pathlib import Path

DRIVER = Path("/sys/bus/serial/drivers/konkr_sysbtn")
MODEL = Path("/proc/device-tree/model")
FILES = {"left": "key_lc_back", "right": "key_rc_back"}
# Only offer documented joystick codes with known individual labels.
TARGETS = {
    "factory": (255, 255),
    "L3": (1, 13), "R3": (1, 14),
    "A": (1, 1), "B": (1, 2), "X": (1, 3), "Y": (1, 4),
    "LB": (1, 11), "RB": (1, 12), "LT": (1, 15), "RT": (1, 16),
    "Select": (1, 5), "Start": (1, 6),
}
NAMES = {v: k for k, v in TARGETS.items()}


class MappingError(Exception):
    pass


def _device():
    if not MODEL.exists() or MODEL.read_bytes().rstrip(b"\0\n") != b"KONKR Pocket FIT Elite":
        raise MappingError("仅支持 KONKR Pocket FIT Elite")
    found = [p for p in DRIVER.glob("serial*-*")
             if all((p / f).is_file() for f in FILES.values())]
    if len(found) != 1:
        raise MappingError("没有找到唯一的背键设备，请检查系统驱动")
    return found[0]


def _read(path):
    for attempt in range(3):
        try:
            fields = path.read_text(encoding="ascii").split()
            if len(fields) == 2:
                value = tuple(map(int, fields))
                if all(0 <= v <= 255 for v in value):
                    return value
        except (OSError, ValueError):
            pass
        if attempt < 2:
            time.sleep(0.08)
    raise MappingError("读取手柄失败，请刷新")


def _snapshot(device):
    result = {}
    for side, filename in FILES.items():
        raw = _read(device / filename)
        result[side] = NAMES.get(raw, f"unknown:{raw[0]},{raw[1]}")
    return result


def _save(device, side, target, expected):
    if not all(isinstance(v, str) for v in (side, target, expected)):
        raise MappingError("无效的按键参数")
    if side not in FILES or target not in TARGETS:
        raise MappingError("不支持这个映射")
    path = device / FILES[side]
    old = _read(path)
    if old not in NAMES:
        raise MappingError("当前为未知映射，已保留原设置")
    if NAMES[old] != expected:
        raise MappingError("设置已更改，请刷新后重试")
    value = TARGETS[target]
    if value != old:
        try:
            path.write_text(f"{value[0]} {value[1]}\n", encoding="ascii")
        except OSError:
            # A lost acknowledgement does not mean the MCU missed the write.
            # Read it back instead of repeating a persistent write.
            pass
        time.sleep(0.08)
    current = _snapshot(device)
    if current[side] != target:
        raise MappingError("手柄未确认此映射，请刷新检查")
    return current


def _run(operation, *args):
    try:
        return {"ok": True, "buttons": operation(_device(), *args), "options": list(TARGETS)}
    except MappingError as err:
        return {"ok": False, "error": str(err)}
    except OSError:
        return {"ok": False, "error": "无法访问手柄驱动，请检查权限"}


class Plugin:
    def __init__(self):
        self._lock = asyncio.Lock()

    async def get_mappings(self):
        async with self._lock:
            return await asyncio.to_thread(_run, _snapshot)

    async def set_mapping(self, side, target, expected):
        async with self._lock:
            return await asyncio.to_thread(_run, _save, side, target, expected)

    async def _main(self):
        pass

    async def _unload(self):
        pass
