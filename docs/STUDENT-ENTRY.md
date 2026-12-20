# 学生入口与版本更新

每阶段交付时展示：完成了什么、当前成果、已确认/PENDING/BLOCKED、一个具体下一步、审计入口。使用[空模板](../templates/student-entry.md)，不要把多份内部台账直接倾倒给新手。项目/阶段未知先确认，禁止从文件名推断。

下一步所需材料必须已存在并给出具体文件/入口；材料未获得时，下一步改为获取或确认对象，不能要求学生核对一份找不到的PDF。审计入口应链接实际历史记录而非只写占位说明。确认审批等动作要指明向谁确认，但不得代学生联系他人。

自动化可用 `python scripts/project_handoff.py PROJECT --request REQUEST.json --apply`。
请求明确提供project、phase、phase_status（未开始/进行中/已完成/受阻）、artifact、version、completed/confirmed/pending/blocked（字符串列表）、next_action（一个短句）、audit_entry，以及expected_current（首次null，后续为旧当前相对路径）。有明确用户授权才用--apply。无--request时只读当前成果路径，歧义或作废指针报错。

状态独立于现有五项frontmatter和证据三态：版本登记使用CURRENT/HISTORICAL/SUPERSEDED/VOID/DRAFT，review_state使用PENDING_REVIEW。脚本发布新工作版本时其review_state仍待审，旧CURRENT转SUPERSEDED；也可将明确作废的已登记旧版放入请求void列表。无须迁移旧产物，未登记不假定无效。

`project-state.json`是权威指针，`CURRENT.md`是学生视图；audit/state-NNNN.json为追加快照。artifact、原稿、旧证据从不重写。指针更新带expected_current，防止旧请求覆盖新版本；已登记内容发生变化则暂停，不能静默更新其指纹。只读消费者调用current_artifact，拒绝VOID或内容变化的当前项。

更新前先核对项目目录、旧当前版本及用户授权；无法裁定当前版时问用户，不择文件名最大者。脚本保留旧稿及替代链，遇未知CURRENT/state文件、路径越界、旧版改变或冲突直接停止。状态文件与视图依次原子替换，若意外中断以状态为准，暂停并人工恢复视图后再交付。

输出路径也必须受项目边界保护：在任何写入前校验audit目录、快照目标和受管状态入口；拒绝指向项目外的目录链接（Windows junction亦按解析路径检查）。遇到越界时不创建快照，也不创建或更新当前指针/视图。
