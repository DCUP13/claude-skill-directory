# report-data.json 结构说明

`scripts/build-report.js` 读取这个文件生成 HTML 报告。字段可以逐步填写，缺失的部分在报告里显示为"待完成"。完整示例见 `assets/sample-report-data.json`。

正文类字段（`body`、`logic` 等）支持换行：空一行分段，单个换行就是换行。写 `〔待确认：说明〕` 会在报告里高亮成黄色，正式版不得残留。

```jsonc
{
  "meta": {
    "client": "案主姓名",
    "date": "2026-11-12",
    "version": "草稿",            // 正式版写 "V1"
    "status": "进行中",           // 正式版写 "已确认"
    "consultant": "咨询师署名（可选）",
    "theme": "ink"                // 可选：ink（墨金，默认）/ dawn（暖晨）/ forest（青竹）
  },

  "motto": "一句话核心箴言",

  // 第一步
  "basic": {
    "identity": { "positioning": "人设定位", "slogan": "IP Slogan", "business": "业务/领域", "style": "沟通风格" },
    "audience": { "crowd": "核心人群", "pain": "客户痛点", "spending": "赚钱能力", "decision": "决策关键点" },
    "product":  { "advantage": "核心优势", "offerings": "产品/服务" },
    "tags": ["标签1", "标签2", "标签3"]
  },

  // 第二步：固定 3 条，依次为金银铜
  "reasons": [
    { "title": "提炼词", "logic": "底层逻辑" }
  ],

  // 第三步
  "stories": {
    "highlight": [ /* Story */ ],
    "lowlight":  [ /* Story */ ],
    "intimate":  [ /* Story */ ],
    "intimateSkipped": false        // 本人选择不分享亲密故事时设为 true
  },
  // Story 结构：
  // {
  //   "tag": "浴火重生",                      // 四字小标题
  //   "title": "具体事件标题",
  //   "body": "400-500 字正文",
  //   "quote": "金句",
  //   "quoteSource": "原话" | "编辑提炼",
  //   "curve": [ { "label": "节点简述", "score": -4 } ]   // 案主自评 -5~+5，3~6 个节点
  // }

  "weapons": {
    "views":  [ { "topic": "教育", "view": "反认知观点" } ],
    "quotes": [ "金句1", "金句2", "金句3" ]
  },

  // 第四步
  "mainStory": {
    "title": "20 字内标题",
    "role": "叙事角色（可选，展示在标题下）",
    "sections": [
      { "name": "背景铺垫", "body": "…" },
      { "name": "目标阻碍与挫败", "body": "…" },
      { "name": "高潮转折", "body": "…" },
      { "name": "经验王牌与升华", "body": "…" }
    ],
    "quotes": [ { "text": "金句", "scene": "适用场景说明" } ]
  },
  "moments": [
    {
      "type": "钩子篇",                     // 钩子篇 / 转折篇 / 王牌篇
      "body": "朋友圈正文，句句空行，禁止 **",
      "interaction": "互动引导",
      "imageZh": "中文配图描述",
      "imagePrompt": "English AI image prompt"
    }
  ],

  // 第五步
  "future": {
    "jinxishan": { "jin": ["能赚钱的"], "xi": ["喜欢的"], "shan": ["擅长的"], "intersection": "生存土壤一句话" },
    "sanquan":   { "responsibility": ["…"], "talent": ["…"], "dream": ["…"], "intersection": "核心源动力一句话" },
    "from": "原定位（红海）",
    "to": "升维定位（蓝海）",
    "socialValue": "社会价值",
    "vision": "愿景",
    "mission": "使命",
    "values": ["价值观1", "价值观2"],
    "grid": {
      "center": "三年核心目标",
      "cells": [ { "area": "事业", "text": "…" } ]   // 8 格：事业 财富 家庭 健康 学习 关系 社会贡献 自我体验
    },
    "endgame": "终局画面 / 生活博物馆"
  },

  // 第六步
  "diagnosis": {
    "money":   { "level": "L1" | "L2" | "L3", "verdict": "判词" },
    "form":    { "type": "产品型" | "服务型" | "文化型", "verdict": "判词" },
    "culture": { "type": "正向" | "摇摆" | "负向", "risk": "风险提示" },
    "order":   { "current": "当前优势层级", "gap": "需补齐的序位" },
    "prescription": {
      "mindset": "思维破局",
      "mechanism": "机制破局",
      "path": [
        { "step": "修身 / 借场", "text": "…" },
        { "step": "借力 / 落位", "text": "…" },
        { "step": "成事 / 共创", "text": "…" }
      ]
    }
  },

  "ecosystem": { "name": "生态名称", "text": "可选建议正文" },   // 可选，无则不显示

  "closing": "结语寄语"
}
```
