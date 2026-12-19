# 数据契约与产物规范

四模块统一使用带 YAML frontmatter 的 Markdown。四类产物为：研究问题清单、检索与核查记录、逐条主张证据卡、研究设计与开题审查单。

## 必填元数据

```yaml
---
doc_id: "RQ-001"
status: "DRAFT"
verified_level: "PENDING"
claim_loc: []
checked_by: ""
---
```

- `doc_id`：项目内稳定唯一编号。
- `status`：产物工作状态，取 `DRAFT`、`IN_REVIEW`、`CONFIRMED`、`BLOCKED`。
- `verified_level`：本产物涉及证据的核查状态摘要；细粒度状态必须在正文核查记录逐对象填写。
- `claim_loc`：对应主张或依据的定位列表；无定位时为空数组并说明原因。
- `checked_by`：最近核查人或角色；未核查填空字符串。

## 通用正文契约

每份产物均须说明：对应哪个研究问题、依据在哪、当前状态、下一步由谁确认。不得把 AI 推断写成原文事实。状态按书目存在性、具体主张支持度、量表适用性分别记录，不给整篇文献打总标签。

## 四模块传递关系

1. 选题论证产生研究问题清单。
2. 研究问题清单驱动检索与核查记录。
3. 检索结果中用于关键论证的材料形成逐条主张证据卡。
4. 研究问题、证据卡及案例草稿共同进入研究设计与开题审查单。
5. 审查发现证据缺口时回到检索与核查；材料不足则标记待确认，不重做已有成果。

## 文件命名与版本规则

- 模板文件用英文短横线命名（templates/ 下四份）；产物实例文件名为 `<doc_id>-<简短主题>.md`，doc_id 前缀按产物类型：RQ 研究问题清单、SR 检索与核查记录、CE 逐条主张证据卡、DR 研究设计与开题审查单。
- 产物修订不改 doc_id，状态变化写入 frontmatter 的 status；实质内容变更在正文末尾追加修订记录（日期、改动、确认人）。
- 仓库文件增删改后同步更新根目录 MANIFEST.md（路径、字节数、SHA-256）；个人材料与文献全文不入库，.gitignore 规则保持有效。

## 文献材料字段：兼容扩展

保留五个必填 frontmatter 字段及原三态；材料状态写在正文逐 ref_id 记录，不占用 status 或 verified_level。旧记录不强制迁移；缺失新增字段按“未记录”读取，不能从 VERIFIED 推导已收全文。

| 新增字段 | 默认值 | 语义 |
| --- | --- | --- |
| material_status | 空/未记录 | 材料处理进度，枚举见下 |
| available_materials | [] | 实际已收到的题录、摘要、全文及位置 |
| file_ref_match | UNKNOWN | MATCHED / MISMATCHED / UNKNOWN；文件与题录对应 |
| readable | UNKNOWN | YES / NO / UNKNOWN；仅可靠可读时 YES |
| next_action / responsible | 空字符串 | 缺口、下一步与负责人 |
| material_history | [] | 日期、原状态、新状态、理由、执行人 |

材料枚举：DISCOVERED 候选发现；METADATA_RECEIVED 题录已收；ABSTRACT_RECEIVED 摘要已收；FULLTEXT_PENDING 全文待取；FULLTEXT_RECEIVED 全文已收；FULLTEXT_UNREADABLE 全文不可可靠读取；FULLTEXT_REVIEWED 全文精读完成；ARCHIVED 暂停处理保留记录。

按实际输入允许跳过中间接收状态；FULLTEXT_PENDING 不清空已有摘要。收到全文后先检查对应与可读性；只有 MATCHED + YES 且完成精读记录才能转 FULLTEXT_REVIEWED。不可读转 FULLTEXT_UNREADABLE，补充清晰版本可返回 FULLTEXT_RECEIVED 重新检查。发现错配或解析错误允许回退并留历史。ARCHIVED 需记原因；重新打开按现有材料判定状态。任一转移不得自动改变证据三态，旧记录无字段时不得自动补成精读完成。

同一 ref_id 可为 FULLTEXT_RECEIVED + PENDING，或 FULLTEXT_REVIEWED 且某条主张仍 PENDING。书目核查 VERIFIED 也可以全文尚未获取。available_materials 与 material_history 保留材料事实，材料状态不是证据评分。

