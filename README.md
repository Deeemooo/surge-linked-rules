# Surge 双端共用配置

iPhone 和 Mac 选择同一个 `Surge-Shared.conf`。它是完整的托管主配置，须与个人 iCloud 的 `Personal.dconf` 配合使用。公共文件无法单独使用。

- 在 `Surge-Shared.conf` 中维护通用选项、业务策略组和自定义规则。规则按顺序生效，需优先匹配的规则写在 `# BEGIN Rabbit-Spec` 之前。
- 个人文件保存地区组、节点来源、Ponte 和 MitM 设置。它只需保留一份。请勿把它、设备凭证或个人脚本提交到仓库。
- [Rabbit-Spec](https://github.com/Rabbit-Spec/Surge/blob/Master/Conf/Spec/Surge-Family.conf) 提供分流列表。Surge 直接向上游更新列表。国内域名使用同一分支的完整引用地址，避免旧的 DOMAIN-SET 索引。

[同步任务](https://github.com/Deeemooo/surge-linked-rules/actions/workflows/sync.yml) 每天检查上游规则顺序，也可手动运行。`python3 -I sync.py` 只更新两个标记之间的规则。遇到未识别的列表、策略映射或末尾顺序，任务停止并保留当前版本。

主配置检查间隔为 24 小时，离线时可继续使用已缓存的版本。
