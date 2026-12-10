# AC 项目借鉴了什么

当前交付是设计与补件清单。下表注明已用于设计讨论的来源，以及仍待评估的更新方案。截至 2026-12-10，仓库尚未集成下列项目的源码。

## 已借鉴的设计

| 功能 | 从项目中借鉴的内容 | 本项目的处理 |
| --- | --- | --- |
| 温度回差 | 树莓派的 GPIO 风扇配置分别设置启动温度和回差，示例为 55 °C 启动、45 °C 停止。[原始配置](https://github.com/raspberrypi/linux/blob/rpi-6.12.y/arch/arm/boot/dts/overlays/gpio-fan-overlay.dts#L63-L66) | STM32 本地判断，首轮测试用 40 °C 启动、38 °C 停止，具体数值由项目自行确定 |
| 本地自动与外部控制、实际转动反馈 | Linux 的 AMC6821 驱动分别暴露控制模式、目标、实测转速及故障状态。[驱动接口说明](https://github.com/torvalds/linux/blob/master/Documentation/hwmon/amc6821.rst) | 电脑显式接管。记录时区分“已要求启动”和“已观察到转动”。采购表选用四线风扇，AMC6821 芯片无需随之采购 |

## 后续候选

| 项目 | 准备用它研究什么 | 采用前需要核实什么 |
| --- | --- | --- |
| [Mercedes-Benz ARDEP](https://github.com/mercedes-benz/ardep) | 参考车载原型平台如何组织应用、诊断服务和固件更新 | 上游使用专用硬件和 Zephyr，需判断哪些流程适合本台架 |
| [OpenBLT 的 STM32F4 Flash 实现](https://github.com/feaser/openblt/blob/master/Target/Source/ARMCM4_STM32F4/flash.c) | 参考固件分块暂存、写 Flash 和读回核对 | 确认实际主控移植、Flash 分区和电脑工具对微雪 USB-CAN 的支持 |
| [iso14229 固件更新示例](https://github.com/driftregion/iso14229/tree/main/examples/fwupdate) | 参考通过诊断服务分段下载固件，以及设备和电脑客户端的分工 | 示例依赖 Zephyr 与 MCUboot，实际目标板、存储布局及恢复流程需单独验证 |

实际引入代码时再登记具体版本或提交、文件、许可证和实物验证结果。风扇、探头和电源的原厂规格集中在[硬件清单](hardware.md)。
