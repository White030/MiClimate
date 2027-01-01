# MiClimate 1.0.4 · 米家温湿度计 3 mini

Windows 11 + 64 位 Python 3.12 + Rainmeter。使用原厂 MJWSD06MMC 的 MiBeacon v5，仅读取 FE95 广播，产品 ID 0x55B5。无需配对到 Windows，不写设备，不刷新固件。首次需要设备本人的有效 Bind Key，日常接收不访问云端。

## 首次使用

已导入的设备无需重复登录。首次绑定后可在工具目录执行 `pythonw -B scan_once.pyw`，用米家 App 扫码授权，退出手机设备详情页，等待本机接收该温湿度计的加密广播。成功后自动关闭，日常只需 Rainmeter。仅支持中国大陆区，附近仅保留一台该型号。以下为绑定与备用手动导入方法。

1. 在米家 App 内绑定设备，按官方说明短按侧键开启广播。长按可能重置设备。
2. 若已持有本台密钥，从工具目录运行 `pythonw -B import_key.pyw`，在本机输入 32 位十六进制值。可选的 `pythonw -B import_key.pyw --cloud` 使用 xiaomi-ble 的第三方登录流程，向小米中国大陆区查询账号下设备并匹配在场的这一台。只在自己授权后运行，保持附近只有一台同款。小米风控或二次验证可能导致失败，不能保证各区账号通用。不要发送密码、密钥或验证码给其他人。
3. 每次打开导入窗口后，都要等它提示「收到温湿度计广播，可继续」再点登录。没有收到新帧时不会提交账号。等待含测量对象的加密广播，校验通过才保存。通过 Windows DPAPI 仅供当前用户解封，账户密码不写入文件。设备重置、换机或换 Windows 用户后重新导入。未拿到密钥时面板保留空读数。
4. 在 Rainmeter 管理里加载 MiClimate / MiClimate.ini。皮肤加载时启动后台，卸载后约一分钟退出。没有单独的 Windows 启动项。皮肤已安装时不要覆盖。如迁移到新机，重新安装依赖后运行 `python -B build.py 新的空闲目标路径`，目标必须尚不存在，目录名 MiClimate，随后在 Rainmeter 中刷新并加载。保留工具目录。

## 读数与存储

版本 1.0.3 已适配原厂 0x4801 温度与 0x4802 湿度。电量继续由后台记录，皮肤仅显示温湿度和最后更新时间。

- 温度、湿度、电量来自各自的认证广播，可能分时上报。时间取温度或湿度最近一次有效上报，超过 24 小时不显示该项。不把电压推算成电量。
- `%LOCALAPPDATA%\MiClimate\last24.json` 每分钟仅留最后上报的各项值。每行依次为 Unix 秒、摄氏温度、相对湿度百分比、电量百分比。运行中滚动保留 24 小时。首次安装不能补回过去的 24 小时，停机期间不会采集。
- 密钥文件为同目录 bind.dpapi。皮肤的 @Resources/climate.dat 为本地显示缓存，pulse 为心跳。勿分享它们。账号登录组件不随接收端启动，独立于 CoffeePanel。若接收暂停，先检查蓝牙，再单独刷新本皮肤。

## 技术与限制

本地 vendor 使用 Python/WinRT 和 cryptography，登录依赖在 login 中。原厂可能更改协议，后台共用蓝牙适配器，睡眠、信号遮挡或连接手机时可能丢包。使用 `python -B test_reader.py` 运行合成测试。仅作个人环境记录，无精度保证。

参考 [小米说明](https://www.mi.com/my/support/faq/details/KA-573296/)、[xiaomi-ble 解析器](https://github.com/Bluetooth-Devices/xiaomi-ble/blob/main/src/xiaomi_ble/parser.py)、[Home Assistant Xiaomi BLE](https://www.home-assistant.io/integrations/xiaomi_ble/)。

## 从源码恢复 / Restore from source

在固定可写目录保留源码。先在全新目录用 64 位 Python 3.12（含 Tk）安装接收端，再做合成测试。手动输入已有密钥时只需接收端。以下最后一条仅供需要扫码或交互登录时使用，按登录组件所需的子集安装，不安装完整智能家居平台。

~~~powershell
python -m pip install --no-deps --target vendor -r requirements.txt
python -B test_reader.py
python -m pip install --no-deps --target login -r requirements-login.txt
~~~

另装 Rainmeter。生成皮肤会写入当前源码路径，所以不要提交生成目录。换机重新授权，不复制密钥或缓存。第三方包按各自许可证单独安装，版本清单取自本地环境。xiaomi-ble 使用 Apache-2.0，cloud 模块保留 MIT 来源说明。系统字体、Rainmeter、依赖与设备数据未随附。

### English quick start

MiClimate 1.0.4 displays indoor temperature and humidity from an authorized MJWSD06MMC via passive BLE on Windows 11. Install Rainmeter and 64-bit Python 3.12 with Tk. Keep the source directory in place. Run the first two commands above for the listener and synthetic tests. The last command installs optional sign-in dependencies only.

Enable broadcasts in the vendor app. Use pythonw -B import_key.pyw to enter your own bind key locally. Alternatively, pythonw -B scan_once.pyw contacts Xiaomi for QR authorization in mainland China. Keep only one matching device nearby. Credentials must be enrolled again on a new PC. Never commit account data or keys. Routine listening is local.

Run python -B build.py "<unused-path-to-MiClimate>" with an unused MiClimate folder under the Rainmeter skins directory. Refresh Rainmeter and load MiClimate.ini. Unload the skin to stop the listener after about a minute. Readings expire after 24 hours. Radio conditions, firmware and service changes can interrupt collection. Independent utility provided as is. No accuracy guarantee. Dependencies are installed separately under their own licenses.

### 1.0.4
首次私库快照，含温湿度显示、密钥导入、扫码授权入口及离线测试。Initial private snapshot with display, enrollment and offline tests.
