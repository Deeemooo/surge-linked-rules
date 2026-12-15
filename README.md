# Surge 双端共用配置

iPhone 和 Mac 都选择 iCloud 内的 **Surge-Shared**。两台设备共用同一个主配置，主配置引用同目录的托管文件 `GitHub.conf`。更新时保持选中 Surge-Shared。**请勿单独启用 GitHub**，它缺少私有节点和证书。

## 日常维护

- 在 [GitHub.conf](GitHub.conf) 里维护通用设置、业务策略组和分流规则。优先匹配的自定义规则写在 `# BEGIN Rabbit-Spec` 之前。
- 在 iCloud 的主配置中维护订阅、地区组、Ponte 和证书。请勿把主配置、个人脚本或密钥提交至仓库。
- 托管文件通过 Surge 更新，检查间隔为 24 小时。需要手动刷新时可在 iPhone 的配置列表中长按 GitHub，选择“现在更新”。iCloud 将下载的文件同步到另一端。

## 规则来源

[上游规则](https://github.com/Rabbit-Spec/Surge/blob/Master/Conf/Spec/Surge-Family.conf)由 Rabbit-Spec 维护。Surge 直接更新各个列表。国内域名使用同一分支的完整引用地址，避免旧的 DOMAIN-SET 索引。

[同步任务](https://github.com/Deeemooo/surge-linked-rules/actions/workflows/sync.yml)每天检查上游，也支持手动运行。`python3 -I sync.py` 仅更新两个标记之间的分流清单。遇到未识别的列表、策略映射或末尾顺序时，任务停止并保留上次版本。
