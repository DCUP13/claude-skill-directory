---
title: Volar 3.0 破坏性变更
impact: HIGH
impactDescription: 修复 Volar/vue-language-server 升级后的编辑器集成
type: capability
tags: volar, vue-language-server, neovim, vscode, ide, ts_ls, vtsls
---

# Volar 3.0 破坏性变更

**影响：高** - 修复 Volar/vue-language-server 升级后的编辑器集成

Volar 3.0（vue-language-server 3.x）引入了语言服务器协议的破坏性变更。为 Volar 2.x 配置的编辑器会中断，出现类似 "vue_ls doesn't work with ts_ls.. it expects vtsls" 的错误。

## 症状

- `vue_ls doesn't work with ts_ls`
- TypeScript 功能在 Vue 文件中停止工作
- 无自动完成、类型提示或错误高亮
- 编辑器显示 "Language server initialization failed"

## 按编辑器修复

### VSCode

更新 "Vue - Official" 扩展到最新版本。它会自动管理语言服务器。

### NeoVim (nvim-lspconfig)

**选项 1：使用 vtsls 而不是 ts_ls**
```lua
-- 将 ts_ls/tsserver 替换为 vtsls
require('lspconfig').vtsls.setup({})
require('lspconfig').volar.setup({})
```

**选项 2：降级 vue-language-server**
```bash
npm install -g @vue/language-server@2.1.10
```

### JetBrains IDEs

更新到最新 Vue 插件。如果问题持续，禁用并重新启用 Vue 插件。

## 3.0 中的变更

| 功能 | Volar 2.x | Volar 3.0 |
|---------|-----------|-----------|
| TypeScript 集成 | ts_ls/tsserver | 推荐 vtsls（NeoVim） |
| 混合模式 | 可选 | 默认 |

## 变通方案：停留在 2.x

如果无法升级：
```bash
npm install -g @vue/language-server@^2.0.0
```

在项目的 package.json 中固定版本以防止意外升级。

## 参考

- [vuejs/language-tools#5598](https://github.com/vuejs/language-tools/issues/5598)
- [NeoVim Vue Setup Guide](https://dev.to/danwalsh/solved-vue-3-typescript-inlay-hint-support-in-neovim-53ej)
