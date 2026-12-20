# T06—T08 实现与复测说明

这些任务ID属于发行收尾任务；与LITERATURE-TESTS.md早期合成情境T06/T07/T08不是同一组，不覆盖旧记录。真实用户黑盒材料和旧评分均在用户本地保留，本仓库只放通用代码、空模板及醒目标注的合成测试。

| 需求 | 实现 | 可重复验证 |
| --- | --- | --- |
| T06版本单源与清单 | VERSION、release_tools.py、RELEASE-IDENTITY.md；外部构建清单避免commit自引用 | unittest中的ReleaseTests；正常/修改/缺失/额外/离线；完整远程链仅传输模拟，非真实发行认证 |
| T07独立引用错误 | Skill综述路由与已有LITERATURE-SYNTHESIS.md；无针对答案键硬编码的修复 | tests/fixtures/t07-input-a.md、tests/expected/t07-key-a.json、tests/results/t07-output-a.md和逐项结果CSV |
| T08学生入口 | student-entry.md、STUDENT-ENTRY.md、project_handoff.py | HandoffTests的v01→v02、VOID拒绝、旧稿留存、冲突/原稿保护；独立使用观察单独记 |
| 兼容与集成 | 保留四模板/五元数据/证据三态，新增导航层及VERSION，不改研究事实 | 工作流独立行为回归、路径清单检查、候选打包→临时安装→verify；脚本单元测试 |

## T07重放

1. 测试负责人先固定fixture与expected目录答案键，给每错误稳定Test ID。明示为合成数据，标识SYNTHETIC不对应真实DOI；不要调用真实DOI服务。
2. 在新的独立会话中只提供SKILL路径、fixture原始输入和输出目录；不得提供expected、results或本测试说明。遵守给定来源目录的合成身份边界，不联网、不读其他测试文件。
3. 原始输入和Agent原始输出不改写；负责人按六类错误及两个正确对照人工复核定位、冲突字段、原值与来源值，并记录TP/FN/FP/无法判断。不能用无冲突报告的0缺项当0漏报。
4. 姓名比较允许空格、标点、大小写和明确给定的英文全名/缩写对应；中文不猜同音作者；同作者同年需区分a/b；来源不足保持PENDING。
5. 若修Skill，另用未参与调试的新夹具独立复测。当前首次盲测没有要求修复，不伪造“修复后复测”事实。测试结果限此夹具与Skill快照，不保证任意格式或外部元数据检错召回。

## 测试与发布边界

自动化离线网络/远程响应是明确的测试替身，真实仓库没有tag/Release时仍为PENDING。测试通过不授权合并、创建tag或发布Release；这些由维护者决定。候选分发不包括tests/与答案键，实际使用Skill不应被答案键污染。

## 追加边界回归

三项经修复前失败、修复后通过的实际回归见`tests/results/boundary-regression.json`：候选.git不复制且目标.git保持原值；在线发行PENDING退出2而显式本地verify可退出0；audit目录外链（Windows为真实junction、Linux为符号链接）拒绝且项目外不写文件。该轮套件共25项，既有历史22项记录保留。实际Windowsjunction测试在本地需要允许创建联接的执行环境；不能把无法创建测试链接当作漏洞已验证通过。

运行`python scripts/check_distribution.py --write-manifest`更新旧格式清单后必须再检查。候选包须从已提交干净源码构建。独立Agent行为输出不是自动化单元测试，单元测试通过也不代表所有A1—A5数据库真实操作已经在新版重跑。
