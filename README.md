# Jasper 的个人技能市场

`jasper-skills` 为 Codex 和 Claude Code 提供同一套插件。目前包含 `j-regression`，三个技能均配置为仅手动调用。

## 安装与更新

从 GitHub 安装需要该仓库的读取权限，且目标分支已包含插件清单。每个客户端首次添加一次市场即可。

### Codex

```sh
codex plugin marketplace add JasperJiang/my_prompts
codex plugin add j-regression@jasper-skills
```

更新时先刷新市场，再安装最新版本。

```sh
codex plugin marketplace upgrade jasper-skills
codex plugin add j-regression@jasper-skills
```

### Claude Code

```sh
claude plugin marketplace add JasperJiang/my_prompts
claude plugin install j-regression@jasper-skills
```

更新时运行 `claude plugin update j-regression@jasper-skills`。也可以在 `/plugin` 的 Marketplaces 中为该市场开启自动更新。

## 手动调用

安装或更新后新开会话，在目标项目里输入命令并补充范围。

| 用途 | Codex | Claude Code |
| --- | --- | --- |
| 初始化回归文档 | `$j-regression:j-skill-dev-regression-init` | `/j-regression:j-skill-dev-regression-init` |
| 更新回归用例 | `$j-regression:j-skill-dev-regression-update` | `/j-regression:j-skill-dev-regression-update` |
| 执行回归测试 | `$j-regression:j-skill-dev-regression-run` | `/j-regression:j-skill-dev-regression-run` |

## 维护和发布

- 在 `plugins/<插件名>/skills/` 下按 [AGENTS.md](AGENTS.md) 添加技能。插件内的脚本和参考资料随目录一起分发。
- 新插件在自己的 `.claude-plugin/plugin.json` 中声明名称和版本，并在[市场清单](.claude-plugin/marketplace.json)中注册相对路径。
- 发布前递增[插件版本](plugins/j-regression/.claude-plugin/plugin.json)，运行以下检查，再将变更推送到市场跟踪的分支。

```sh
claude plugin validate .
claude plugin validate ./plugins/j-regression
```
