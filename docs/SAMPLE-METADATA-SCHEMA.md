# 样本元数据表结构

本表只登记脱敏元数据和管理编号，不存全文、题项/数据原件、姓名学号、联系方式或可直接识别个人的信息。每篇候选文献一行；编号稳定且不得复用。

| 字段 | 必填 | 说明/允许值 |
|---|---|---|
| sample_id | 是 | 内部编号，如 S-0001；不得编码姓名或学号 |
| title | 是 | 文献题名；涉及个人材料时不登记可识别题名 |
| authors | 是 | 公开出版文献作者；内部学生材料用“作者信息已脱敏” |
| year | 是 | 出版/完成年份；未知填 UNKNOWN 并说明 |
| source | 是 | 期刊/学位授予单位/官方机构/数据库等来源 |
| material_type | 是 | JOURNAL / THESIS / REPORT / STANDARD / OTHER |
| degree_level | 是 | 学位层级：BACHELOR / MASTER / DOCTOR / NOT_APPLICABLE；本科样本缺失时以硕士降维反推，逐篇标注层级差异，不得冒充本科样本 |
| citation_count | 否 | 被引量及核查日期（如 42@YYYY-MM-DD）；筛选按年均被引折算，避免老论文原始被引虚高 |
| download_count | 否 | 下载量及核查日期 |
| topic_tags | 是 | 体育教学、学习投入、量表等主题标签 |
| relevance | 是 | HIGH / MEDIUM / LOW + 对应研究问题及一句理由 |
| acquisition_method | 是 | OA_OFFICIAL / LIBRARY_DOWNLOAD / USER_PROVIDED / CATALOG_ONLY / OTHER；不得记录账号凭据 |
| permission_status | 是 | OPEN_LICENSE / OA_TERMS_REVIEWED / INSTITUTIONAL_ACCESS_PERSONAL_USE / PERMISSION_REQUIRED / UNKNOWN / NOT_APPLICABLE |
| deidentification_status | 是 | NOT_APPLICABLE_PUBLIC / NOT_STARTED / DEIDENTIFIED / REVIEWED |
| evidence_status | 是 | VERIFIED / PENDING / REJECTED，按对象/用途；文献整体不设总态 |
| locator | 是 | DOI/官方链接/本地受控编号；全文本地保存时只放编号，不放路径或内容 |
| access_date | 是 | 获取/核查日期；未知填 UNKNOWN |
| owner | 是 | 管理责任角色，不记真实姓名可用 Muse/User |
| retention_review_date | 是 | 复核/删除日期或 REVIEW_AT_PROJECT_CLOSE |
| notes | 否 | 脱敏管理备注，禁止放原文摘录、个人隐私 |

## 空白记录模板

| sample_id | title | authors | year | source | material_type | topic_tags | relevance | acquisition_method | permission_status | deidentification_status | evidence_status | locator | access_date | owner | retention_review_date | notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S-0001 |  |  |  |  |  |  |  |  |  |  | PENDING |  |  |  |  |  |

合法渠道不足时，记录未满足目标的原因与样本偏差；不以 UNKNOWN 或来源不明材料凑数。
