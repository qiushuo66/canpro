# 贡献指南

修改设计前，先对照[项目目标](README.md)、[通信分工](docs/protocol.md)和[验收计划](docs/verification-plan.md)。说明改变的是哪种设备行为，以及可以怎样观察这个变化。

- 更新补件时列出型号、数量、用途和采购状态。根据现有库存决定是否补购的器件单列。
- 外部项目的设计借鉴注明具体文件或示例。实际引入代码时记录来源、版本、许可证和使用范围。见[项目参考](docs/references.md)。
- 提交实物结果时关联板型、软件版本和观察记录。仍在规划或未执行的项目标明状态。

## 本地检查

使用 Python 3.11+ 和 GCC。第一条命令只做静态检查，第二条命令会编译温控函数并执行边界测试。详见[测试说明](tests/README.md)。

```bash
python tools/check_repository.py
python -m unittest discover -s tests -p "test_*.py" -v
git diff --check
```
