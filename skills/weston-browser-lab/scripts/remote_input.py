#!/usr/bin/env python3
"""Clone a deployed touchscreen's axes/udev policy and inject one action."""

import argparse
import fcntl
import glob
import os
import struct
import subprocess
import time


UI_DEV_CREATE = 0x5501
UI_DEV_DESTROY = 0x5502
UI_SET_EVBIT = 0x40045564
UI_SET_KEYBIT = 0x40045565
UI_SET_ABSBIT = 0x40045567
UI_SET_PROPBIT = 0x4004556E
EV_SYN, EV_KEY, EV_ABS = 0, 1, 3
SYN_REPORT = 0
BTN_TOUCH = 0x14A
INPUT_PROP_DIRECT = 1
ABS_X, ABS_Y = 0x00, 0x01
ABS_MT_SLOT = 0x2F
ABS_MT_POSITION_X, ABS_MT_POSITION_Y = 0x35, 0x36
ABS_MT_TRACKING_ID = 0x39
UDEV_CLONE_KEYS = ("WL_OUTPUT", "LIBINPUT_CALIBRATION_MATRIX", "ID_SEAT")

KEYS = {
    "esc": 1, "escape": 1, "backspace": 14, "tab": 15, "enter": 28,
    "ctrl": 29, "shift": 42, "space": 57, "f5": 63, "home": 102,
    "up": 103, "pageup": 104, "left": 105, "right": 106,
    "end": 107, "down": 108, "pagedown": 109,
}
KEYS.update({chr(ord("a") + i): code for i, code in enumerate(
    [30, 48, 46, 32, 18, 33, 34, 35, 23, 36, 37, 38, 50,
     49, 24, 25, 16, 19, 31, 20, 22, 47, 17, 45, 21, 44]
)})


def ioctl_read(length, type_char, number):
    return (2 << 30) | (length << 16) | (ord(type_char) << 8) | number


def device_name(fd):
    buf = bytearray(256)
    fcntl.ioctl(fd, ioctl_read(len(buf), "E", 0x06), buf, True)
    return bytes(buf).split(b"\0", 1)[0].decode(errors="replace")


def abs_info(fd, axis):
    buf = bytearray(24)
    fcntl.ioctl(fd, ioctl_read(len(buf), "E", 0x40 + axis), buf, True)
    value, minimum, maximum, fuzz, flat, resolution = struct.unpack("6i", buf)
    return {
        "value": value, "min": minimum, "max": maximum,
        "fuzz": fuzz, "flat": flat, "resolution": resolution,
    }


def udev_properties(path):
    result = subprocess.run(
        ["udevadm", "info", "-q", "property", "-n", path],
        capture_output=True, text=True, check=True,
    )
    return dict(
        line.split("=", 1) for line in result.stdout.splitlines() if "=" in line
    )


def is_touchscreen(path):
    return udev_properties(path).get("ID_INPUT_TOUCHSCREEN") == "1"


def udev_rule_value(value):
    return value.replace("\\", "\\\\").replace('"', '\\"')


def install_touch_rule(name, source_properties):
    rule_dir = "/run/udev/rules.d"
    os.makedirs(rule_dir, mode=0o755, exist_ok=True)
    rule_path = os.path.join(rule_dir, f"99-codex-touch-{os.getpid()}.rules")
    assignments = [
        'ENV{ID_INPUT}="1"',
        'ENV{ID_INPUT_TOUCHSCREEN}="1"',
    ]
    for key in UDEV_CLONE_KEYS:
        if key in source_properties:
            assignments.append(
                f'ENV{{{key}}}="{udev_rule_value(source_properties[key])}"'
            )
    rule = (
        'ACTION=="add", SUBSYSTEM=="input", KERNEL=="event*", '
        f'ATTRS{{name}}=="{udev_rule_value(name)}", '
        + ", ".join(assignments)
        + "\n"
    )
    with open(rule_path, "x", encoding="utf-8") as stream:
        stream.write(rule)
    subprocess.run(["udevadm", "control", "--reload-rules"], check=True)
    return rule_path


def remove_touch_rule(rule_path):
    try:
        os.unlink(rule_path)
    except FileNotFoundError:
        pass
    subprocess.run(["udevadm", "control", "--reload-rules"], check=True)


def event_for_name(name, timeout=2.0):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        for path in sorted(glob.glob("/dev/input/event*")):
            try:
                fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK)
                try:
                    if device_name(fd) == name:
                        return path
                finally:
                    os.close(fd)
            except OSError:
                continue
        time.sleep(0.05)
    raise RuntimeError(f"virtual input device {name!r} did not appear")


