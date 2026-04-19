# 小红书爆款内容分析器 - 设计文档

## 1. 项目概述

### 目标
每天自动获取小红书上的爆款内容，分析后生成中文技术博客或热点话题总结，输出为 HTML 格式，便于分享和后续在小红书发帖。

### 核心功能
1. **技术博客生成** - 搜索指定关键词的爆款笔记，生成中文技术博客 HTML
2. **热点追踪** - 获取平台热门内容，生成带情感分析和热搜原因的 HTML
3. **后台管理** - 展示历史生成内容、管理关键词、触发生成

---

## 2. 技术架构

### 技术栈
| 层 | 技术 |
|---|------|
| 前端 | React 18 + Vite + React Router + shadcn/ui |
| 后端 | Python FastAPI |
| 数据存储 | JSON 文件 |
| 数据采集 | xiaohongshu-cli |
| 定时任务 | APScheduler |
| AI 分析 | OpenAI API（用于内容摘要生成） |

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
│   └── records.json
├── backend/
│   ├── main.py
│   ├── routers/
│   │   ├── tech_blog.py
│   │   ├── hot_topics.py
│   │   └── keywords.py
│   ├── services/
│   │   ├── collector.py      # xiaohongshu-cli 集成
│   │   ├── analyzer.py       # 内容分析
│   │   ├── generator.py       # HTML 生成
│   │   └── scheduler.py      # 定时任务
│   └── models/
│       └── schemas.py
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   ├── components/
│   │   └── hooks/
│   └── package.json
└── docs/
    └── specs/
```

---

## 3. 功能详情

### 3.1 技术博客生成

**触发方式：**
- 手动触发：通过后台管理界面
- 定时生成：每天 22:00 自动执行

**分析维度：**
- 标题
- 点赞/收藏/评论数
- 内容摘要
- 发布时间
- 话题标签

**输出：**
- HTML 文件，保存至 `output/tech-blog/YYYY-MM-DD.html`
- 记录保存至 `data/records.json`

### 3.2 热点话题生成

**触发方式：**
- 手动触发：通过后台管理界面
- 定时生成：每天 22:00 自动执行

**分析维度：**
- 标题
- 热度（点赞/收藏/评论）
- 内容摘要
- 发布时间
- 话题标签
- 评论区情感分析
- 热搜原因

**输出：**
- HTML 文件，保存至 `output/hot-topics/YYYY-MM-DD.html`
- 记录保存至 `data/records.json`

### 3.3 后台管理

**页面结构：**
1. **侧边栏** - 导航到各功能模块
2. **技术博客列表** - 查看历史生成的技术博客
3. **热点话题列表** - 查看历史生成的热点内容
4. **内容详情页** - 展示 HTML 内容 + 参考来源列表
5. **关键词管理** - 增删改关键词

**预留扩展：**
- 当前为本地使用
- 设计预留多用户认证接口

---

## 4. API 设计

```
GET    /api/tech-blog              # 获取技术博客列表
GET    /api/tech-blog/:id          # 获取技术博客详情
POST   /api/tech-blog/generate     # 手动触发技术博客生成
GET    /api/hot-topics             # 获取热点话题列表
GET    /api/hot-topics/:id         # 获取热点话题详情
POST   /api/hot-topics/generate    # 手动触发热点生成
GET    /api/keywords               # 获取关键词列表
POST   /api/keywords               # 添加关键词
PUT    /api/keywords/:id           # 更新关键词
DELETE /api/keywords/:id           # 删除关键词
```

---

## 5. 数据模型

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

---

## 6. 前端页面

### 页面列表
| 路径 | 页面 |
|------|------|
| `/` | 首页/仪表盘 |
| `/tech-blog` | 技术博客列表 |
| `/tech-blog/:id` | 技术博客详情 + 参考来源 |
| `/hot-topics` | 热点话题列表 |
| `/hot-topics/:id` | 热点话题详情 + 参考来源 |
| `/keywords` | 关键词管理 |

### UI 组件
- **shadcn/ui** - 基于 Radix primitives + Tailwind CSS
- 组件：Button, Card, Dialog, Table, Sidebar, Input 等

---

## 7. 实施计划

### Phase 1 - 后端基础
- [ ] 项目初始化，目录结构
- [ ] JSON 数据存储层
- [ ] xiaohongshu-cli 集成
- [ ] 基础 API 路由

### Phase 2 - 内容生成
- [ ] 内容分析服务
- [ ] HTML 生成服务
- [ ] 定时任务集成

### Phase 3 - 前端
- [ ] React + Vite 项目初始化
- [ ] shadcn/ui 配置
- [ ] 页面路由
- [ ] API 集成

### Phase 4 - 完整功能
- [ ] 关键词管理页面
- [ ] 内容列表 + 详情页
- [ ] 手动触发生成

---

## 8. 后续扩展

- [ ] 多用户认证
- [ ] 部署到云服务器/域名
- [ ] 小红书发帖功能集成
