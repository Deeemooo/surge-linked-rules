# Surge 关联规则

此仓库只提供可托管更新的分流规则，适用于已有相应策略的 Surge 配置。请只在本地配置的 `[Rule]` 段末尾引用。模板中的占位组仅用于独立语法检查，单独启用整份模板会拒绝需要代理的请求。

```ini
#!include https://raw.githubusercontent.com/Deeemooo/surge-linked-rules/main/Rules.conf
```

规则及顺序来自 [Rabbit-Spec/Surge](https://github.com/Rabbit-Spec/Surge/blob/Master/Conf/Spec/Surge-Family.conf)。客户端直接向上游更新各列表。本仓库不存储列表内容。`China.list` 使用同一分支的完整引用路径，避免沿用旧的 DOMAIN-SET 索引。

`python3 sync.py` 仅从上述公开文件读取规则，核对来源、策略映射、完整性和末尾顺序后再生成 `Rules.conf`。未识别的变化需要人工复核，原版本会保留。托管检查间隔为 24 小时，网络暂不可用时可继续使用已有缓存。
