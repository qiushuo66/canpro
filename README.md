# CANPro

**车载网关与虚拟 ECU 自动化验证平台**

Automotive Gateway and Virtual ECU Validation Platform

[![Repository checks](https://github.com/qiushuo66/canpro/actions/workflows/quality.yml/badge.svg)](https://github.com/qiushuo66/canpro/actions/workflows/quality.yml)

CANPro 围绕 STM32 双通道 CAN/CAN FD 网关，规划实现报文级虚拟 ECU、场景驱动测试和可追溯结果管理。项目将网关固件开发与上位机自动化验证结合，用于验证路由、过滤、ID 映射、通信超时和恢复行为。

开发采用兼容经典 CAN 与 CAN FD 的硬件，先完成经典 CAN 功能闭环，再扩展 ISO CAN FD 长报文与速率切换验证。

## 当前状态

当前交付为**工程初始化与设计基线**。硬件采购已完成，实际板型、模块接线与驱动版本仍待登记；网关固件、虚拟 ECU 运行时和实物验证尚未完成。

| 内容 | 状态 | 可检查的交付物 |
| --- | --- | --- |
| 工程结构与协作规范 | 已建立 | 本仓库目录、贡献指南与问题模板 |
| 系统设计与演示协议 | 已建立 | 架构、报文定义、路由规则与验收计划 |
| 示例配置与静态检查 | 已实现 | 经典 CAN / CAN FD 配置、配置校验器及其单元测试 |
| 网关固件与虚拟 ECU | 待实现 | 分别见固件与上位机目录说明 |
| 硬件联调与性能测量 | 待执行 | 后续以版本化日志和测试报告记录 |

仓库检查通过表示文档和示例配置满足当前工程约束，不代表网关或硬件测试通过。

## 项目目标

- 实现双总线之间可配置的定向转发、报文过滤和 ID 映射。
- 以多个报文级虚拟 ECU 构造周期通信、台架请求响应及通信中断场景。
- 将激励、独立预期结果、自动判定和环境恢复组织为可重复执行的测试。
- 保存配置、固件版本、原始报文和失败证据，支持回归与问题复现。
- 在经典 CAN 基线基础上扩展 CAN FD，并明确时序测量的数据来源与适用范围。

## 系统架构

```mermaid
flowchart LR
    subgraph PC[Windows 上位机]
        ECU[虚拟 ECU 与场景]
        RUN[用例执行与独立断言]
        ADAPTER[设备适配层]
        REPORT[报文日志与测试报告]
        ECU <--> ADAPTER
        RUN --> ECU
        RUN --> ADAPTER
        ADAPTER --> RUN
        RUN --> REPORT
    end
    ADAPTER <--> USB[双通道 USB-CAN/CAN FD]
    USB <-->|总线 A| GW[STM32 被测网关]
    GW <-->|总线 B| USB
```

网关固件负责通信处理；虚拟 ECU 提供激励和响应；验证平台依据独立验收规则检查结果。架构细节见[系统设计](docs/architecture.md)。

## 首版演示场景

| 场景 | 设计行为 | 验收证据 |
| --- | --- | --- |
| 定向转发与映射 | A 侧 `0x100` 经网关映射为 B 侧 `0x200` | 两侧报文、载荷比对与序号记录 |
| 白名单过滤 | 未配置规则的报文不跨总线转发 | 激励记录与明确观察窗口内的接收记录 |
| 台架请求响应 | B 侧请求经网关到 A，响应再返回 B | 请求序号与响应内容关联 |
| 超时与恢复 | 主动停发后检出预期超时，恢复发送后检出恢复 | 场景事件、状态变化和报文时间线 |

这些场景当前是验收设计，执行结果尚待实现与实测。完整用例见[验证计划](docs/verification-plan.md)。

## 运行仓库检查

需要 Python 3.11 或更高版本。当前检查仅使用 Python 标准库，不需要连接 CAN 设备。

```bash
git clone https://github.com/qiushuo66/canpro.git
cd canpro
python tools/check_repository.py
python -m unittest discover -s tests -p "test_*.py" -v
```

检查器验证示例配置的 ID 范围、通道参数、载荷长度、路由唯一性和转发循环，并检查仓库内 Markdown 文件链接。它不启动虚拟总线、不加载厂商 SDK，也不发送 CAN 报文。

GitHub Actions 在 Linux 与 Windows 环境运行上述检查，覆盖 Python 3.11 和 3.13；工作流状态可通过页首徽章查看。

实际设备环境、SDK 位数与固件工具链见[环境说明](docs/environment.md)。

## 仓库结构

```text
canpro/
├── configs/                 # 经典 CAN 与 CAN FD 演示配置
├── docs/                    # 架构、协议、硬件、环境、验收与路线图
├── firmware/                # STM32 固件设计入口，工程待实现
├── host/                    # 上位机设计入口，运行时待实现
├── reports/                 # 验证证据的保存规范
├── tests/                   # 当前配置校验器的单元测试
├── tools/                   # 可运行的仓库检查工具
├── .github/                 # 问题、变更与自动检查配置
├── CHANGELOG.md
└── CONTRIBUTING.md
```

## 文档导航

| 文档 | 内容 |
| --- | --- |
| [系统设计](docs/architecture.md) | 模块职责、数据流与接口边界 |
| [演示协议](docs/protocol.md) | 自定义报文、载荷布局、路由与配置约束 |
| [验证计划](docs/verification-plan.md) | 独立预期、通过条件、日志与证据 |
| [硬件与接线](docs/hardware.md) | 采购状态、候选板、收发器与终端要求 |
| [开发环境](docs/environment.md) | 当前检查环境与后续软硬件工具链 |
| [开发路线图](docs/roadmap.md) | 分阶段交付物与验收门槛 |
| [固件入口](firmware/README.md) | 固件规划与板级配置要求 |
| [上位机入口](host/README.md) | 虚拟 ECU、设备适配和测试执行规划 |
| [报告规范](reports/README.md) | 结果状态、日志与版本追溯要求 |

## 开发边界

首版虚拟 ECU 模拟报文和状态行为，不运行量产 ECU 或 AUTOSAR 软件。示例协议是自定义台架协议，不对应真实车型。普通 USB-CAN 的报文测试不等同于物理位错误注入；严格时延结论需要匹配的时间戳和测量条件。

功能状态以已提交实现与验证证据为准，后续进展记录在[变更记录](CHANGELOG.md)中。参与开发前请阅读[贡献指南](CONTRIBUTING.md)。
