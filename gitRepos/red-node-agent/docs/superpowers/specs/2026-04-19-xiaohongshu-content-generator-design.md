# 小红书爆款内容分析器 - Agent 架构设计文档

## 1. 项目概述

### 目标
打造一个 Agent 架构的内容分析助手，每天自动获取小红书上的爆款内容，分析后生成中文技术博客或热点话题总结，输出为 HTML 格式，便于分享和后续在小红书发帖。

### 核心定位
**规划型 Agent** - 用户描述需求，Agent 制定计划，用户确认后执行。支持迭代优化，记忆用户偏好。

### 核心能力
1. **内容风格自适应** - Agent 学习用户偏好，生成更符合风格的内容
2. **智能平台适配** - 当前专注小红书，未来可扩展多平台
3. **记忆用户偏好** - 持久化 memory，持续优化输出质量
4. **迭代优化** - 用户反馈 → Agent 理解 → 重新生成
5. **趋势预测** - 基于数据分析趋势走向

---

## 2. 技术架构

### 技术栈
| 层 | 技术 |
|---|------|
| 前端 | React 18 + Vite + React Router + shadcn/ui |
| 后端 | Python FastAPI |
| Agent 框架 | LangChain / LangGraph / 自研 |
| 数据存储 | JSON 文件 |
| 数据采集 | xiaohongshu-cli |
| 定时任务 | APScheduler |
| AI 分析 | OpenAI API |
| Memory | JSON 文件持久化 |

### 目录结构
```
project/
├── output/
│   ├── tech-blog/
│   │   └── 2026-04-19.html
│   └── hot-topics/
│       └── 2026-04-19.html
├── data/
│   ├── keywords.json
│   ├── records.json
│   └── memory/
│       └── user_preferences.json
├── backend/
│   ├── main.py
│   ├── agent/
│   │   ├── core.py           # Agent 核心
│   │   ├── planning.py       # 规划器
│   │   ├── memory.py          # 记忆模块
│   │   └── tools/             # 工具集
│   │       ├── search.py      # 小红书搜索
│   │       ├── analyzer.py    # 内容分析
│   │       └── generator.py   # HTML 生成
│   ├── routers/
│   │   ├── chat.py            # 对话接口
│   │   ├── tech_blog.py
│   │   ├── hot_topics.py
│   │   └── keywords.py
│   └── models/
│       └── schemas.py
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   │   ├── Chat.tsx       # 首页对话页面
│   │   │   ├── TechBlogList.tsx
│   │   │   ├── HotTopicsList.tsx
│   │   │   └── Keywords.tsx
│   │   ├── components/
│   │   │   ├── Sidebar.tsx
│   │   │   ├── ChatMessage.tsx
│   │   │   └── PlanPreview.tsx
│   │   └── hooks/
│   └── package.json
└── docs/
    └── specs/
```

---

## 3. Agent 架构

### 3.1 核心组件

```
┌─────────────────────────────────────────────────────────────┐
│                        Agent Core                            │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │ Planning │  │  Memory  │  │  Tools   │  │   LLM    │   │
│  │  规划器   │  │  记忆模块  │  │  工具集   │  │  大模型   │   │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘   │
│       │             │             │              │         │
│       └─────────────┴─────────────┴──────────────┘         │
│                         │                                    │
└─────────────────────────┼────────────────────────────────────┘
                          │
            ┌─────────────┼─────────────┐
            │             │             │
       Searcher      Analyzer      Generator
       (搜索)         (分析)         (生成)
```

### 3.2 规划型 Agent 流程

```
用户输入: "帮我分析最近的 AI Agent 技术趋势"

     ┌────────────────────────────────────────┐
     │          Agent 理解用户意图             │
     └────────────────┬─────────────────────┘
                      │
     ┌────────────────▼─────────────────────┐
     │          Agent 制定执行计划            │
     │                                        │
     │  1. 搜索小红书 "AI Agent" 相关内容     │
     │  2. 获取 Top 20 爆款笔记              │
     │  3. 分析内容趋势和共性                 │
     │  4. 生成技术博客 HTML                 │
     │  5. 保存结果，返回链接                 │
     └────────────────┬─────────────────────┘
                      │
     ┌────────────────▼─────────────────────┐
     │       用户确认 / 修改 / 拒绝           │
     └────────────────┬─────────────────────┘
                      │
     ┌────────────────▼─────────────────────┐
     │          Agent 执行计划               │
     │     (可中途汇报进度/请求反馈)          │
     └────────────────┬─────────────────────┘
                      │
     ┌────────────────▼─────────────────────┐
     │          返回结果 / 请求确认           │
     │                                        │
     │  "技术博客已生成，共分析了 20 篇爆款    │
     │   笔记，主题涵盖 xxx，请查看..."       │
     └────────────────────────────────────────┘
```

