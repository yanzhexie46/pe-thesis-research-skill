# 发行版本与安装快照

`VERSION`是当前版本号唯一权威来源。README历史变更日志中的版本名不是新的权威字段。开发分支的候选构建不是正式发行；只有维护者决定创建正式tag/Release。本工具不执行这些远程写操作。

## 可重复构建

在干净已提交仓库执行：

```sh
python scripts/release_tools.py build . ../candidate-unique
python scripts/release_tools.py verify ../candidate-unique
```

源代码从`git archive HEAD`读取，因此source_commit对应实际构建文件，不从脏工作树猜测。可选`--tag TAG`必须已存在且指向HEAD；没有tag传空值，不补造历史对象。输出目录及同名ZIP必须不存在，SKILL.md直接在ZIP顶层。构建输出包含文件清单MANIFEST.json及ZIP；命令返回资产文件名/SHA-256。候选资产指纹在外部记录，不自嵌到ZIP本身。

仓库MANIFEST.md为旧格式兼容清单，用`python scripts/check_distribution.py --write-manifest`更新。候选包MANIFEST.json记录version、source_commit、tag（可空）、built_at、channel=candidate、相对路径、字节数、SHA-256及排除范围。清单不含自己指纹以避免自引用；verify还比较VERSION与清单版本。`.gitattributes`指定文本LF，历史安装CRLF与Git归档LF字节可能不同，应区分历史快照和新候选包，不改写过去已匹配的事实。

仅分发公开根文件及docs/templates/knowledge/prompts/scripts/examples，排除.git、tests、.github、dist、work、outputs、PDF、题录、办公文件、凭据和缓存。仓库开发测试使用明示合成夹具，真实论文材料从不复制入库。不要把含用户信息的文件添加到公开目录；构建白名单不能代替人工隐私/版权审查。

## 校验与信任边界

`verify DIRECTORY`逐项输出missing/modified/extra/matched、清单声称的commit/tag。额外文件也会导致本地校验不通过，不静默忽略；唯一元数据例外是已声明排除的根目录.git，输出excluded_metadata并原样保留，不纳入分发内容匹配。路径越界、重复路径、符号链接或缺必要字段拒绝。未联网或无tag/Release时输出“本地文件校验通过，远程发行身份尚未验证”，身份PENDING。

正式发布后可使用：

```sh
python scripts/release_tools.py verify INSTALL --online --repository OWNER/REPO --tag TAG --asset ASSET.zip
```

远程只读HTTPS GitHub API：确认源码commit存在；解析轻量/注解tag对应提交；核实已发布Release和资产名；校验GitHub资产digest与实际ZIP字节；ZIP完整文件集合及每个文件须与安装快照一致（含MANIFEST.json）。缺摘要/未发布/网络失败/版本冲突均PENDING。本地自写证明文件不能认证发行。远程调用无账号令牌输入；不保证受限网络可访问。测试里的远程模拟只证明代码分支，不是本仓库真实发行认证。

CLI退出码：`verify DIRECTORY`明确只校验本地，MATCHED返回0、不匹配返回1；`verify --online`要求完整发行认证，仍PENDING返回2（不能被自动化当通过），仅RELEASE_IDENTITY_VERIFIED返回0。build/sync返回0仅表示相应本地构建/复制操作完成，不代表发行认证。

成功链依次含SOURCE_COMMIT_CONFIRMED、TAG_CONFIRMED、RELEASE_ASSET_CONFIRMED，以及本地MANIFEST_MATCHED、INSTALLED_SNAPSHOT_MATCHED，最后才RELEASE_IDENTITY_VERIFIED。只有五文件局部匹配时不能输出全包MATCHED。Release不存在时保持PENDING，不追溯创建tag或Release来美化历史。

## 安装同步

```sh
python scripts/release_tools.py sync PACKAGE NEW_INSTALL
python scripts/release_tools.py sync PACKAGE EXISTING_INSTALL --replace-existing --backup NEW_BACKUP
```

已有安装必须经用户授权覆盖，指定全新备份路径。先核候选完整性及目标未知文件；目标有不在新包中的文件则停止，不删除用户资料。全部旧安装先复制备份，再复制新包，结束做完整verify。目标和包/备份重叠、符号链接、已占用备份路径拒绝。复制中断保留备份，暂停人工恢复，不能宣称成功；重新开会话验证新Skill加载，文件同步不代表当前会话已经重新加载。

同步只复制MANIFEST.json列出的公开文件及MANIFEST.json本身。即使候选目录来自Git clone并带.git，也不复制候选Git元数据；新安装不带入.git，已有安装的.git仅在备份后原样保留，不能被候选覆盖。

## 发布门槛

T06工具测试正常/修改/缺失/额外/离线及模拟远程链；真实发行链仍需维护者发布后核验，不能因测试通过设置真实身份VERIFIED。T07独立错误注入、T08入口更新及集成通过后才向维护者提交验收；Codex不得自动合并/创建正式tag/发布Release。
