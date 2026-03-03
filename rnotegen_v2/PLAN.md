# rnotegen_v2 改进计划

## 背景

当前系统已可正常运行（基础生成 + 评审循环），但面向"多领域起号"目标，以下几个方向需要迭代改进。

---

## 🔵 进行中 / 待开发

---

## 1. 素材输入增强（materials 太弱）`[PLAN]`

**现状**：`materials` 参数仅接受关键词字符串，经过 `_analyze_materials` 后能提取的信息非常有限。

**建议**：
- 支持传入真实文章片段、竞品爆款帖子内容、行业数据等
- 丰富 `Material` dataclass，增加 `url`、`publish_date`、`engagement_score` 字段
- 在 `main.py` CLI 中支持从文件读取素材

```python
@dataclass
class Material:
    title: str
    content: str          # 建议改为完整段落，而非关键词
    source: str
    type: str             # "article" | "post" | "data" | "keyword"
    url: str = ""
    publish_date: str = ""
    reliability_score: float = 0.0
    engagement_score: float = 0.0  # 新增：竞品爆款参考
```

---

## 2. 多平台支持（platform 参数缺失）`[DOING]`

**现状**：`_generate_article` 的 prompt 硬编码了小红书规范（"适合小红书平台的阅读习惯"）。

**建议**：
- `generate_content()` 增加 `platform: str = "xiaohongshu"` 参数
- 不同平台对应独立 prompt 模板（字数、风格、标签规范各不同）

| 平台 | 字数 | 风格 | 标签 |
|---|---|---|---|
| 小红书 | 800-2000 | 治愈/种草/干货 | 话题标签 # |
| 微博 | 140-500 | 简短有力/争议性 | 话题标签 # |
| 公众号 | 2000-5000 | 深度长文 | 无标签 |
| 抖音文案 | 100-300 | 口语化/节奏感 | @ 话题 |

```python
async def generate_content(
    self,
    theme: str,
    platform: str = "xiaohongshu",   # 新增
    ...
)
```

---

## 4. content_type 参数实际落地 `[PLAN]`

**现状**：`generate_content()` 接收 `content_type` 参数（如 `"article"`），但该参数在 `_generate_article` 的 prompt 中完全未使用，相当于死参数。

**建议**：在 `_generate_article` 中根据 `content_type` 选择不同的文章结构模板：

| content_type | 结构模板 |
|---|---|
| `tutorial` | 问题→步骤1→步骤2→步骤3→总结 |
| `review` | 开箱→优点→缺点→适合人群→推荐指数 |
| `story` | 情绪钩子→故事展开→共鸣升华→互动提问 |
| `listicle` | 标题+N个要点列表 |
| `article` | 观点→论证→结论（当前默认） |

---

## 5. 热点/时间感知参数 `[PLAN]`

**现状**：生成的内容与当前时间节点无关，缺乏"时效性"。

**建议**：增加 `trending_context: str = None` 参数，用于注入当前热点或节日背景：

```python
await writer.generate_content(
    theme="春节穿搭",
    trending_context="2025年春节，流行新中式风格，大家都在搜'新中式过年穿搭'",
)
```

---

## 6. 内容持久化（生成结果未保存）`[PLAN]`

**现状**：v2 删除了 v1 的 `_save_output()` 方法，成功生成的内容只打印不保存，重跑会丢失历史记录。

**建议**：
- 在 `synchronizer.py` 生成成功后，将 Article 保存为 JSON/Markdown 到 `outputs/` 目录
- 文件名格式：`{timestamp}_{theme[:20]}.json`
- 同时记录 score、iteration 次数等元信息

```python
# 建议目录结构
outputs/
    2025-02-27_1430_极简主义生活方式.json
    2025-02-27_1510_健身入门.json
```

---

## 🟢 已完成

---

## 3. 多账号人设支持 `[DONE]`

**实现方案**：`--author` 参数 + `config/authors/` 目录，每个 YAML 文件对应一个账号人设，通过 `_deep_merge` 覆盖 `writer_config.yaml` 中的 `writer` 字段。

**已完成内容**：
- `ConfigLoader.load_writer_config(author=)` + `_deep_merge()` + `list_authors()`
- CLI：`--author`、`--list-authors`
- 内置人设：`default`、`fitness`、`fashion`、`finance`、`career`、`anticonsumer`、`ai_observer`、`history_lens`

```powershell
python main.py generate --theme "增肌饮食计划" --author fitness
python main.py --list-authors
```

---

## 7. 真实发布接入 `[DONE]`

**实现方案**：xhs-toolkit 作为 git submodule，通过 Selenium 浏览器自动化发帖，`publisher/rednote.py` 通过 MCP HTTP 调用 xhs-toolkit server（`localhost:8000`）。

**已完成内容**：
- `publisher/rednote.py` 真实调用 xhs-toolkit MCP server
- xhs-toolkit 集成：Cookie 登录、图文上传、标题/内容填写、发布按钮点击
- `--publish` 参数触发发布流程，未指定时仅生成不发布

---

## 8. 推荐作者矩阵（基于 LLM 知识优势）`[DONE]`

**实现方案**：创建4个适合 LLM 独立创作（不依赖实时数据）的作者人设 YAML。

| 文件 | 名称 | 定位 |
|---|---|---|
| `career.yaml` | 职场显微镜 | 用结构性视角解剖职场现象，不写鸡汤 |
| `anticonsumer.yaml` | 消费行为研究所 | 行为经济学拆解消费陷阱，在种草平台反种草 |
| `ai_observer.yaml` | AI祛魅研究员 | 给普通人讲清楚 AI 真正在改变什么 |
| `history_lens.yaml` | 历史显微镜 | 用历史案例解读当下现象，跨时代类比 |

**暂不建议类目**：体育评论（依赖实时数据）、娱乐八卦（风险高）、美妆测评（需真实体验）、投资理财（合规风险）

---

## 优先级排序

| 优先级 | 任务 | 状态 | 难度 | 价值 |
|:---:|---|:---:|:---:|:---:|
| P0 | 多账号人设（#3） | `DONE` | 中 | 高 |
| P0 | 推荐作者矩阵 yaml（#8） | `DONE` | 低 | 高 |
| P0 | 真实发布接入（#7） | `DONE` | 高 | 高 |
| P0 | 多平台支持（#2） | `DOING` | 中 | 中 |
| P1 | 内容持久化（#6） | `PLAN` | 低 | 高 |
| P1 | content_type 落地（#4） | `PLAN` | 低 | 中 |
| P2 | 热点感知（#5） | `PLAN` | 低 | 中 |
| P3 | 素材输入增强（#1） | `PLAN` | 高 | 高 |
