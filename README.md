# 米家温湿度计 3 mini 桌面显示

Windows 11 · Rainmeter 非官方插件 · 1.1.0 · [English](README.en.md)

在电脑桌面查看室温、相对湿度和最近更新时间。电脑直接接收温湿度计的蓝牙广播，无需网关、刷机或常驻手机连接。日常读取在本机完成。

![Rainmeter 实际加载的面板，模拟温度 23.6 摄氏度，模拟湿度 58%](preview.png)

截图来自独立 Rainmeter 实例，读数为模拟值。实际背景随壁纸变化。

## 使用前核对型号

仅针对一台原厂固件 **MJWSD06MMC**（MiBeacon v5，产品 ID 0x55B5）。请看设备背面型号。其他米家温湿度计未验证。电脑须支持低功耗蓝牙。请只连接自己有权使用的设备。

## 第一次安装

[下载 Windows x64 安装包](https://github.com/White030/MiClimate/releases/download/v1.1.0/MiClimate-1.1.0-Windows-x64.zip) · [SHA-256 校验值](https://github.com/White030/MiClimate/releases/download/v1.1.0/SHA256SUMS.txt)

1. 安装 [Rainmeter](https://www.rainmeter.net/) 4.5 标准版并启动一次。安装 [Python 3.12 x64](https://www.python.org/downloads/windows/)，保留 Python Launcher、pip 和 Tcl/Tk。
2. 将安装包全部解压到本地目录，用普通权限双击 **Install.cmd**。程序从 PyPI 获取锁定的依赖，校验文件、运行测试，在 Rainmeter 的 Skins 目录生成 MiClimate。不要在云盘共享目录安装。现有同名目录不会被覆盖。
3. 在米家 App 绑定设备，按说明短按侧键开启广播，退出设备详情页。长按可能重置设备。附近只保留一台同型号设备。
4. 打开安装完成时显示的 MiClimate 文件夹，选择下面一种方式。已有有效绑定的用户可跳过此步。
5. 在 Rainmeter 管理窗口点击「全部刷新」，选择 **MiClimate → MiClimate.ini → 加载**。温度、湿度可能先后出现，请等几分钟。

| 绑定方式 | 适用情况 | 操作 |
|---|---|---|
| Bind-Local.cmd | 已有自己设备的 Bind Key | 在本机窗口输入 32 位十六进制密钥，收到广播后点校验 |
| Bind-QR.cmd | 设备在小米中国大陆区 | 用米家 App 扫码，确认授权，退出设备详情页，等待匹配和验证 |

扫码会联系小米服务并读取账号下的家庭、设备列表和匹配设备的密钥。扫码属于第三方接入，可能失效。无需向开发者发送登录凭据。详见[数据与安全](SECURITY.md)。

## 用起来以后

- 时间显示温度或湿度中较新的上报时间，不能代表两项同时更新。各项超过 24 小时显示横线。后台还可保存电量，面板只显示温湿度。
- **一直是横线**　先核对型号、蓝牙与绑定。将设备移近电脑，关闭手机详情页，刷新该皮肤。设备重置或换 Windows 用户后要重新绑定。
- **安装中断**　检查 py -3.12 --version、网络和目录权限。哈希校验失败时停止，勿跳过校验。若提示已有 MiClimate，保留旧目录。
- **升级与回退**　先卸载皮肤，等一分钟。把原皮肤目录完整备份到 Skins 之外，另存原源码和本地数据。移出旧皮肤后再安装。回退时卸载新版并移出，将备份放回原路径并刷新。旧版依赖的源码路径要保持有效。
- **暂停或卸载**　在 Rainmeter 卸载该皮肤，约一分钟后监听停止。确认退出后可移出安装目录。用户数据单独保留，位置见安全说明。安装程序不添加登录启动项。

## 验证范围与版本

1.1.0 新增安装入口、依赖校验、绑定快捷入口和登录网络限制。1.0.4 为原始桌面版。已验证隔离安装、拒绝覆盖、模拟广播、离线授权流程和 Rainmeter 模拟读数。Windows 蓝牙实测已收到匹配型号的加密广播。已在一台设备上完成米家扫码绑定，温度与湿度均能读取。两项可能相隔数分钟上报。安装需联网，依赖上游服务可用。仅作环境参考，不用于安全告警，无精度或服务保证。

开发测试需先把锁定依赖安装到源码目录的 vendor。运行 python -m pip install --require-hashes --no-deps --only-binary=:all: --target vendor -r requirements.txt 后执行 python -B -m unittest discover。第三方说明见 [THIRD_PARTY.md](THIRD_PARTY.md)。

## 版权与许可

Copyright (c) 2027 White030

本项目的原创代码和文档采用 [MIT 许可证](LICENSE)。分发软件副本或其中的实质性部分时，请保留版权声明和许可声明。第三方组件沿用[各自的许可证](THIRD_PARTY.md)。
