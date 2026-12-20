# pe-thesis-research-skill

面向体育教育专业（040201）本科毕业论文的研究支持与质量控制工作流（Agent Skill），不是代写工具。首期支持选题论证、文献检索与核查、文献精读与证据卡、研究设计与开题审查，验证终点为研究设计审查与开题材料审查。

仓库地址：https://github.com/yanzhexie46/pe-thesis-research-skill

## 一键开始（豆包 / GPT 移动端等无 Skill 环境）

这类平台不会自动运行 Skill。复制下面这段发到新对话，它就会按流程一步步带你走：

> 请按这个仓库的工作流辅助我做体育教育本科毕业论文开题：
> https://github.com/yanzhexie46/pe-thesis-research-skill
> 先读 README.md 和 SKILL.md，读不到就直说、不要假装读过，我再把文件发你。
> 读完不要直接写开题报告。先一次问我一个问题，依次确认：专业与专项、想研究的学段和项目、实习学校与可用班级/样本、导师和学校的要求、已有材料、完成时间。
> 信息没确认前不许替我编造：未核实的文献和量表标 PENDING，样本、伦理等没落实的标 BLOCKED。
> 每完成一个阶段（选题论证→文献检索核查→证据卡→研究设计与开题审查）就停下来，告诉我本阶段产出、已确认项、PENDING/BLOCKED 项、下一步需要我提供什么，等我说「继续」再往下。
> 现在从第一个问题开始。

## 内容

- `SKILL.md`：Agent Skill 入口与安全边界
- `templates/`：四类研究产物空白模板
- `docs/`：公开范围说明、数据契约、证据状态、AI 使用边界、错误反馈、样本规范、提示词包
- `knowledge/`：最小专业知识与研究方法框架（去案例化）
- `examples/sanitized/`：合成示例说明

真实案例、实际题录、量表核查记录、文献全文和个人材料不属于本分发包。

## 安装与使用

安装前请阅读 `SKILL.md` 及其引用文件。

### Muse

将仓库克隆后放入项目的 `.agents/skills/pe-thesis-research-skill/`，或按 Muse 当前版本的 Skill 管理命令校验并启用：

```bash
git clone https://github.com/yanzhexie46/pe-thesis-research-skill
```

普通 Muse 网页/应用界面若无本地 Skill 导入入口，请使用下方提示词包方式，不要假设它会自动读取克隆目录。

### Codex

把 Skill 文件夹放到项目级 `.agents/skills/pe-thesis-research-skill/`，或用户级 `~/.agents/skills/pe-thesis-research-skill/`，保持 `SKILL.md` 与 `templates/`、`docs/`、`knowledge/` 在同一文件夹内。重新开始会话后，明确要求使用本 Skill。

```bash
git clone https://github.com/yanzhexie46/pe-thesis-research-skill .agents/skills/pe-thesis-research-skill
```

### DeepSeek Harness

克隆仓库后，在 DeepSeek Harness 当前版本提供的插件/Skill 管理界面添加或导入含 `SKILL.md` 的目录，导入后确认 Skill 被识别且相对引用文件可读。**已于 2026-12-18 实机试跑验证**（DeepSeek 4.1 Flash）：一句话请求可正确触发选题论证模块、追问约束条件、候选方向标注未经检索、伦理硬门提醒生效。界面与导入路径可能随版本调整；若不支持直接导入外部目录，使用提示词包方式。

### 通用 Agent：克隆后按需读取

任何支持读取本地文件的 Agent 均可克隆本仓库，要求它先读 `SKILL.md`，再按请求读取对应模板、规范和知识文件。Agent 若不自动发现 Skill，直接在对话中说明使用本工作流并提供 `SKILL.md` 路径。

```bash
git clone https://github.com/yanzhexie46/pe-thesis-research-skill
```

### WorkBuddy

WorkBuddy 支持上传 ZIP 技能包（压缩包顶层须直接是 `SKILL.md`）。两种装法：

