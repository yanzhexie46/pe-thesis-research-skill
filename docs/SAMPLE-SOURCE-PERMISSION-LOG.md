# 样本来源与权限记录格式

每项材料一条记录；仅登记来源、授权/访问条件与管理动作，不复制授权文件或账号信息进仓库。

| 字段 | 内容 |
|---|---|
| sample_id | 对应元数据编号 |
| source_channel | 官方开放页面、学校图书馆、作者提供等 |
| source_locator | DOI/公开网址/本地受控编号；不填写私人云盘 URL |
| acquisition_method | 开放获取、机构访问后用户下载、题录记录等 |
| access_basis | 开放许可名称/链接、官网使用条款核查、机构授权范围、用户确认或 UNKNOWN |
| permission_status | OPEN_LICENSE / OA_TERMS_REVIEWED / INSTITUTIONAL_ACCESS_PERSONAL_USE / PERMISSION_REQUIRED / UNKNOWN / NOT_APPLICABLE |
| access_scope | 阅读、个人研究、文本分析/存储是否允许；未知明确 UNKNOWN |
| acquired_by | User / Muse / public metadata；不记账号 |
| access_date | YYYY-MM-DD |
| storage_class | METADATA_ONLY / LOCAL_FULLTEXT_CONTROLLED / NOT_RETAINED |
| deidentification_status | NOT_APPLICABLE_PUBLIC / NOT_STARTED / DEIDENTIFIED / REVIEWED |
| review_due | 日期/项目关闭时/条件触发时 |
| decision_note | 允许用途、限制和待确认事项；不得粘贴授权文件内容 |

权限不清时只保留必要的脱敏题录并标 UNKNOWN/PENDING，不在仓库留全文；未获授权不再分发、不提交、不以自动化绕过付费墙或访问控制。付费全文由用户使用学校账号按学校规则下载，全文仅本地受控保存，不进入仓库。