def verify_cloned_policy(event, source_properties):
    actual = udev_properties(event)
    expected = {"ID_INPUT_TOUCHSCREEN": "1"}
    expected.update(
        (key, source_properties[key])
        for key in UDEV_CLONE_KEYS if key in source_properties
    )
    mismatches = [
        f"{key}={actual.get(key)!r} (expected {value!r})"
        for key, value in expected.items() if actual.get(key) != value
    ]
    if mismatches:
        raise RuntimeError("virtual touchscreen policy mismatch: " + "; ".join(mismatches))
    return sorted(expected)


def find_touchscreen(requested=None):
    paths = [requested] if requested else sorted(glob.glob("/dev/input/event*"))
    for path in paths:
        if path and os.path.exists(path) and is_touchscreen(path):
            fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK)
            try:
                try:
                    x = abs_info(fd, ABS_MT_POSITION_X)
                    y = abs_info(fd, ABS_MT_POSITION_Y)
                    x_axis, y_axis = ABS_MT_POSITION_X, ABS_MT_POSITION_Y
                except OSError:
                    x = abs_info(fd, ABS_X)
                    y = abs_info(fd, ABS_Y)
                    x_axis, y_axis = ABS_X, ABS_Y
                return path, device_name(fd), x, y, x_axis, y_axis
            finally:
                os.close(fd)
    raise SystemExit("no deployed touchscreen event device found")


def emit(fd, event_type, code, value):
    now = time.time()
    sec = int(now)
    usec = int((now - sec) * 1_000_000)
    os.write(fd, struct.pack("llHHi", sec, usec, event_type, code, value))


def sync(fd):
    emit(fd, EV_SYN, SYN_REPORT, 0)


def create_device(name, event_bits, key_bits=(), abs_ranges=None, direct=False):
    fd = os.open("/dev/uinput", os.O_WRONLY | os.O_NONBLOCK)
    for bit in event_bits:
        fcntl.ioctl(fd, UI_SET_EVBIT, bit)
    for bit in key_bits:
        fcntl.ioctl(fd, UI_SET_KEYBIT, bit)
    abs_ranges = abs_ranges or {}
    for axis in abs_ranges:
        fcntl.ioctl(fd, UI_SET_ABSBIT, axis)
    if direct:
        try:
            fcntl.ioctl(fd, UI_SET_PROPBIT, INPUT_PROP_DIRECT)
        except OSError:
            pass
    arrays = [[0] * 64 for _ in range(4)]
    for axis, (minimum, maximum) in abs_ranges.items():
        arrays[1][axis] = minimum
        arrays[0][axis] = maximum
    header = struct.pack(
        "80sHHHHI", name.encode("ascii", errors="ignore")[:79],
        3, 0x1D6B, 0x0104, 1, 0,
    )
    os.write(fd, header + struct.pack("256i", *sum(arrays, [])))
    fcntl.ioctl(fd, UI_DEV_CREATE)
    time.sleep(0.35)
    return fd


def destroy(fd):
    try:
        fcntl.ioctl(fd, UI_DEV_DESTROY)
    finally:
        os.close(fd)


def touch_device(source):
    path, name, x, y, _, _ = find_touchscreen(source)
    source_properties = udev_properties(path)
    ranges = {
        ABS_X: (x["min"], x["max"]), ABS_Y: (y["min"], y["max"]),
        ABS_MT_SLOT: (0, 0),
        ABS_MT_POSITION_X: (x["min"], x["max"]),
        ABS_MT_POSITION_Y: (y["min"], y["max"]),
        ABS_MT_TRACKING_ID: (0, 65535),
    }
    clone_name = f"codex-clone-touch-{os.getpid()}"
    rule_path = install_touch_rule(clone_name, source_properties)
    fd = None
    try:
        fd = create_device(
            clone_name, [EV_KEY, EV_ABS], [BTN_TOUCH], ranges, True
        )
        subprocess.run(["udevadm", "settle", "--timeout=2"], check=True)
        clone_event = event_for_name(clone_name)
        cloned_keys = verify_cloned_policy(clone_event, source_properties)
    except Exception:
        if fd is not None:
            destroy(fd)
        raise
    finally:
        remove_touch_rule(rule_path)
    return fd, path, name, x, y, cloned_keys


def validate_point(x, y, x_info, y_info):
    if not x_info["min"] <= x <= x_info["max"]:
        raise SystemExit(f"X outside deployed range {x_info['min']}..{x_info['max']}")
    if not y_info["min"] <= y <= y_info["max"]:
        raise SystemExit(f"Y outside deployed range {y_info['min']}..{y_info['max']}")