1. **上传正式版 ZIP（推荐）**：下载 [v1.0.1 正式版资产](https://github.com/yanzhexie46/pe-thesis-research-skill/releases/download/v1.0.1/pe-thesis-research-skill-v1.0.1.zip)（顶层即 `SKILL.md`，无需解压重打包），在 WorkBuddy 左侧「专家·技能·连接器」→「上传技能」选择该 ZIP。发行页：[Release v1.0.1](https://github.com/yanzhexie46/pe-thesis-research-skill/releases/tag/v1.0.1)。
2. **手动放置**：把仓库文件夹复制到 `~/.workbuddy/skills/pe-thesis-research-skill/`（Windows 为 `%USERPROFILE%\.workbuddy\skills\`，海外版为 `~/.workbuddy-ai/skills/`），重启 WorkBuddy 后在技能管理里确认已启用。

装完新建会话（旧会话不加载新技能），说「帮我做开题」应进入向导访谈，而不是直接交稿。

### GPT / Kimi / 通义等聊天型平台

没有 Skill 导入入口的聊天平台，用上方「一键开始」提示词：复制发到新对话，模型能联网读仓库就自己读，读不到就把 `SKILL.md` 文件发给它。提示词里「读不到就直说、不要假装读过」不要删。

### 豆包 / DeepSeek 网页或桌面端：提示词包兼容

网页/桌面端没有本地 Skill 导入时，按 `docs/PROMPT-PACK.md` 把任务说明、对应模块规范和所需模板复制到平台的自定义指令/提示词功能，或粘贴到新会话。每次只提供当前任务必要的模板与脱敏材料；不承诺自动发现、跨会话持久化或文件读写。敏感个人材料和文献全文不要粘贴到未获授权的平台。

## 输出与证据规则

产物使用 Markdown + YAML frontmatter；证据状态按书目存在性、主张支持度、量表适用性分别记录为 `VERIFIED`、`PENDING` 或 `REJECTED`。伦理条件未获人工确认时，不进入涉及未成年人或个人数据的招募、干预和正式采集。完整规则见 `SKILL.md` 与 `docs/`。

## 数据与隐私

本仓库只提供通用工作流、规范、空模板、知识框架和合成示例。个人材料、原始数据、授权文件和文献全文 PDF 不应进入仓库；不要把含身份信息的材料提交至 Git 或上传给未经批准的平台。

## 许可证

MIT，见 `LICENSE`。第三方题录、量表题本等不因本仓库采用 MIT 而获得再分发授权；本包不包含实际样本记录与量表题本。

## 文献环节升级：分步检索与合法获取

从模糊兴趣、不会用知网、无法取得全文或提交题录/摘要/PDF 均可启动文献模块。默认新手每次一个操作；可请求快速模式。依次完成概念拆解、检索式试查与迭代、题录提交、合法获取、筛选、分对象核查、可靠全文精读及复盘。见 [执行指南](docs/LITERATURE-WORKFLOW.md)。不提供付费全文自动下载。

原有证据三态不变；独立材料进度见 [数据契约](docs/DATA-CONTRACT.md)，接收全文不等于证据已核实。支持平台实际导出格式、CSV/Excel、粘贴题录与摘要、合法取得的 PDF，无法解析时先补材料。新增回归情境见 [测试记录](docs/LITERATURE-TESTS.md)，其中桌面推演与真实数据库操作严格区分。

## V1.0.1 变更日志

新增需求矩阵、计划/执行检索日志、统一筛选与相关性、稳定 Literature ID（沿用 ref_id）、文件/字段级核查、结构化精读记录、[综述论点与引文双向核对](docs/LITERATURE-SYNTHESIS.md)。补充访问状态、量表版本、OCR 分流、迭代停止与覆盖规则。原四模板和证据三态保留，新字段按需渐进采用。详细测试与复现方法见 `docs/LITERATURE-TESTS.md`。

## 发行候选核验与学生成果入口

当前正式版为 **v1.0.1**（[Release](https://github.com/yanzhexie46/pe-thesis-research-skill/releases/tag/v1.0.1)，资产 SHA-256 `e080577a488515a1090fb5de9d732bbe132b74100361ec8a275c7a66181ce48d`），已通过完整发行链及安装快照核对。版本号只读根目录 `VERSION`；本地版本不等于正式发行认证。T06 提供干净 Git 提交构建、完整安装清单校验、远程链只读验证与备份同步，见[发行身份](docs/RELEASE-IDENTITY.md)。新版本未建立正式 tag/Release 资产链时明确 PENDING，不自动发布。

T08在[学生入口](docs/STUDENT-ENTRY.md)集中展示当前阶段/成果、待核与受阻事项和唯一下一步，旧证据不迁移、不覆盖。命令工具只更新导航指针，证据三态与既有四类模板保持兼容。

开发回归：`python -m unittest discover -s tests -v`，然后`python scripts/check_distribution.py`。T07合成输入与独立原始输出、答案键及人工核对在`tests/`，不得用于真实论文证据；复测说明见[收尾测试记录](docs/CLOSURE-TESTS.md)。
