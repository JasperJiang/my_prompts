# 仓库约定

请始终使用简体中文与我对话。

## 个人技能命名

本仓库存放我个人使用的技能。为避免与其他来源的技能重名，所有技能统一使用 `j-skill-` 前缀。

- 新建、导入或重命名技能时，技能目录名和 `SKILL.md` 顶部 YAML 中的 `name` 必须完全一致，且只添加一次前缀。
- 用于分类的上级目录（如 `plugins/j-regression/skills/`）无需添加前缀。
- 重命名技能时，同步更新仓库内引用该技能的名称和路径。

例如，`plugins/j-regression/skills/j-skill-dev-regression-init/SKILL.md` 中应写 `name: j-skill-dev-regression-init`。

## 调用与安装

- 本仓库的技能只允许用户显式调用。即使任务与技能描述相符，也不要主动调用或串联执行其他技能。
- 每个技能的 `SKILL.md` 顶部 YAML 必须设置 `disable-model-invocation: true`，并在同目录的 `agents/openai.yaml` 中设置 `policy.allow_implicit_invocation: false`。
- 保持 Codex 和 Claude Code 共用同一份技能，配套资源使用相对路径。新增分类或技能无需修改安装脚本。
- 只管理本仓库技能的软链接，保留其他技能和客户端全局设置。安装后用 `./install.sh --check` 检查。

## 插件发布

- 两个客户端共用根目录的 `.claude-plugin/marketplace.json` 和各插件的 `.claude-plugin/plugin.json`。每个插件的技能放在 `plugins/<插件名>/skills/<技能名>/`，引用的资源必须在同一插件内。
- 发布时递增对应插件清单中的版本，验证市场和插件清单。保留技能的 `j-skill-` 前缀，文档中区分插件调用名和开发模式调用名。
- 同一个客户端避免同时安装同一组技能的插件和开发软链接。
