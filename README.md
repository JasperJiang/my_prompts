# 个人技能

在仓库根目录运行 `./install.sh`，再新开 Codex 或 Claude Code 会话。脚本使用 Ruby 和标准库 YAML，在本机的 `~/.agents/skills/` 和 `~/.claude/skills/` 下创建指向本仓库的目录软链接。两个客户端共用同一份文件，其他技能的触发方式保持原样。

## 手动调用

在目标项目中输入下表中的命令，后面可以补充任务范围。

| 用途 | Codex | Claude Code |
| --- | --- | --- |
| 初始化回归文档 | `$j-skill-dev-regression-init` | `/j-skill-dev-regression-init` |
| 更新回归文档 | `$j-skill-dev-regression-update` | `/j-skill-dev-regression-update` |
| 执行回归测试 | `$j-skill-dev-regression-run` | `/j-skill-dev-regression-run` |

## 管理安装

| 命令 | 用途 |
| --- | --- |
| `./install.sh` | 安装到两个客户端，可重复执行 |
| `./install.sh codex` 或 `./install.sh claude` | 只安装到指定客户端 |
| `./install.sh --check` | 只读检查技能名称、手动调用配置和链接，可加 `codex` 或 `claude` 限定范围 |
| `./uninstall.sh` | 仅移除指向本仓库当前技能目录的对应链接，也可指定客户端 |

修改技能正文后无需重新安装。新增技能后重新运行安装命令。移动仓库、重命名或删除技能前先卸载，完成变更后再安装，以免留下失效链接。同名冲突会跳过并返回非零退出码。

新技能放在任意分类目录下，按 [AGENTS.md](AGENTS.md) 设置名称和两项手动调用配置。安装前脚本会检查所有匹配 `**/j-skill-*/SKILL.md` 的技能，发现配置缺失或名称重复时停止安装。
