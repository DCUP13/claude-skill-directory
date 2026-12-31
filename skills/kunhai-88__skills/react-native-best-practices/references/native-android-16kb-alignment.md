---
title: Android 16KB 页面对齐
impact: HIGH
tags: native, android, 16kb, alignment
---

## Android 16KB 页面对齐

Android 15+ 要求 16KB 页面对齐。第三方 native 库需兼容，否则在部分设备上崩溃或无法安装。检查 `gradle`、NDK 与依赖的配置，参考官方迁移指南。
