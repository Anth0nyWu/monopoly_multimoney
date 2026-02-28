# rnotegen_v2 改进计划

## 背景

当前系统已可正常运行（基础生成 + 评审循环），但面向"多领域起号"目标，以下几个方向需要迭代改进。

---

## 1. 素材输入增强（materials 太弱）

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

## 2. 多平台支持（platform 参数缺失）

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

## 3. 多账号人设支持（persona_config 缺失）

**现状**：Writer persona 全局只有一个（`writer_config.yaml` 中的 `知识探索者`），无法支持多个不同领域、不同风格的账号。

**建议**：
- `generate_content()` 增加 `persona_config: dict = None` 参数
- 若传入则覆盖全局 YAML 中的 persona，允许每次调用时切换人设
- 每个"号"维护一个独立的 persona YAML 文件

```python
# 调用示例：健身号 vs 穿搭号
await writer.generate_content(
    theme="增肌饮食",
    persona_config={
        "name": "健身营养师小王",
        "persona": "专注健身和运动营养的分享者",
        "stance": {
            "core_values": ["科学训练", "均衡饮食"],
            "writing_style": ["数据支撑", "亲测分享"],
            "expertise_areas": ["增肌", "减脂", "运动营养"]
        }
    }
)
```

---

## 4. content_type 参数实际落地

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

## 5. 热点/时间感知参数

**现状**：生成的内容与当前时间节点无关，缺乏"时效性"。

**建议**：增加 `trending_context: str = None` 参数，用于注入当前热点或节日背景：

```python
await writer.generate_content(
    theme="春节穿搭",
    trending_context="2025年春节，流行新中式风格，大家都在搜'新中式过年穿搭'",
)
```

---

## 6. 内容持久化（生成结果未保存）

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

## 7. 真实发布接入（publisher 待实现）

**现状**：`publisher/rednote.py` 的 `_publish_to_api()` 是 mock，`draft_mode=True` 直接返回，无任何实际 API 调用。

**建议**：
- 调研小红书开放平台 / 第三方发布 API
- 实现真实的图文发布接口
- 支持封面图自动生成或从素材库选取

---

## 优先级排序

| 优先级 | 任务 | 难度 | 价值 |
|:---:|---|:---:|:---:|
| P0 | 内容持久化（#6） | 低 | 高 |
| P1 | 多账号人设（#3） | 中 | 高 |
| P1 | content_type 落地（#4） | 低 | 中 |
| P2 | 多平台支持（#2） | 中 | 中 |
| P2 | 热点感知（#5） | 低 | 中 |
| P3 | 素材输入增强（#1） | 高 | 高 |
| P3 | 真实发布接入（#7） | 高 | 高 |
