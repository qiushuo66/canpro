# 开发与运行环境

首版目标为 Windows 上位机、报文级虚拟 ECU、自制双 CAN/CAN FD 网关固件及自动测试报告。仓库检查、软件仿真和实物联调采用分开的环境要求；硬件后端尚未完成绑定。

## 当前仓库检查

当前仓库检查代码仅依赖 Python 标准库，使用 **Python 3.11 或更高版本**。此阶段不要求 USB-CAN 设备、厂家驱动、SDK、`python-can` 或 `pytest`。具体检查入口及命令以[仓库 README](../README.md)为准；检查通过不代表实物接口已经可用。

Windows PowerShell 可先确认解释器并建立独立环境：

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\python.exe --version
```

后续命令可直接调用 `.\.venv\Scripts\python.exe`，无需修改系统脚本执行策略。新增依赖时再按仓库依赖声明安装并固定已验证版本。

## Windows 实物联调目标环境

| 层次 | 准备内容 | 当前状态 |
| --- | --- | --- |
| 系统 | Windows 版本、CPU 架构、USB 接口 | 待登记 |
| 厂家驱动 | 与实物 USB-CAN 完整型号对应的驱动 | 待安装及验证 |
| 厂家 SDK | API 文档、头文件、DLL 及最小收发示例 | 待绑定版本与位数 |
| Python 接口 | 厂家 API 封装，或经验证的 `python-can` 后端 | 待选定及实现 |
| 测试执行 | 当前标准库检查；后续按需引入 `pytest` | 后者未作为当前依赖 |
| 日志和报告 | 记录配置、预期、实测与用例结论 | 依开发阶段逐步接入硬件证据 |

微雪 USB-CAN-FD 官方列出 Windows 32/64 位支持及多语言二次开发示例；具体驱动、SDK 和 Python 进程的兼容组合须在实物上验证。Windows 为 64 位不代表随附 DLL 一定是 64 位，Python 进程必须与所加载 DLL 位数匹配。`python-can` 是否能直接使用也取决于具体后端，不能仅凭支持 Python 就认定兼容。[官方产品页](https://www.waveshare.com/product/usb-can-fd.htm)、[SDK 与使用资料入口](https://www.waveshare.com/wiki/USB-CAN-FD)

驱动安装后先运行厂家示例验证设备发现、两通道独立收发及 CAN FD 配置，再接入平台。通道编号、仲裁速率、数据速率、BRS、过滤条件和 SDK 错误码须记录，避免将设备配置问题误判为网关缺陷。

## 虚拟 ECU 与测试规则

首版虚拟 ECU 只模拟报文、周期、请求响应及必要状态，不包含运行真实 AUTOSAR 或量产 ECU 软件的承诺。多个虚拟 ECU 可以由同一进程调度；如改为多进程，须明确进程间通信方案。

平台的预期规则独立于被测网关实现维护，用输入、两侧观测和预先定义的容差判定结果。正常运行中缺帧超过阈值应失败；主动停发的异常用例，则以检测到预期超时并完成恢复为通过条件。

若后续使用 `python-can` 的 `VirtualBus`，其虚拟通道用于同一 Python 进程内通信，不能直接用作多个独立进程之间的共享总线。[VirtualBus 官方文档](https://python-can.readthedocs.io/en/stable/interfaces/virtual.html)

## 网关固件工具链

自制网关路线需要与最终 MCU 匹配的编译器、固件库、烧录工具和调试器。最终板型及版本尚待登记：

- NUCLEO-G474RE：使用适配 STM32G4 的工具链与固件包；板载 STLINK-V3E，接口为 Micro-B USB。[ST 官方手册](https://www.st.com/resource/en/user_manual/um2505-stm32g4-nucleo64-boards-mb1367-stmicroelectronics.pdf)
- STM32H743 核心板：使用适配 STM32H7 的工具链与固件包；具体下载接口及独立调试器按实际板卡确认。

仓库侧需记录板型、编译器、固件包、构建配置及烧录步骤。首版不预设必须使用某个 RTOS；调度方式按最小验证闭环选择。

## 可选 Linux 路线

原生 Linux 可作为后续扩展，使用驱动明确支持 SocketCAN 的实物接口；软件仿真可使用内核具备相应支持的 `vcan`。当前未实现或验收 Linux 硬件后端。[Linux SocketCAN 文档](https://docs.kernel.org/networking/can.html)

微雪 USB-CAN-FD Windows 版本不支持 Linux；USB-CAN-FD-B 提供 Linux 资料，但仍需核对其厂家 API 与目标系统架构，不能自动归类为 SocketCAN 设备。[微雪官方说明](https://www.waveshare.com/wiki/USB-CAN-FD)

WSL2 中的软件虚拟 CAN 与实物 USB-CAN 是不同验证对象。USB 设备接入、内核驱动、厂家 SDK 和系统架构都可能影响实物使用，当前不承诺 WSL2 硬件可用。

## 时序与环境记录

普通 Windows 主机适合一般报文周期、超时和功能验证。主机接收时间、接口硬件时间戳和多通道同步能力须分别确认，不能把主机日志时间差直接当作精确网关硬件时延。

首次实物联调时保存：系统与 Python 版本、驱动及 SDK 版本/位数、设备与固件版本、通道配置、时间戳来源、测试规则版本和运行结果。该记录完成后再固定首套可复现环境。
