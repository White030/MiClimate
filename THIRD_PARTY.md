# 第三方组件 / Third-party notices

安装时从 PyPI 另行获取 Windows x64、CPython 3.12 依赖。版本和 SHA-256 见两份 requirements 文件。未打包第三方软件、系统字体或设备数据。各依赖按自身许可证使用。Dependencies are fetched separately. Refer to each wheel for its license and notices.

| Components | License metadata |
|---|---|
| Python/WinRT runtime and Windows API projections | MIT |
| cryptography | Apache-2.0 OR BSD-3-Clause |
| cffi / pycparser | MIT-0 / BSD-3-Clause |
| typing_extensions, aiohappyeyeballs | PSF-2.0 |
| aiohttp | Apache-2.0 AND MIT |
| aiosignal, multidict, yarl | Apache-2.0 |
| attrs, frozenlist, propcache | MIT |
| idna | BSD-3-Clause |
| pycryptodomex | BSD and public domain components |
| [xiaomi-ble](https://github.com/Bluetooth-Devices/xiaomi-ble) | Apache-2.0 |

The optional sign-in flow uses the cloud module in xiaomi-ble 1.28.0, which credits Piotr Machowski's [Xiaomi-cloud-tokens-extractor](https://github.com/PiotrMachowski/Xiaomi-cloud-tokens-extractor) under MIT. Installation preserves upstream attribution and marks a local change to use the standard JSON decoder. The pinned subset supports this connector only. Do not use it as a general installation of xiaomi-ble.

[Rainmeter](https://www.rainmeter.net/) and [Python](https://www.python.org/) are installed separately. Microsoft YaHei UI and Segoe UI are referenced by name. This project has no affiliation with Xiaomi, Microsoft, Rainmeter or Home Assistant. Product names identify compatibility. Third-party terms and charges may apply.

参考 / References · [小米支持](https://www.mi.com/my/support/faq/details/KA-573296/) · [Home Assistant Xiaomi BLE](https://www.home-assistant.io/integrations/xiaomi_ble/)
