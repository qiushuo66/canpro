# CANPro · STM32 独立温控风扇与 CAN 出厂检验

[![仓库检查](https://github.com/qiushuo66/canpro/actions/workflows/quality.yml/badge.svg)](https://github.com/qiushuo66/canpro/actions/workflows/quality.yml)

AC 项目用一套桌面台架开发并检验一台可以脱离电脑工作的温控风扇。给本地温度探头升温，STM32 启动风扇散热。接上 CAN 后，测试人员可以观察状态，也可以明确接管并单独检验风扇动作。

**当前进度（2026-12-10）** 已确定控制分工、启停规则及 USB 5 V 供电方式。STM32 主控板、微雪双通道 USB-CAN、CAN 收发器和总线线材已购，具体板型待登记。新增器件列为待购或按需复用。固件、上位机及实物验收均待完成。

## 怎样验证风扇能正常工作

| 操作 | 预期看到的结果 |
| --- | --- |
| 拔掉 USB-CAN，保留设备供电，给探头升温 | 板上读数达到或超过 40 °C，风扇启动 |
| 从 40 °C 以上逐渐降温 | 到 39 °C 时继续转，降到 38 °C 或更低时停转。在 38 °C 与 40 °C 之间保持之前的状态 |
| 接入电脑，只查看温度和状态 | 设备继续自动控温 |
| 在低温停转时明确进入测试模式，再发送启动命令 | 测试人员可以单独检验风扇能否转动。退出测试模式后交回板子控温 |

**40 °C 和 38 °C 是首轮台架测试值，可在实测后调整。** 后续计划利用测速反馈辅助判断风扇是否真的转动，并在基础温控可重复验证后评估 CAN 刷写。

## 先看硬件清单

计划补一把 **Noctua NF-A8 5V PWM** 风扇、一套 **DFRobot KIT0021** 温度探头，以及引出风扇控制和测速信号的转接件。USB 5 V 分两路，分别供给开发板和风扇电机。温度探头用板上 3.3 V。库存里已有的电源、取电线和电阻可按规格复用。[采购状态、型号、数量和接法](docs/hardware.md)

## 设计与验收

- [设备流程与项目边界](docs/architecture.md)
- [通信分工与待定接口](docs/protocol.md)
- [开发顺序](docs/roadmap.md)与[实物验收用例](docs/verification-plan.md)
- [开源项目与具体借鉴点](docs/references.md)
- [开发环境](docs/environment.md)、[固件](firmware/README.md)、[电脑端](host/README.md)与[试验记录](reports/README.md)

仓库自动检查覆盖示例配置和文档链接。实物结果将在台架运行后单独记录。
