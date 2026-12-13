# CANPro · STM32 温控风扇与 CAN 出厂检验台架

[![Repository checks](https://github.com/qiushuo66/canpro/actions/workflows/quality.yml/badge.svg)](https://github.com/qiushuo66/canpro/actions/workflows/quality.yml)

同样是 **39 °C**，从室温升上来的风扇应该停，从 40 °C 降下来的风扇应该继续转。这个项目先让 STM32 脱离电脑独立控温，再让检验人员通过 CAN 接管并核实风扇实际转动。

**当前可运行** · C99 温控决策函数和电脑端自动回归。**待上板** · 温度采集、风扇驱动、CAN 检验模式、自动测速、异常判定及实物报告。核心验收要求包括测速与异常恢复，只收到“已启动”回复不能判定风扇合格。

## 在电脑上验证温控

需要 Python 3.11+ 和支持 C99 的 GCC，无需开发板、驱动或第三方 Python 包。在仓库根目录执行：

```sh
python tools/check_repository.py
python -m unittest discover -s tests -p "test_*.py" -v
```

第二条命令在临时目录编译[温控函数](firmware/thermal.c)，运行[验收输入](configs/thermal.example.json)以及相邻温度和初始状态等边界测试。TC-A01 应输出 `OFF OFF ON ON OFF`。

| 输入温度 | 37 °C | 39 °C | 40 °C | 39 °C | 38 °C |
| --- | --- | --- | --- | --- | --- |
| 控制指令 | 停 | 保持停 | 启动 | 保持开 | 停止 |

上电首次读到 39 °C 时尚无历史状态，函数返回 `FAN_UNDECIDED`，保留待定的上电策略。电脑验证只检查逻辑指令。

## 台架演示顺序

1. **独立控温** · 保留设备供电、断开 USB-CAN。真实探头升温达到 40 °C 启动，降至 38 °C 停止。
2. **电脑检验** · 查询时保持自动模式。操作者申请接管并获确认后，低温也能要求试转，退出时交回板端。
3. **自动验收** · 用测速脉冲核对启停。未检测到转动时保留异常原因和原始数据，恢复后复测，生成逐项结果。

| 资料 | 解决的问题 |
| --- | --- |
| [设备架构](docs/architecture.md) · [硬件与接线](docs/hardware.md) | 温度、驱动、转速和 CAN 信号经过哪些模块 |
| [接口与策略](docs/protocol.md) · [主机端](host/README.md) | 谁控制风扇，怎样区分命令、回复和反馈 |
| [开发与学习顺序](docs/roadmap.md) · [开源参考](docs/references.md) | 当前先做什么，后续技术怎样验证 |
| [11 个验收场景](docs/verification-plan.md) · [试验记录](reports/README.md) | 如何发现故障、解释证据并确认修复 |
| [开发环境](docs/environment.md) · [测试说明](tests/README.md) · [更新记录](CHANGELOG.md) | 如何复现及核对版本 |
