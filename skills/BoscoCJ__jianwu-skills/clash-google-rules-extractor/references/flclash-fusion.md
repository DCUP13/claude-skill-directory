# FlClash 融合配置维护

## 选择本次 TAGSS 基底

按用户这次给出的来源执行。脚本的 `--tagss` 只读取明确指定的 YAML。

1. **给了新订阅 URL**。将它作为独立 URL 配置添加到 FlClash，等该配置下载成功，再用这条配置 ID 对应的 `profiles/<id>.yaml` 作为基底。可以通过导入前后的配置 ID 对照定位。若 ID 对照不唯一，在本机对 URL 做精确匹配，或由用户确认新配置名称。只报告配置名称、ID 或文件路径，订阅 URL 及其令牌留在本机。
2. **给了新 YAML、配置名称或 ID**。优先使用明确指定、尚未融合的 TAGSS 配置。配置名称重名时用 ID 区分。
3. **没有指定 TAGSS 来源**。如果只有一个明确的原订阅配置，使用它的本地 YAML。只有在用户要求刷新原 URL 时，才用刷新后的同一配置文件。新旧原订阅同时存在、且无法从当前任务唯一确定基底时，列出配置名称和 ID，请用户选定。文件更新时间可以核对下载是否成功，不能单独决定使用哪一份。

macOS 常见路径是 `~/Library/Application Support/com.follow.clash/profiles/<id>.yaml`。可只读查询同目录下 `database.sqlite` 的 `profiles` 表，平时只取 `id,type,label`。来源需要有完整的节点、策略组和规则。保留旧原订阅和旧融合配置，避免将当前生效的应用 `config.yaml` 或已融合文件当成基底。新 URL 下载失败时停止本次生成，保留上一版。

## 更新其他来源

- **土星通信**。用有效账号在官方 App 同步线路，使用同步后生成的 `~/Library/Application Support/com.tidalab.client/config.yaml`。这份文件的 `proxies` 列表才是节点来源。对比文件更新时间和节点数量即可判断读取是否成功，勿回显节点凭据。如果只更新了 TAGSS，可以沿用上次有效的土星节点快照。若土星凭据疑似过期，先确认官方 App 中的新节点可用，再生成。
- **Mihomo 和 Geo 数据**。使用本机已有的 Mihomo。土星 App 可用 `/Applications/土星通信.app/Contents/MacOS/mihomo`。Geo 数据可取 FlClash 应用支持目录。脚本在临时目录运行 `mihomo -t`，不会启动代理或切换系统网络。

## 生成和切换

以下从技能目录运行。把示例里的 `<TAGSS 配置 ID>` 换成刚确认的本机配置 ID。输出目录需已存在，应位于仓库和两个应用的配置目录之外。

```bash
flclash_dir="$HOME/Library/Application Support/com.follow.clash"
saturn_dir="$HOME/Library/Application Support/com.tidalab.client"
fusion_dir="$HOME/Library/Application Support/FlClash-Saturn"

ruby scripts/refresh_flclash.rb \
  --tagss "$flclash_dir/profiles/<TAGSS 配置 ID>.yaml" \
  --saturn "$saturn_dir/config.yaml" \
  --mihomo "/Applications/土星通信.app/Contents/MacOS/mihomo" \
  --geo-dir "$flclash_dir" \
  --output "$fusion_dir/TAGSS与土星通信-待验证.yaml" \
  --replace
```

脚本使用 Ruby 2.6 或更新版本的标准库。每次从两份来源重建，所以源端已删的节点也会从新文件消失。它保留节点的完整字段，按当前土星服务器域名重算 Fake-IP 排除列表，并保留最新 TAGSS 原有排除项。输入和上一次输出在校验失败时仍可使用。输出权限为 `0600`，避免把含凭据的 YAML 加入 Git 或发到聊天。

检测到 TAGSS 关键组改名、兜底默认变化、端口冲突或节点格式无效时，先核对新版原订阅，再调整生成逻辑。生成成功证明 Mihomo 可解析配置，节点凭据和实际连通性还需要测试。

在 FlClash 把生成文件导入为单独的文件配置，保留当前版本用于回退。旧文件配置的手动选择可能按配置保存。切到新配置后，核对土星选中的节点和自己改过的策略组，再用 YouTube 或 Hugging Face 的小请求确认出口。日常继续只运行 FlClash。仅在后续土星需要同步时打开官方 App。

## 保留的策略

- 原订阅自带 Google 专用组时沿用它。新订阅缺少该组时，从「海外AI」及本技能已有的 Google 和自定义规则资产恢复。
- YouTube、Telegram、Hugging Face、国外媒体、Netflix 和 Disney+ 走土星。YouTube 广告过滤保持优先。
- TAGSS 仍是「漏网之鱼」的默认选项。土星作为第二选项，其他显式列出选项的选择组也可手选土星。APP 内手动选路可能影响跟随该组选项的其他分类。
- `127.0.0.1:17891` 仍是土星专用下载入口。正式切换后可在 FlClash 的连接记录确认实际出站。
