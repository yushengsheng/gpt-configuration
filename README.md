# GPT / Codex 配置

此仓库保存 Codex 全局规则模板、手动安装的第三方技能和本地插件。官方内置技能由 Codex 自行提供。

## 同步全局规则

通用规则维护在 [全局规则模板](templates/codex-global-agents.md)。仓库根目录的 [AGENTS.md](AGENTS.md) 记录本仓库专属约定。

在目标电脑上，将模板内容同步到 Codex 的全局 `AGENTS.md`，默认位置为 `~/.codex/AGENTS.md`。如果已有全局规则、自定义配置目录或覆盖文件，先核对实际使用的文件和差异，再合并需要的条款，保留本机专属约定。

已有本仓库管理区块时，使用标准库脚本检查或同步，避免只拉取仓库却遗漏本机生效文件：

```powershell
py -3 sync-global-rules.py
py -3 sync-global-rules.py --apply
```

默认只检查，有差异返回 1；`--apply` 先备份，再原子替换管理区块，保留区块外的本机约定。备份位于 Codex 配置目录的 `backups/global-rules/`。可用 `--codex-home` 指定自定义目录；非 Windows 将 `py -3` 换成 `python3`。已有全局文件但没有唯一管理区块时停止，需先人工合并；模板不会自行应用到已打开会话，更新后用新会话验收。

## 已收录技能

| 技能 | 本机快照 | 用途 | 使用依赖 |
| --- | --- | --- | --- |
| `archify` | 3.0.1 | 生成架构图、流程图、时序图等 | Node.js 18 或更新版本；预览和导出依赖按技能要求配置 |
| `opencli-browser` | 本机安装版本 | 通过 OpenCLI 操作 Chrome | OpenCLI、Chrome 和浏览器桥接扩展；运行 `opencli doctor` 检查 |
| `team-mode` | oil-oil/codex-team-mode `8eab25b` | 按任务收益拆分探索、执行、评审等子 agent 并由主 agent 验收 | Codex 原生子 agent；诊断脚本需要 Python 3.10+ |
| `todo` | Smart TODO Flow 3.0.0，本地适配 | 按任务风险维护计划和清单，在已有授权内连续执行 | 只读审查不写项目记录；保留 MIT 许可证 |
| `handoff` | Smart TODO Flow 3.0.0，本地适配 | 保存跨会话所需决定与未完成进度 | 不重复已有记录；交接文件本身不授予执行权限 |
| `xiao-er-mei` | 本机 Claude 技能适配版 | 系统重构与优化；仅明确要求“用小而美技能……”时启用 | 无额外依赖 |

`skills/` 保存完整的技能目录，包括说明、脚本、资源和原有许可证。未收录官方内置技能、插件缓存、账号登录状态或凭据。

## 在其他电脑安装

1. 安装 Codex 和 Python 3，将本仓库克隆或下载到本机。
2. 在仓库目录执行：

   ```sh
   python3 install-skills.py
   ```

   Windows 可使用：

   ```powershell
   py -3 install-skills.py
   ```

3. 按上表配置技能依赖。若 Codex 未显示新技能，重新启动 Codex。

脚本默认复制到当前用户的 `~/.agents/skills/`，供不同项目使用。仅处理仓库收录的技能；同名技能内容一致时跳过，内容不同时停止，不会直接覆盖。

“小而美”已关闭自动调用。请同时按前文同步全局规则，其中的中文口令规则支持“用小而美技能……”；普通优化或重构请求不会触发该技能。

## 更新已安装技能

先拉取仓库最新版本，再执行：

```sh
git pull
python3 install-skills.py --force
```

`--force` 会将有变化的同名技能移到 `~/.agents/skills-backups/<时间>/` 后安装仓库版本。备份目录位于技能扫描目录之外，避免重复加载；其他技能不受影响。Windows 将 `python3` 换成 `py -3`。

本机技能更新后，需要将对应完整目录更新到仓库的 `skills/`，提交并推送；其他电脑再拉取并运行安装脚本。Git 不会自动同步用户技能目录。

## 本地 Codex 插件

`plugins/codex-auto-retry/` 提供一个仅在 Codex 运行时工作的自动继续插件：当 `Stop` Hook 识别到模型容量错误时，按退避间隔和次数上限继续当前任务。它不使用 macOS 系统级点击。安装和限制见 [插件说明](plugins/codex-auto-retry/README.md)。

说明文件可以共享，软件依赖、插件连接和账号授权需要在各电脑单独配置。这些目录用于本地 Codex，普通 ChatGPT 网页聊天不会直接读取本机目录。

技能目录结构和加载位置参考 [OpenAI 官方技能文档](https://learn.chatgpt.com/docs/build-skills)。

## 默认入口与兼容性

- 本机图片与 PDF 默认使用维护中的内置技能或插件。旧用户技能文件保留，以 `[[skills.config]]` 的具体绝对路径停用；不要按同名技能整体停用。该路径应由目标电脑实际目录生成，不直接复制另一台电脑的路径。
- 浏览器先使用当前会话可用的连接器或浏览器工具；仓库中的 `opencli-browser` 是可选技能快照，不代表本机已安装 OpenCLI 或桥接扩展。
- REA 和 Craft 按问题与当前能力选择主入口；REA 只有 CLI 时可按技能回退，不必为了技能列表完整而增加 MCP 常驻连接。
- npm 安装的 CLI 与桌面内置 CLI 独立更新，不替换桌面安装目录内的二进制文件。维护配置或插件前核对实际调用入口、`--version` 和命令帮助；较新的配置应分别验证两者能否读取，避免旧 CLI 管理新配置。
- 仓库中的自动继续插件是可选功能，存在源码不代表已安装或启用。本机此次核对未发现启用项，未自动激活 Hooks。插件只对同一任务执行有限自动继续，不实现切换模型；模型切换依赖客户端暴露的能力和授权。
