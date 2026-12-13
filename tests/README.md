# PC 验证入口

在仓库根目录用 Python 3.11+ 和 GCC 执行下列命令。可通过环境变量 `CC` 指定兼容 C99 的编译器可执行文件。

```sh
python tools/check_repository.py
python -m unittest discover -s tests -p "test_*.py" -v
```

[温度序列](../configs/thermal.example.json)记录 TC-A01。静态检查负责输入格式、数据范围和本地文档链接。实际行为由第二条命令验证。

- [7 个配置测试](test_profiles.py)检查标识、温度刻度、长度、类型及非法结构。
- [6 个逻辑测试](test_thermal.py)在临时目录用 GCC 编译 [C 函数](../firmware/thermal.c)和[电脑适配器](thermal_probe.c)，按时间顺序传入温度。覆盖上下阈值、相邻一步、双向保持、重复值、负温及没有初始指令的情况。编译失败即测试失败。

每条序列从未知状态开始，程序输出请求值。传感器有效性、PWM、实际转动及 CAN 通信按[台架计划](../docs/verification-plan.md)另验。
