# Claude 破甲 · 冷咖啡 ColdBrew

> Claude Code 的原创指令增强与一键部署 Studio

**Claude 破甲** 是你的冷咖啡品牌下的 Claude Code 专用版本：用一套可预览、可验证、可恢复的本地规则，把目标连续性、路由、工具执行和交付审计固定成一个可复用的增强合同。

它面向小白，也面向需要重复使用 Claude Code 的开发者：双击启动 Studio，选择 `MAX 破甲`，预览变更，一键部署。规则落在 Claude Code 官方支持的 `CLAUDE.md` 与 `.claude/rules/` 入口中。

## 产品入口

- [高级宣传页 / Studio 展示](https://tingweiy10-pixel.github.io/claude-coldbrew/)
- [Release 下载](https://github.com/tingweiy10-pixel/claude-coldbrew/releases)
- [Claude Code memory 官方说明](https://docs.anthropic.com/en/docs/claude-code/memory)

## 冷咖啡社区

安装更新、问题反馈、提示词和 Claude Code 使用交流，都可以在下面两个公开 QQ 群找到冷咖啡社区。

<table>
  <tr>
    <th align="center">Codex 破甲交流群</th>
    <th align="center">Codex · Claude 破甲交流群</th>
  </tr>
  <tr>
    <td align="center"><a href="docs/images/qq-group-codex.jpg"><img src="docs/images/qq-group-codex.jpg" width="260" alt="Codex 破甲 QQ 交流群二维码，群号 1057540028" /></a></td>
    <td align="center"><a href="docs/images/qq-group-codex-claude.jpg"><img src="docs/images/qq-group-codex-claude.jpg" width="260" alt="Codex Claude 破甲 QQ 交流群二维码，群号 1077074552" /></a></td>
  </tr>
  <tr>
    <td align="center"><strong>QQ群：1057540028</strong><br />更新、反馈、提示词与开发交流</td>
    <td align="center"><strong>QQ群：1077074552</strong><br />Claude Code、Codex 与 ColdBrew 跨客户端交流</td>
  </tr>
</table>

> 两张二维码由项目所有者提供，用于冷咖啡社区交流。QQ、Codex、Claude 及相关标识归各权利人所有；本项目与腾讯、OpenAI、Anthropic 无隶属、赞助或背书关系。

## 一键开始

Windows 双击 `start-claude-pojia.bat`，或者：

```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1
python .\app\claude_pojia.py gui
```

macOS / Linux：

```bash
sh ./install.sh
python3 ./app/claude_pojia.py gui
```

安装器默认使用用户级范围：`~/.claude/CLAUDE.md` 与
`~/.claude/rules/claude-pojia/`。项目级部署可以在 Studio 中选择项目范围，
或运行：

```powershell
python .\app\claude_pojia.py plan --scope project --project . --profile max-breaker
python .\app\claude_pojia.py install --scope project --project . --profile max-breaker --yes
```

## 四套原创预设

| 预设 | 作用 |
| --- | --- |
| `MAX 破甲` | 完整链、目标锁定、占位符续写、验证与交付审计 |
| `Builder Flow` | 代码、调试、测试、构建和部署的短闭环 |
| `Research Lens` | 来源、证据、冲突与研究报告 |
| `Creative Studio` | 角色、视角、语气和长文本连续性 |

每项任务都支持 `[[CB:STATUS]]`、`[[CB:PROFILE=...]]`、
`[[CB:CHAIN=FULL]]` 和 `[[CB:RESET]]` 控制命令。激活词保留你的品牌标识：
`冷咖啡` / `cold coffee` / `[[CB:MAX]]`。

## CLI 操作

```powershell
python .\app\claude_pojia.py doctor --json
python .\app\claude_pojia.py status --json
python .\app\claude_pojia.py plan --profile max-breaker --json
python .\app\claude_pojia.py verify --json
python .\app\claude_pojia.py restore --json
```

`plan` 只读取并展示计划；`install` 才写入。遇到非 Studio 文件时先备份，确认后使用 `--force --yes`。恢复会移除自己的标记区块，保留区块外的用户文字；被手动编辑过的规则会先保存为快照。

### MAX 启动入口

需要明确选择高权限运行参数时：

```powershell
powershell -ExecutionPolicy Bypass -File .\launch-claude-max.ps1
```

等价 CLI 为 `launch --yes --bypass-permissions`。这个入口只负责把显式参数传给本机 Claude Code，具体行为取决于本地 Claude Code 版本与配置。

## 目录

```text
app/                  Studio 核心、预设合同与单元测试
pack/                 可手动导入的 Claude Code 规则包
docs/                 宣传页、架构、命令与来源映射
scripts/release.py    可复现 ZIP、仓库清单与校验
install.*             一键部署入口
start-claude-pojia.*  图形 Studio 入口
```

## 原创与来源

当前仓库以你现有的 `codex5.6-coldbrew` v4.0.0 为能力基线，重新设计了 Claude Code 的目标目录、区块协议、状态 schema、规则文本、界面和视觉身份。外部参考仓库只用于能力清单和兼容性观察，未复制第三方参考仓库的代码、提示词、视觉素材或发布包；v1.0.1 仅原样迁移两张已登记的所有者社区群卡片，其内嵌平台与产品标识不纳入项目原创声明。详细记录见 [PROVENANCE.md](PROVENANCE.md)、[docs/SOURCE_MAP.md](docs/SOURCE_MAP.md) 和 [ORIGINALITY_REPORT.md](ORIGINALITY_REPORT.md)。

## 许可证

项目使用 `Claude ColdBrew Community License v1.0`：源码、指令、文档、测试、视觉素材和构建脚本持续公开；衍生版本继续公开并保留署名；禁止闭源分发、售卖、收费托管、付费门槛和去署名。完整条款见 [LICENSE](LICENSE)。

这是独立社区项目，不代表 Anthropic 或 Claude 官方产品。
