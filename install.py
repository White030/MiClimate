"""Install into a new Rainmeter skin. Never modify an existing installation."""
import argparse
import configparser
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

SOURCE = Path(__file__).resolve().parent
FILES = ("reader.py", "climate.lua", "build.py", "import_key.pyw", "scan_once.pyw",
         "net_policy.py", "test_reader.py", "requirements.txt", "requirements-login.txt")


def skins():
    ini = Path(os.environ["APPDATA"]) / "Rainmeter/Rainmeter.ini"
    if not ini.is_file():
        raise ValueError("Install Rainmeter and run it once. 请先安装并启动一次 Rainmeter。")
    config = configparser.ConfigParser(interpolation=None, strict=False)
    raw = ini.read_bytes()
    config.read_string(raw.decode("utf-16" if raw.startswith(b'\xff\xfe') else "utf-8-sig"))
    return Path(os.path.expandvars(config.get("Rainmeter", "SkinPath")))


def install(root, sandbox=False):
    if not root.is_absolute() or not root.is_dir() or str(root).startswith("\\\\"):
        raise ValueError("Choose an existing local skins directory.")
    root = root.resolve()
    target = root / "MiClimate"
    if os.path.lexists(target):
        raise ValueError("MiClimate already exists. 已存在，未覆盖。")
    if any(c in str(target) + sys.executable for c in '#[]!"%\r\n'):
        raise ValueError("Unsupported Rainmeter path characters.")
    with tempfile.TemporaryDirectory(dir=root, prefix=".install-") as temp:
        work = Path(temp)
        app = work / "app"
        app.mkdir()
        for name in FILES:
            shutil.copyfile(SOURCE / name, app / name)

        def run(*args):
            subprocess.run([sys.executable, "-I", "-B", "-X", "utf8", *args],
                           cwd=app, check=True)

        for folder, lock in (("vendor", "requirements.txt"), ("login", "requirements-login.txt")):
            print("Installing / 安装依赖", folder, flush=True)
            run("-m", "pip", "--isolated", "--disable-pip-version-check", "install",
                "--quiet", "--no-deps", "--only-binary=:all:", "--require-hashes",
                "--index-url", "https://pypi.org/simple", "--target", folder, "-r", lock)
        # The pinned connector only needs loads(). Keep upstream copyright headers.
        cloud = app / "login/xiaomi_ble/cloud.py"
        code = cloud.read_text(encoding="utf8")
        if code.count("import orjson") != 1 or code.count("orjson.") != code.count("orjson.loads("):
            raise ValueError("Unexpected connector version")
        cloud.write_text(code.replace("import orjson", "import json as orjson  # Modified by MiClimate: standard JSON decoder"), encoding="utf8")
        run("-c", "import sys, os;sys.path.insert(0,os.getcwd());import reader,net_policy;"
            "sys.path[:0]=['login','login/xiaomi_ble'];import cloud,aiohttp,tkinter;"
            "import winrt.windows.devices.bluetooth.advertisement;"
            "assert cloud.XiaomiCloudConnector.to_json('{}')=={};"
            "import unittest;sys.exit(not unittest.main(module='test_reader',exit=False).result.wasSuccessful())")
        skin = work / "skin"
        run("build.py", str(skin))
        ini = skin / "MiClimate.ini"
        content = ini.read_text(encoding="utf16")
        newapp = target / "@Resources/app"
        if str(app / "reader.py") not in content:
            raise ValueError("Invalid listener path")
        content = content.replace(str(app / "reader.py"), str(newapp / "reader.py"))
        if sandbox:
            content = "\n".join(l for l in content.splitlines() if not l.startswith("OnRefreshAction="))+"\n"
        ini.write_text(content, encoding="utf16")
        for shortcut, script in (("Bind-QR", "scan_once.pyw"), ("Bind-Local", "import_key.pyw")):
            launch = '@echo off\npy -3.12 -B -E -s "%~dp0@Resources\\app\\' + script + '"\n'
            (skin / (shortcut + ".cmd")).write_text(launch, encoding="ascii")
        app.rename(skin / "@Resources/app")
        skin.rename(target)
    print("Installed / 已安装", target)
    print("Bind-QR.cmd 扫码或 Bind-Local.cmd 本地导入。Refresh Rainmeter and load MiClimate.ini.")


if __name__ == "__main__":
    print("米家温湿度计 3 mini 桌面显示 · Windows 11 / Rainmeter", flush=True)
    parser = argparse.ArgumentParser()
    parser.add_argument("--sandbox", type=Path)
    args = parser.parse_args()
    try:
        if sys.platform != "win32" or sys.version_info[:2] != (3, 12) or sys.maxsize < 2**32:
            raise ValueError("Windows with Python 3.12 x64 required")
        if not args.sandbox:
            import ctypes
            if ctypes.windll.shell32.IsUserAnAdmin():
                raise ValueError("Run as a standard user. 请使用普通权限运行。")
        if args.sandbox:
            args.sandbox.mkdir(parents=False, exist_ok=False)
        install(args.sandbox if args.sandbox else skins(), bool(args.sandbox))
    except (OSError, ValueError, configparser.Error, subprocess.CalledProcessError) as exc:
        print("Installation stopped / 安装停止", str(exc) if isinstance(exc, ValueError) else type(exc).__name__)
        sys.exit(1)
