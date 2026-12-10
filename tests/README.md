# 仓库检查

`test_profiles.py` 验证配置校验工具的 CAN 报文边界、输入类型和通道规则。`configs/` 中的两个例子仅供该工具回归测试。风扇项目的通信约定与实物验收见[通信分工](../docs/protocol.md)与[验证计划](../docs/verification-plan.md)。

```bash
python tools/check_repository.py
python -m unittest discover -s tests -p "test_*.py" -v
```
