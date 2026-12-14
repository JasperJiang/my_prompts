# 仓库约定

请始终使用简体中文与我对话。

## 个人技能命名

本仓库存放我个人使用的技能。为避免与其他来源的技能重名，所有技能统一使用 `j-skill-` 前缀。

- 新建、导入或重命名技能时，技能目录名和 `SKILL.md` 顶部 YAML 中的 `name` 必须完全一致，且只添加一次前缀。
- 用于分类的上级目录（如 `regression/`）无需添加前缀。
- 重命名技能时，同步更新仓库内引用该技能的名称和路径。

例如，`regression/j-skill-dev-regression-init/SKILL.md` 中应写 `name: j-skill-dev-regression-init`。

## 调用与安装

- 本仓库的技能只允许用户显式调用。即使任务与技能描述相符，也不要主动调用或串联执行其他技能。
- 每个技能的 `SKILL.md` 顶部 YAML 必须设置 `disable-model-invocation: true`，并在同目录的 `agents/openai.yaml` 中设置 `policy.allow_implicit_invocation: false`。
- 保持 Codex 和 Claude Code 共用同一份技能，配套资源使用相对路径。新增分类或技能无需修改安装脚本。
- 只管理本仓库技能的软链接，保留其他技能和客户端全局设置。安装后用 `./install.sh --check` 检查。
