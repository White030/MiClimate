# 数据与安全 / Security

- 日常监听使用 Windows BLE 和本机文件。密钥经当前用户的 Windows DPAPI 保护后存放在 %LOCALAPPDATA%\MiClimate\bind.dpapi。同一用户下运行的软件可能读取它。更换绑定会替换密钥。只有在可信电脑上使用。
- %LOCALAPPDATA%\MiClimate\last24.json 和皮肤 @Resources 下的 climate.dat、pulse 是本地数据。测量历史在运行时滚动保留约 24 小时，停用后旧文件可能继续存在。读数未加密。不要共享皮肤安装目录、恢复文件、设备地址或密钥。退出后再按需清理自己的数据。
- 安装时向 PyPI 下载组件。扫码或使用旧版交互登录入口会连接小米，读取设备清单，使用会话数据和密钥。登录依赖可能更改，第三方服务适用其自身条款。优先本地导入。扫码时核对授权页面。不要公开二维码、日志、验证码、密码、账号或真实读数截图。
- 未添加遥测、自动更新或启动项。Rainmeter 本身的启动行为由用户配置。不要安装来源不明的皮肤或以管理员权限运行。发现问题先停用组件，通过私密渠道仅提供脱敏的版本、步骤和错误类型。
- 1.1.0 的检查覆盖发布文件、依赖版本、Windows 凭据保护往返、安装失败、地址限制和模拟数据。已完成一次实机扫码验证。安装脚本未签名，未经过独立安全审计。联网绑定可受服务端变化影响。安装前复核依赖公告。

## English

The current Windows account protects the bind key with DPAPI. Other programs running as that user may access it. A new binding replaces the old key. Plaintext readings and caches in the paths above may persist after shutdown. Keep these directories out of shared storage. Use only trusted installations.

PyPI supplies dependencies at install time. QR and legacy interactive login contact Xiaomi and process account, home, device and session information. Prefer local import. Regular monitoring uses local BLE. No added telemetry, updater or startup task. Never post secrets, account identifiers, QR codes or raw logs. Stop the component and report sanitized steps privately. Checks are limited to version 1.1.0 and do not constitute an independent audit. QR sign-in was tested with one device. Service compatibility may change. The installer is unsigned.