## V1.0.1 兼容字段与关联

四类产物及五个必填元数据保持原义。新增正文记录均可选；历史字段缺失记 `not_recorded`（历史记录缺失），尚未确认记 `unknown`，实际阅读后原文确实未报告才记 `not_reported`；不适用须说明理由。空缺不等于零、否、无 DOI 或未执行。保留原始值、来源与迁移记录，禁止从最终稿倒推未保存的过程。新项目执行相应模块时填写新增表；旧产物只在实际处理时渐进补充。

| 对象 | 主键、关联及约束 |
| --- | --- |
| 需求 | `need_id`（N-001 等），关联 rq_id；多个需求可引用同一文献。coverage_status 取未检索/检索中/有候选/证据充分/存在缺口，另写实际检索与全文核查边界。 |
| 检索 | `search_id`（S-001 等），关联 need_id；计划独立保存；每次实际执行新记录，`execution_status` 为 PLANNED、EXECUTED、UNKNOWN，依据与确认人明确；AI实际执行亦注明执行者。访问失败只记录访问事件，不能标为检索结果 0。 |
| 文献 | `ref_id` 继续作为唯一主键（即 Literature ID），新实体可分配 L-001 等，旧 ID 不改；若旧来源存在重复编号或同一实体多号，保留旧编号及来源映射，人工确认后选稳定主键，别名/重复记录指向主键，禁止重复计数。 |
| 文件 | `file_id`，关联 ref_id，可多文件/版本；保留文件名/本地位置、版本、格式、匹配依据及置信度、file_ref_match、readable、许可状态、可选 SHA-256。文件改名只改属性。 |
| 筛选 | `screen_status`：UNREVIEWED / INCLUDED / EXCLUDED / DUPLICATE / MAYBE；`relevance`：A/B/C/D（未知保留 unknown）；分别记录依据与理由。DUPLICATE 记录指向主实体，不新造实体。 |
| 字段核查 | `field_status`：VERIFIED / PARTIAL / PENDING / CONFLICT / NOT_APPLICABLE；只适用于字段记录，原对象三态继续独立。冲突保留各来源各值，未裁决时对象仍 PENDING。 |
| 量表版本 | `instrument_id`（I-001 等），同量表的不同版本独立编号，关联开发/修订 ref_id；旧工具名称不能推导版本。 |

`access_status`：ACCESSIBLE、SEARCH_ONLY、LOGIN_REQUIRED、NETWORK_ERROR、TEMPORARILY_UNAVAILABLE、UNKNOWN。只描述某平台某会话实际访问情况，附日期和依据；不推导材料状态。筛选、相关性、研究质量、对象证据三态、字段核查、材料状态、版权/许可、覆盖状态相互独立。新 ID 为项目内部编号，不是出版标识；跨项目导入须保留原 ID 及命名空间，避免碰撞。所有关联可按模板手工维护，不要求数据库。

## 学生入口及发行身份扩展

不改变原四类产物、五个frontmatter字段或证据三态。学生入口是可选的项目导航层；`project-state.json`记录`version_state`（CURRENT/HISTORICAL/SUPERSEDED/VOID/DRAFT）和`review_state`（PENDING_REVIEW），不写入证据status。CURRENT仅表示工作指针，非CONFIRMED或VERIFIED。旧材料未记录导航状态记not_recorded，不要求强制迁移。

阶段状态另用未开始/进行中/已完成/受阻，不覆盖文档工作状态。更新使用显式旧指针expected_current、替代链supersedes、内容指纹和追加审计快照，消费者拒绝作废或内容变更的当前项。规则见[学生入口](STUDENT-ENTRY.md)。

版本号由VERSION单源提供；MANIFEST.md保留相对路径/字节数/SHA-256兼容表。候选包在Git之外生成MANIFEST.json，记录源码提交/tag/构建时刻/排除范围和完整文件列表；避免清单自嵌其尚未存在的提交SHA。源码提交和分发资产指纹不是同一个字段；完整发行链未核前身份为PENDING，见[发行身份](RELEASE-IDENTITY.md)。
