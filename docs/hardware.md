# 硬件台架

硬件采购已完成。最终主控板型、板卡修订、模块引脚和实物接线尚待登记；采购完成不代表已经通过实物联调。本文件描述双总线台架的组成及已核实的技术依据。

## 台架组成

| 部分 | 数量 | 用途与登记要求 |
| --- | --- | --- |
| Windows 电脑 | 1 台 | 运行报文级虚拟 ECU、测试程序和日志采集；登记系统及架构 |
| 双通道 USB-CAN FD 接口 | 1 台 | 分别接入总线 A、B；登记完整型号、驱动和 SDK 版本 |
| 网关主控板 | 1 块 | 运行自制网关固件；最终板型待登记 |
| CAN FD 收发器模块 | 2 路 | 每个网关 CAN 控制器各接一路；登记芯片后缀、模块版本及接线图 |
| CAN 双绞线、接线端子、逻辑连接线 | 1 套 | 按实际端子和排针配线，标记总线及信号名称 |
| 终端、电源与万用表 | 按台架配置 | 核对板载终端、供电能力、电压和接线 |

电脑上的多个虚拟 ECU 可以共享测试接口的一个通道，无需为每个虚拟 ECU 配一块开发板。两条总线各有测试接口和网关接口；网关需要两个独立 CAN 控制器及对应收发器。

## USB-CAN FD 接口

微雪 **USB-CAN-FD** 支持 Windows；**USB-CAN-FD-B** 另支持 Linux。两者均为双独立隔离通道，CAN 侧使用 OPEN6、5.08 mm 螺丝端子，电脑侧为 USB-B。官方标配列有 USB-A 至 USB-B 线、4pin 线及螺丝刀，实际附件到货后登记。Linux 支持不能直接等同于原生 SocketCAN 支持。[官方产品页](https://www.waveshare.com/product/usb-can-fd.htm)、[官方使用说明](https://www.waveshare.com/wiki/USB-CAN-FD)

## 网关主控候选

最终采用 **NUCLEO-G474RE** 还是 **STM32H743 系列核心板** 尚未登记；以下引脚不能跨板型套用。

### NUCLEO-G474RE

ST 官方 MB1367 原理图、UM2505 排针表与 MCU 复用表共同确认以下两路可从板外接出；每路仍需外部 CAN FD 收发器。

| 用途 | MCU 信号 | 排针位置 |
| --- | --- | --- |
| 总线 A 接收 | PA11 / FDCAN1_RX | CN10-14 |
| 总线 A 发送 | PA12 / FDCAN1_TX | CN10-12 |
| 总线 B 接收 | PB5 / FDCAN2_RX | CN10-29 |
| 总线 B 发送 | PB6 / FDCAN2_TX | CN10-17 |
| 外设电源 | 5V / 3V3 / GND | CN7-18 / CN7-16 / CN7-20 |

板载 STLINK-V3E，CN1 为 Micro-B USB，可用于下载和调试，无需另配独立调试器。上述配置不占用 SWD 信号；接入其他扩展板前需重新核对复用冲突。[UM2505，第 28、32–33 页](https://www.st.com/resource/en/user_manual/um2505-stm32g4-nucleo64-boards-mb1367-stmicroelectronics.pdf)、[MB1367-G474RE 原理图](https://www.st.com/resource/en/schematic_pack/mb1367-g474re-c04_schematic.pdf)、[STM32G474 数据手册](https://www.st.com/resource/en/datasheet/stm32g474re.pdf)

### STM32H743 核心板

STM32H743 具有两个 FDCAN 控制器，但芯片能力不能证明某款核心板已引出相应信号。实际选用 H743 时，须登记完整板型、原理图、可同时使用的两组 TX/RX、USB 接口、供电和调试接口；目前不提供未经板级证实的接线表。[STM32H743 数据手册](https://www.st.com/resource/en/datasheet/stm32h743vi.pdf)

## 收发器与供电

以 **TJA1042T/3** 芯片为例：VCC 工作范围为 4.5–5.5 V，VIO 为 2.8–5.5 V，可采用 VCC=5 V、VIO=3.3 V 配合 3.3 V MCU；STB 低电平进入正常收发。MCU 的 FDCAN_TX 接收发器 TXD，收发器 RXD 接 MCU 的 FDCAN_RX。它不是 UART 转换器。[NXP 数据手册](https://www.nxp.com/docs/en/data-sheet/TJA1042.pdf)

**芯片引脚编号不等于模块排针顺序。** 模块是否引出 VIO、是否已有稳压或模式跳线，以及是否板载终端，均按对应模块资料核对。逻辑侧与 MCU 的电源参考地须正确连接；隔离接口的总线地和屏蔽按设备说明处理。

USB 供电预算应包括调试器、MCU 和外部模块。NUCLEO-G474RE 可提供上述 5 V、3.3 V 电源引出；UM2505 要求板与外设总耗电超过 300 mA 时采用外部供电。外供时按实际板卡手册设置电源跳线，不将多路电源输出直接并接。[UM2505 供电章节](https://www.st.com/resource/en/user_manual/um2505-stm32g4-nucleo64-boards-mb1367-stmicroelectronics.pdf)

## 终端与接线验收

每条 CAN 总线的两个物理端点各需要一个 120 Ω 终端；两条独立总线共四个终端位置，应计入设备和模块已内置的电阻。微雪接口每通道内置两只可开关的 120 Ω 电阻：位于总线一端时通常只启用其中一只，另一端由网关侧提供 120 Ω；两只同时启用会在该接口形成 60 Ω。[官方终端说明](https://www.waveshare.com/wiki/USB-CAN-FD)

首次通电前登记并核对：板卡型号、TX/RX 与 CANH/CANL、供电极性、模式引脚、每条总线的终端位置；随后分别验证单总线双向收发，再进入双总线转发测试。实际接线、供电测量及联调结果待写入台架记录。