def touch_down(fd, x, y, tracking_id=1):
    emit(fd, EV_ABS, ABS_MT_SLOT, 0)
    emit(fd, EV_ABS, ABS_MT_TRACKING_ID, tracking_id)
    emit(fd, EV_ABS, ABS_MT_POSITION_X, x)
    emit(fd, EV_ABS, ABS_MT_POSITION_Y, y)
    emit(fd, EV_ABS, ABS_X, x)
    emit(fd, EV_ABS, ABS_Y, y)
    emit(fd, EV_KEY, BTN_TOUCH, 1)
    sync(fd)


def touch_move(fd, x, y):
    emit(fd, EV_ABS, ABS_MT_POSITION_X, x)
    emit(fd, EV_ABS, ABS_MT_POSITION_Y, y)
    emit(fd, EV_ABS, ABS_X, x)
    emit(fd, EV_ABS, ABS_Y, y)
    sync(fd)


def touch_up(fd):
    emit(fd, EV_KEY, BTN_TOUCH, 0)
    emit(fd, EV_ABS, ABS_MT_TRACKING_ID, -1)
    sync(fd)


def do_tap(source, x, y, normalized=False):
    fd, path, name, xi, yi, cloned_keys = touch_device(source)
    try:
        if normalized:
            if not 0 <= x <= 1000 or not 0 <= y <= 1000:
                raise SystemExit("normalized coordinates must be 0..1000")
            x = round(xi["min"] + (xi["max"] - xi["min"]) * x / 1000)
            y = round(yi["min"] + (yi["max"] - yi["min"]) * y / 1000)
        validate_point(x, y, xi, yi)
        touch_down(fd, x, y)
        time.sleep(0.09)
        touch_up(fd)
        time.sleep(0.1)
        print(f"injected touch via clone of {path} ({name}) at raw {x},{y}")
        print("cloned udev policy: " + ",".join(cloned_keys))
    finally:
        destroy(fd)


def do_swipe(source, x1, y1, x2, y2, duration):
    if not 0.05 <= duration <= 5.0:
        raise SystemExit("duration must be between 0.05 and 5 seconds")
    fd, path, name, xi, yi, cloned_keys = touch_device(source)
    try:
        validate_point(x1, y1, xi, yi)
        validate_point(x2, y2, xi, yi)
        steps = max(4, min(120, int(duration * 40)))
        touch_down(fd, x1, y1)
        for step in range(1, steps + 1):
            ratio = step / steps
            touch_move(fd, round(x1 + (x2 - x1) * ratio),
                       round(y1 + (y2 - y1) * ratio))
            time.sleep(duration / steps)
        touch_up(fd)
        time.sleep(0.1)
        print(f"injected swipe via clone of {path} ({name})")
        print("cloned udev policy: " + ",".join(cloned_keys))
    finally:
        destroy(fd)


def do_key(chord):
    names = [part.strip().lower() for part in chord.split("+") if part.strip()]
    if not names or any(name not in KEYS for name in names):
        raise SystemExit("unsupported key chord: " + chord)
    codes = [KEYS[name] for name in names]
    fd = create_device("codex-remote-keyboard", [EV_KEY], codes)
    try:
        for code in codes:
            emit(fd, EV_KEY, code, 1)
            sync(fd)
        time.sleep(0.06)
        for code in reversed(codes):
            emit(fd, EV_KEY, code, 0)
            sync(fd)
        time.sleep(0.1)
    finally:
        destroy(fd)
    print("injected key")


def do_probe(source):
    fd, path, name, _, _, cloned_keys = touch_device(source)
    try:
        print(f"verified virtual touchscreen clone of {path} ({name})")
        print("cloned udev policy: " + ",".join(cloned_keys))
    finally:
        destroy(fd)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-device")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("probe-clone")
    raw = sub.add_parser("tap-raw")
    raw.add_argument("x", type=int)
    raw.add_argument("y", type=int)
    norm = sub.add_parser("tap-normalized")
    norm.add_argument("x", type=int)
    norm.add_argument("y", type=int)
    swipe = sub.add_parser("swipe-raw")
    swipe.add_argument("x1", type=int)
    swipe.add_argument("y1", type=int)
    swipe.add_argument("x2", type=int)
    swipe.add_argument("y2", type=int)
    swipe.add_argument("duration", type=float, nargs="?", default=0.5)
    key = sub.add_parser("key")
    key.add_argument("chord")
    args = parser.parse_args()
    if args.command == "probe-clone":
        do_probe(args.source_device)
    elif args.command == "tap-raw":
        do_tap(args.source_device, args.x, args.y)
    elif args.command == "tap-normalized":
        do_tap(args.source_device, args.x, args.y, normalized=True)
    elif args.command == "swipe-raw":
        do_swipe(args.source_device, args.x1, args.y1, args.x2, args.y2,
                 args.duration)
    else:
        do_key(args.chord)


if __name__ == "__main__":
    main()
