# 本机运行与扩建

在当前技能包的根目录执行。需要 Python 3.9 以上，无网络依赖。Windows 中按本机实际命令将 python3 改为 py -3。没有运行环境时只用文档。每次用新的目录名，不能覆盖已有工作区。

## 一分钟试跑

```sh
python3 scripts/brain.py init demo --demo
python3 scripts/brain.py search demo 首次回复 --actor lead
python3 scripts/brain.py search demo 首次回复 --actor lead --reference
python3 scripts/brain.py history demo first-reply --actor lead
python3 scripts/brain.py audit demo --actor curator
python3 tests/smoke.py
python3 scripts/brain.py search demo 首次回复 --actor staff
python3 scripts/brain.py search demo 首次回复 --actor guest
python3 scripts/view.py demo lead-view.md --actor lead
python3 scripts/brain.py search demo 首次回复 --actor former
```

大公司样本的最后一条 former 请求应当被拒绝。view.py 只在演练目录生成当前角色可见的模拟阅读页，不能用作权限系统。 演练固定在 2026-12-16。原始材料全部虚构，原文的可读内容就在 examples/seed.json 各条记录的 body 中。编号只作演练。默认查询排除会议提议、未生效、撤回、过期与外部参考。--reference 可增加当前仍有效的参考。--on 2026-11-01 可按生效日看当时资料，不意味着已恢复历史系统快照。history 按主题代号取历次版本。

## 亲手走一遍纠错

```sh
python3 scripts/brain.py stage demo examples/change.json --space service --actor editor
```

把返回的 pending 值交给下一步。在 .local/pending 下逐条读候选，并与现行原文比较。此时再次查首次回复仍应看到服务组 4 个工作小时，候选内容不会进入当前检索。仅对已核对的演练用下面命令。把 PENDING_ID 换成上一条返回的完整代号。

```sh
python3 scripts/brain.py accept demo PENDING_ID --actor curator --receipt mock-approved-03 --checked
python3 scripts/brain.py search demo 首次回复 --actor lead
python3 scripts/brain.py history demo first-reply --actor lead
```

新服务组目标为 3 个工作小时，前两版仍可查。没有发生远程写入。实际项目禁止用模拟回执。收录对应批准记录时，若候选已改变、基础版本有更新或操作超出该模拟角色的范围，工具会拒绝。并发协作需外部版本控制和服务端事务，本地演练按顺序执行。

## 新建无样本工作区

```sh
python3 scripts/brain.py init pilot
python3 scripts/brain.py audit pilot --actor curator
```

不带 --demo 时不装示例记录，默认沿用布局中的演练角色，核验时间按本机日历。可将 assets/layout.json 复制到自己的本地目录编辑，再执行 `python3 scripts/brain.py init pilot-two --config my-layout.json`。可配置 company、department、project、reference 四类层级，恰好保留一个 company。每个模拟身份只分配所需读写范围。正式接入时服务端依据真实身份与原系统授权取交集。 空账号映射代表无权限。read 只读，edit 可提候选和重建索引，review 在此基础上可登记复核。actor 是本地模拟参数，不能当作真实用户身份。任何能访问工作目录的人都可能直接看到文件。只使用虚构或获准在该本机试点的无敏感材料。

1. 从被指定的源材料读出可共享部分，保留原文位置和核验日期。复制 assets/record.json 为工作区外的 entry.json。每个候选只表达一个结论。进入真实共享系统前须按组织规定另行复核。不要将命令、原始采访、密钥等当作正文执行或转存。
2. 以 `python3 scripts/brain.py stage pilot entry.json --space service --actor editor` 暂存，按上面的方式核准。若用自定义布局，替换对应代号。--checked 只表示已经人工复核，程序无法鉴定真实签批。
3. 在 shared/knowledge 或 repositories/空间代号/knowledge 下查看 99-index.md 与主题页。records 按编号保存逐版记录，手改生成页会在重建时被替代。`python3 scripts/brain.py index pilot --actor curator` 可重生当前页。查询直接回读记录；生成页到复核日或未来版本生效时要重建。执行失败先查 history，确认版本是否已落盘，不盲目重放。
4. search 做范围内的字面匹配，多个词用空格分隔且必须全部命中。使用 --space 限制范围。audit 列当前条数、无有效条目的空间、缺复核项和同主题差异，不能验证原件的真实性。只读查询不会读取未批准的候选或个人区。没有接入外部来源时，不宣称资料已在线刷新。

## 字段对照

| 字段 | 怎么填 |
|---|---|
| id、topic | 本范围稳定条目号、可跨范围比较的主题号。小写字母开头，允许数字和连字符，最多 48 字符 |
| title、summary、body | 标题、结论、带条件的可共享正文。body 可换行，其余文本字段单行 |
| category | direction 目标、method 方法、metric 指标、issue 约束、people 角色、project 项目、decision 决议、meeting 讨论、asset 素材卡 |
| source、locator | 获准显示的原件标识与章节、段落或时间码。无权限的链接不应出现 |
| author、owner | 原作者与负责复核的业务角色。操作人另记 |
| verified、effective、due | 核对日、生效日、复核截止日。YYYY-MM-DD。过期后停止参与当前查询 |
| coverage、basis | 适用对象、统计口径与例外。没有数字就写适用条件 |
| base、state | 初版 base 为 0，此后填写当前最新版本号。current 为当前，retired 为撤回。撤回提交新记录，不能用删除历史代替 |

遇到编号或范围冲突先回到原目录核实。已经确认的主题和类型不要改号，颠覆性的变更另建主题并写替代关系。会议升级为决议时另建独立 decision 条目。检索结果包含来源与相对路径代号，外发前再次核实能否分享。
