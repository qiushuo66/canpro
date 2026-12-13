# 开源设计参考

以下参考用于对照行为与接口。温控函数由本项目自行实现，未引入这些项目的源码。

## 已借鉴的设计

| 功能 | 从项目中借鉴的内容 | 本项目的处理 |
| --- | --- | --- |
| 温度回差 | 树莓派的 GPIO 风扇配置分别设置启动温度和回差，示例为 55 °C 启动、45 °C 停止。[原始配置](https://github.com/raspberrypi/linux/blob/rpi-6.12.y/arch/arm/boot/dts/overlays/gpio-fan-overlay.dts#L63-L66) | STM32 本地判断，首轮测试用 40 °C 启动、38 °C 停止，具体数值由项目自行确定 |
| 本地自动与外部控制、实际转动反馈 | Linux 的 AMC6821 驱动分别暴露控制模式、目标、实测转速及故障状态。[驱动接口说明](https://github.com/torvalds/linux/blob/master/Documentation/hwmon/amc6821.rst) | 电脑显式接管。记录时区分“已要求启动”和“已观察到转动”。采购表选用四线风扇，AMC6821 芯片无需随之采购 |
| 风扇反馈判定 | [Marlin 风扇检测](https://github.com/MarlinFirmware/Marlin/blob/bugfix-2.1.x/Marlin/src/feature/fancheck.cpp#L61-L135)将输出与测速分开，累计异常并跟踪恢复 | 验证启动宽限、连续异常和复测。不要直接套用打印机的转速阈值或停机策略 |

## 后续候选

| 项目 | 准备用它研究什么 | 采用前需要核实什么 |
| --- | --- | --- |
| [Apache NuttX 模拟目标](https://github.com/apache/nuttx/tree/master/boards/sim/sim/sim) | 在电脑端练习任务组织与系统测试，参考[上游测试](https://github.com/apache/nuttx-apps/tree/master/testing/ostest) | [模拟环境](https://nuttx.apache.org/docs/latest/platforms/sim/sim/boards/sim/index.html)无法验证真实 MCU 中断响应、PWM 和测速波形 |
| [Mercedes-Benz ARDEP](https://github.com/mercedes-benz/ardep) | 参考车载原型平台如何组织应用、诊断服务和固件更新 | 上游使用专用硬件和 Zephyr，需判断哪些流程适合本台架 |
| [OpenBLT 的 STM32F4 Flash 实现](https://github.com/feaser/openblt/blob/master/Target/Source/ARMCM4_STM32F4/flash.c) | 参考固件分块暂存、写 Flash 和读回核对 | 确认实际主控移植、Flash 分区和电脑工具对微雪 USB-CAN 的支持 |
| [iso14229 固件更新示例](https://github.com/driftregion/iso14229/tree/main/examples/fwupdate) | 参考通过诊断服务分段下载固件，以及设备和电脑客户端的分工 | 示例依赖 Zephyr 与 MCUboot，实际目标板、存储布局及恢复流程需单独验证 |

实际引入代码时再登记具体版本或提交、文件、许可证和实物验证结果。风扇、探头和电源的原厂规格集中在[硬件清单](hardware.md)。
