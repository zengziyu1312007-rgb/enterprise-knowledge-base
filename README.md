# 企业外脑搭建 · Enterprise Knowledge Base

**规划并落地多部门、跨团队与跨项目的分权企业 AI 知识库 Skill。**

适用于需要区分公司通则、部门原文、跨部门项目与外部参考资料的组织。支持规划资料归属目录、角色权限矩阵、员工使用端与建设管理端职责分离、跨库检索冲突并列、人员撤权演练与分阶段实施验收，并内置可在本机直接运行的多角色模拟试点。若团队共用同一阅读范围，无需多仓隔离，请使用轻量版 [`team-knowledge-base`](https://github.com/zengziyu1312007-rgb/team-knowledge-base)。

由 **Peter 玩 AI** 发起 · MIT License

[快速上手](START-HERE.md) · [Skill 正文](SKILL.md) · [纯文字单文件版](READ-ALL.md) · [下载 v1.0.0](https://github.com/zengziyu1312007-rgb/enterprise-knowledge-base/releases/tag/v1.0.0)

## 核心架构与职责分离

| 层级／端 | 职责 | 边界约束 |
|---|---|---|
| 公司共享层 `company` | 全员可用的通用共识、制度通则与公共技能 | 不放部门敏感原件或单项目私有约定 |
| 部门资料仓 `department` | 各业务部门维护的专业原文、指标口径与流程 | 跨部门默认不可直读未授权原件 |
| 跨组项目仓 `project` | 指定跨部门项目成员与访客共用的项目资料 | 随项目周期授权，已撤权账号（`former`）拒绝检索与导出 |
| 外部参考层 `reference` | 行业材料与外部参考，检索默认过滤，显式加 `--reference` 才并列参考 | 不参与正式制度裁决 |
| 员工端 vs 建设端 | 普通员工只接收本人可用入口；架构与管理配置独立留存 | 跨空间出现口径差异时并列展示范围、时点与出处，不自动覆盖 |

## 安装与启动

### 方式一：作为 Skill 安装（Codex / Claude Code / WorkBuddy）

下载 [Release v1.0.0 ZIP](https://github.com/zengziyu1312007-rgb/enterprise-knowledge-base/releases/tag/v1.0.0) 解压，或直接克隆到工具的技能目录：

```bash
# Codex
git clone https://github.com/zengziyu1312007-rgb/enterprise-knowledge-base.git ~/.codex/skills/enterprise-knowledge-base

# Claude Code
git clone https://github.com/zengziyu1312007-rgb/enterprise-knowledge-base.git ~/.claude/skills/enterprise-knowledge-base
```

WorkBuddy 或其他支持本地技能文件夹的 AI 助手，将整个 `enterprise-knowledge-base` 目录放入对应 `skills` 目录即可。

### 方式二：仅支持聊天或无代码执行环境的 AI

发送 [READ-ALL.md](READ-ALL.md)（或 Release 中的 `enterprise-knowledge-base-READ-ALL.md`），交付归属目录、角色矩阵、员工与建设端实施清单、跨库问答手工演算及回退步骤，并明确标注尚未完成生产权限隔离。

### 直接复制给接手 AI 的启动话术

```text
读 SKILL.md。请为拥有多个部门和跨部门项目的企业搭一套分权限的 AI 知识库。先在新目录跑包内虚构组织，展示普通员工、部门负责人、项目成员和已撤权账号对同一个问题的不同结果。再结合我已有的授权材料，生成归属目录、角色矩阵、首批接入清单、企业端与员工端的实施计划和验收记录。优先复用现有身份、文档和项目系统。有权限且在本次范围内的本地工作直接做。只拿到演练材料时交付试点和缺口，不要连接真实账号、复制真实全库或宣布已上线。
```

## 一分钟多角色本地演练与自检

仅依赖 Python 3.9+ 标准库，不联网、不触碰真实企业系统：

```bash
# 运行 55 项内置自检（多空间隔离、口径差异并列、普通员工/部门/访客/撤权账号对比、候选审核与撤回）
python3 tests/smoke.py

# 校验包内原始文件哈希
shasum -a 256 -c SHA256.txt

# 在独立新目录创建虚构多部门组织并对比不同角色检索同一问题
python3 scripts/brain.py init /tmp/ent-demo --demo
python3 scripts/brain.py search /tmp/ent-demo 首次回复 --actor lead
python3 scripts/brain.py search /tmp/ent-demo 首次回复 --actor staff
python3 scripts/brain.py search /tmp/ent-demo 首次回复 --actor guest
python3 scripts/view.py /tmp/ent-demo /tmp/staff-view.md --actor staff
```

完整架构、身份接口对接、检索规则、运维回退与工单拆分见 [references/architecture.md](references/architecture.md)、[references/interfaces.md](references/interfaces.md)、[references/retrieval.md](references/retrieval.md) 与 [references/operations.md](references/operations.md)。

## 目录结构

```text
enterprise-knowledge-base/
├── SKILL.md                 企业外脑七步实施次序与运行边界
├── START-HERE.md            面向企业外脑规划与实施方的启动指令
├── READ-ALL.md              纯文字单文件合并版
├── assets/                  AGENTS 模板、归属卡、多空间布局、接入清单、管理端/员工端/建设端模板
├── examples/                虚构多部门组织种子数据、跨部门演练场景与修订样例
├── references/              架构职责、本地命令、系统对接约定、检索引用、发布回退与实施工单
├── scripts/                 brain.py（多空间建库、检索、冲突并列、审核）与 view.py（按角色导出模拟视图）
└── tests/                   smoke.py（55 项本地自检）与分环境验收表 acceptance.md
```

## 安全与生产落地边界

- 本仓库供规划和实施人员使用，内置组织与材料全部为虚构样本，不含任何真实企业数据、客户资料或系统凭证。
- 本地脚本中的 `--actor` 与 `view.py` 仅用于在本机模拟分权策略与验收口径，不是线上身份认证或加密访问控制系统。
- 正式生产落地必须对接企业既有身份目录（SSO / IAM）、原文档系统权限、缓存隔离与审计机制；验收表按「本机模拟／测试环境／生产已验／未验或阻塞」分项如实记录，不以本地脚本通过替代生产上线验收。

## 关联开源 Skills

| 场景 | 仓库 | 说明 |
|---|---|---|
| 个人外脑与 24 人智囊团 | [exobrain-skill](https://github.com/zengziyu1312007-rgb/exobrain-skill) | 个人背景与经验积累、24 位名人七个职能团、Claude 账号安全 |
| 单团队共用知识库 | [team-knowledge-base](https://github.com/zengziyu1312007-rgb/team-knowledge-base) | 共用同一阅读范围的团队手册、会议、口径归档与带出处问答 |
| 多部门分权企业外脑 | [enterprise-knowledge-base](https://github.com/zengziyu1312007-rgb/enterprise-knowledge-base) | 多部门与跨项目权限矩阵、冲突并列、撤权演练与实施验收 |
| 通用内容生产工作流 | [content-production-workflow](https://github.com/zengziyu1312007-rgb/content-production-workflow) | 从选题、脚本、分镜画布到交付与发布后七天复盘 |