### 3.3 记忆模块

**Memory 存储内容：**
```json
{
  "user_preferences": {
    "writing_style": "技术详细、案例丰富",
    "preferred_length": "2000-3000字",
    "topics_of_interest": ["AI Agent", "LLM", "RAG"],
    "feedback_history": [
      { "date": "2026-04-19", "content_id": "1", "feedback": "太泛了，需要更多技术细节" }
    ]
  },
  "session_history": [
    { "role": "user", "content": "..." },
    { "role": "assistant", "content": "..." }
  ]
}
```

---

## 4. 前端交互设计

### 4.1 页面结构

| 路径 | 页面 | 说明 |
|------|------|------|
| `/` | Chat 首页 | Agent 对话入口，用户描述需求 |
| `/dashboard` | 管理后台 | 侧边栏 + 内容列表 + 详情查看 |
| `/tech-blog` | 技术博客列表 | 历史技术博客 |
| `/tech-blog/:id` | 技术博客详情 | HTML 内容 + 参考来源 |
| `/hot-topics` | 热点话题列表 | 历史热点追踪 |
| `/hot-topics/:id` | 热点话题详情 | HTML 内容 + 参考来源 |
| `/keywords` | 关键词管理 | 增删改关键词 |

### 4.2 Chat 首页交互

```
┌─────────────────────────────────────────────────────┐
│  🏠  Logo                    [管理后台] [关键词]    │
├─────────────────────────────────────────────────────┤
│                                                      │
│  ┌─────────────────────────────────────────────────┐ │
│  │            Agent 助手                           │ │
│  │                                                  │ │
│  │  你好！我是小红书内容分析助手。                    │ │
│  │  告诉我你想做什么：                               │ │
│  │  • 搜索并分析特定话题的爆款内容                   │ │
│  │  • 生成技术博客                                 │ │
│  │  • 追踪热点话题                                 │ │
│  │  • 管理关键词                                   │ │
│  │                                                  │ │
│  └─────────────────────────────────────────────────┘ │
│                                                      │
│  ┌─────────────────────────────────────────────────┐ │
│  │ 输入消息...                              [发送] │ │
│  └─────────────────────────────────────────────────┘ │
│                                                      │
│  示例问题：                                          │
│  "帮我分析最近的 AI Agent 技术趋势"                   │
│  "搜索小红书上关于 RAG 的热门内容"                    │
│  "生成一篇关于 LLM 的技术博客"                       │
│                                                      │
└─────────────────────────────────────────────────────┘
```

### 4.3 计划预览交互

```
用户: "帮我分析 AI Agent 的最新趋势"

Agent 返回:
┌─────────────────────────────────────────────────────┐
│  📋 执行计划                          [确认执行]   │
│                            [修改计划] [取消]       │
├─────────────────────────────────────────────────────┤
│  1. 搜索小红书 "AI Agent" 相关内容                  │
│  2. 获取 Top 20 爆款笔记                           │
│  3. 分析内容趋势、技术栈、热门话题                   │
│  4. 生成分析报告 HTML                              │
│  5. 保存到 hot-topics/                            │
├─────────────────────────────────────────────────────┤
│  💡 Agent 备注:                                    │
│  根据你的偏好，我会生成一份详细的技术分析报告，        │
│  包含代码示例和实践建议。                           │
└─────────────────────────────────────────────────────┘
```

---

## 5. 后端 API 设计

### 5.1 对话接口
```
POST   /api/chat                    # 发送消息给 Agent
GET    /api/chat/history            # 获取对话历史
DELETE /api/chat/history            # 清除对话历史
```

### 5.2 内容接口
```
GET    /api/tech-blog               # 获取技术博客列表
GET    /api/tech-blog/:id           # 获取技术博客详情
POST   /api/tech-blog/generate      # 触发技术博客生成
GET    /api/hot-topics              # 获取热点话题列表
GET    /api/hot-topics/:id          # 获取热点话题详情
POST   /api/hot-topics/generate     # 触发热点话题生成
```

### 5.3 配置接口
```
GET    /api/keywords                # 获取关键词列表
POST   /api/keywords                # 添加关键词
PUT    /api/keywords/:id            # 更新关键词
DELETE /api/keywords/:id            # 删除关键词
GET    /api/memory/preferences      # 获取用户偏好
PUT    /api/memory/preferences      # 更新用户偏好
```

---

## 6. 数据模型

