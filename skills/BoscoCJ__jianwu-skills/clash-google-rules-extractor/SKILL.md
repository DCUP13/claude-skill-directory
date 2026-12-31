---
name: clash-google-rules-extractor
description: 从 Clash 备份配置生成「🌐 Google专用」，或用最新 TAGSS（tagxx.vip）订阅配置和土星通信本地节点重建 FlClash 融合 YAML。适用于 Google 专用规则、TAGSS 或土星换节点、续费后同步和更新 FlClash 分流。
metadata:
  short-description: 维护 Google 专用分组与 TAGSS、土星通信融合配置
---

# Clash Google Rules Extractor

## TAGSS 与土星通信融合

用户要融合两家节点，或在任一家更新后维护融合 YAML 时，按 [FlClash 融合配置维护](references/flclash-fusion.md) 采集两个最新本地来源，运行 `scripts/refresh_flclash.rb`。每次从选定的原订阅 YAML 重建，保留 TAGSS 规则、Google 专用组和既定土星分流。此次提供的新 TAGSS URL 或新 YAML 优先。若本地有多个来源，按配置 ID 确认本次新 URL 对应的文件。无法唯一对应时先确认来源。

把生成文件留在本机。FlClash 导入的文件配置与外部 YAML 是独立副本。用户请求更新输入或生成 YAML 时，保持当前启用的 FlClash 配置和 macOS 系统代理。

## Google 规则提取

只处理 Google 分流时，继续使用下面的原流程和规则资产。

## Usage

```
/clash-google-rules-extractor <backup_file> [output_file]
```

### Arguments

- `backup_file`: Path to the Clash backup YAML file (e.g., `D:\Data\clash-backup-20261008.yaml`)
- `output_file`: (Optional) Output path. If not specified, generates `clash-google-YYYYMMDD.yaml` in the same directory

### Examples

```
/clash-google-rules-extractor D:\Data\clash-backup-20261008.yaml
/clash-google-rules-extractor D:\Data\clash-backup-20261008.yaml D:\Data\custom-output.yaml
```

## What this does

1. Reads the input Clash backup file
2. Extracts the "🧲 海外AI" proxy group's node list
3. Creates a new "🌐 Google专用" proxy group with the same nodes
4. Applies all predefined Google-related rules (from `google-rules.yaml`)
5. Outputs a complete configuration file ready to use

## Key Features

- **Fixed Rules**: All Google-related domain rules are predefined and consistent
- **Auto Node Sync**: Automatically uses the latest node list from "海外AI" group
- **Minimal Changes**: Original configuration structure preserved, only Google rules extracted
- **Idempotent**: Safe to run multiple times on the same backup

## Configuration

Rules are defined in two separate files:

- **`google-rules.yaml`**: Google-related domain rules (AI products, APIs, etc.)
- **`custom-rules.yaml`**: Custom rules (local direct connections, ad blocking, domestic services, etc.)

To add or modify rules, edit the corresponding YAML file.

## Notes

- The "🌐 Google专用" group is inserted right after "🧲 海外AI"
- Original backup file is never modified
- Output file includes:
  - All original configuration from backup
  - New "🌐 Google专用" proxy group and rules
  - All custom rules from `custom-rules.yaml`
- Rule placement:
  1. Custom rules (`custom-rules.yaml`) go at the very top
  2. AI-specific Google rules (`google-rules.yaml` → `rules`) are inserted right after the last original rule targeting "🧲 海外AI"
  3. Generic Google rules (`google-rules.yaml` → `override_rules`: `DOMAIN-KEYWORD,google`, `googleapis.com`, `googleapis.cn`) replace the matching original rule **in place**, only changing the target group. If no match exists, insert before `GEOIP,CN`
  4. Never move the generic rules to the top: they would shadow more specific original rules such as `dl.google.com` (DIRECT), `mtalk.google.com` (谷歌FCM), `google-analytics.com` (广告过滤) and `youtubei.googleapis.com` (国外媒体)
- Skip a custom rule if an identical rule already exists, or if an earlier `DOMAIN-SUFFIX` rule with the same target already covers it
