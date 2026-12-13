# 开发与运行环境

检验工位计划在 Windows 上使用现有的微雪 USB-CAN 接口，首版采用经典 CAN。设计目标是风扇板脱离电脑后仍能独立控温，待上板验证。具体板型、SDK 版本和实物接线仍待登记。[台架硬件](hardware.md)

| 用途 | 环境与检查方法 |
| --- | --- |
| 仓库静态检查 | Python 3.11 及以上版本和标准库可运行 [tools/check_repository.py](../tools/check_repository.py) 的样例与链接检查 |
| 电脑端 C 回归 | Python 3.11+，GCC 或兼容 C99 的编译器，按[测试说明](../tests/README.md)执行。无需设备驱动 |
| STM32 固件开发 | 根据板卡丝印确认 MCU、原理图、下载接口和引脚，再登记编译器、固件包和构建方式 |
| USB-CAN 联调 | 按实物型号选择 Windows 驱动和 SDK，先用厂家示例验证所用通道能收发一帧，再接入电脑程序 |
| Python 调用厂家库 | Python 进程与 DLL 位数要匹配。现成 CAN 库能否直接驱动这款适配器仍待实测 |

联调时记录软件版本、供电、总线速率和时间戳来源。电脑显示的接收时刻包含主机与 USB 调度时间。[USB-CAN 驱动和示例](https://www.waveshare.com/wiki/USB-CAN-FD)