### keywords.json
```json
{
  "keywords": [
    { "id": "1", "word": "agent", "type": "tech-blog", "created_at": "2026-04-19T10:00:00Z" },
    { "id": "2", "word": "LLM", "type": "tech-blog", "created_at": "2026-04-19T10:00:00Z" }
  ]
}
```

### records.json
```json
{
  "records": [
    {
      "id": "1",
      "type": "tech-blog",
      "date": "2026-04-19",
      "keyword_id": "1",
      "keyword_word": "agent",
      "sources": [
        { "title": "..." , "url": "...", "likes": 1000 }
      ],
      "file_path": "output/tech-blog/2026-04-19.html",
      "created_at": "2026-04-19T22:00:00Z"
    }
  ]
}
```

### memory/user_preferences.json
```json
{
  "writing_style": "技术详细、案例丰富",
  "preferred_length": "2000-3000字",
  "topics_of_interest": ["AI Agent", "LLM", "RAG"],
  "feedback_history": []
}
```

---

## 7. 工具集设计

### 7.1 工具列表

| 工具 | 说明 |
|------|------|
| `xiaohongshu_search` | 小红书搜索 |
| `html_generator` | HTML 生成 |
| `llm_analyzer` | LLM 内容分析 |

### 7.2 未来扩展工具

| 工具 | 说明 |
|------|------|
| `weibo_search` | 微博搜索 |
| `zhihu_search` | 知乎搜索 |
| `xiaohongshu_poster` | 小红书发帖 |

### 7.3 平台配置

| 平台 | 状态 | API |
|------|------|-----|
| 小红书 | 已支持 | xiaohongshu-cli |
| 微博 | 待扩展 | - |
| 知乎 | 待扩展 | - |

---

## 7B. Skill 系统设计

### 7B.1 核心理念

Skill 系统让 Agent 可以通过声明式的方式扩展功能。每个 Skill 自己声明何时被触发，Agent 根据用户意图自动匹配合适的 Skill。

### 7B.2 Skill 结构

| 字段 | 说明 |
|------|------|
| `name` | Skill 唯一标识，如 "html_style_creator" |
| `description` | Skill 功能描述 |
| `triggers` | 触发词列表，如 ["创建 HTML", "生成页面", "科技感"] |
| `execute` | 执行函数 |
| `parameters` | 参数定义 |

### 7B.3 Skill 注册与匹配

- SkillRegistry 维护所有已注册的 Skills
- Agent 处理用户输入时，根据 triggers 匹配最合适的 Skill
- 匹配成功则执行该 Skill，否则走默认 Agent 流程

### 7B.4 内置 Skill

#### HTML Style Creator Skill

支持创建不同风格的 HTML 页面：

| 风格 | 说明 |
|------|------|
| 科技感 | 深色主题，适合技术博客 |
| 简约风 | 简洁清晰，适合日常分享 |
| 活泼风 | 明快色彩，适合热点内容 |

### 7B.5 未来可扩展的 Skill

| Skill | 描述 | 触发词 |
|-------|------|--------|
| `trend_analyzer` | 趋势分析 | "分析趋势", "预测" |
| `content_generator` | 内容生成 | "生成内容", "写文章" |
| `platform_adapter` | 平台适配 | "适配微博", "发布到" |
| `sentiment_analyzer` | 情感分析 | "情感分析", "评论区" |
| `keyword_extractor` | 关键词提取 | "提取关键词" |

### 7B.6 Skill 存储

```json
// data/skills.json
{
  "enabled_skills": ["html_style_creator", "trend_analyzer"],
  "custom_styles": {
    "我的风格": { "primary_color": "#xxx", "secondary_color": "#xxx" }
  }
}
```

---

## 8. 实施计划

### Phase 1 - 项目基础
- [ ] 项目初始化，目录结构
- [ ] JSON 数据存储层
- [ ] Memory 模块基础

### Phase 2 - Agent 核心
- [ ] Agent 核心架构
- [ ] 规划器实现
- [ ] 工具集（搜索、分析、生成）
- [ ] 对话接口

### Phase 3 - 前端
- [ ] React + Vite 项目初始化
- [ ] shadcn/ui 配置
- [ ] Chat 首页
- [ ] 管理后台

### Phase 4 - 完整功能
- [ ] 计划预览 + 确认流程
- [ ] 关键词管理
- [ ] 内容列表 + 详情页
- [ ] 定时任务集成

---

## 9. 后续扩展

- [ ] 多平台支持（微博、知乎等）
- [ ] 多用户认证
- [ ] 部署到云服务器/域名
- [ ] 小红书发帖功能集成
