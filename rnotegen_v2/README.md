# Columnist Agent System v2 📝

一个基于 OpenAI SDK 和 MCP (Model Context Protocol) 的多代理专栏写作系统，专为小红书等社交平台内容创作而设计。

## 🚀 系统特性

### 核心功能
- **多代理架构**: 写手代理 + 评审代理 + 同步控制器
- **智能内容生成**: 基于主题和素材生成高质量内容
- **多作者人设**: `--author` 一键切换不同领域账号风格（健身/穿搭/理财/自定义）
- **多平台适配**: `--platform` 切换目标平台，自动注入平台写作规范和内容要求
- **内容质量评估**: 多维度评分和反馈机制
- **批量处理**: 支持批量生成和发布
- **真实自动发布**: 通过 xhs-toolkit Selenium 自动发帖到小红书
- **MCP工具集成**: 网络搜索和事实核查

### 技术架构
- **Agent Framework**: OpenAI SDK (AsyncOpenAI)
- **工具协议**: MCP (Model Context Protocol) with SSE
- **配置管理**: YAML + 环境变量
- **发布集成**: xhs-toolkit Selenium 浏览器自动化（子模块）

## ⚡ 快速开始（已验证可用流程）

```powershell
# 1. 在独立 PowerShell 窗口后台启动 MCP server（每次使用前运行一次）
$job = Start-Job -ScriptBlock {
    Set-Location D:\monopoly\monopoly_multimoney\rnotegen_v2\xhs-toolkit
    .\venv_xhstool\Scripts\python xhs_toolkit.py server start 2>&1
}
# 等待 server 就绪
Start-Sleep 8; Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue

# 2. 运行发布 pipeline（在 rnotegen_v2 目录）
Set-Location D:\monopoly\monopoly_multimoney\rnotegen_v2
$env:NO_PROXY = "model-service.aihub.intel.com"   # 如用公司内网 API 必须设置
.\venv_rednote\Scripts\python main.py generate --theme "你的主题" --publish
```

> 两个组件使用**不同的虚拟环境**：`rnotegen_v2` → `venv_rednote`，`xhs-toolkit` → `venv_xhstool`。

## 📁 项目结构

```
rnotegen_v2/
├── README.md                  # 项目文档
├── PLAN.md                    # 改进计划
├── requirements.txt           # 依赖包列表
├── main.py                    # 主入口程序
├── synchronizer.py            # 内容同步控制器
├── start_xhs_server.bat       # 一键启动 xhs-toolkit MCP server（Windows）
├── config/                    # 配置文件目录
│   ├── .env                   # 环境变量（不入库）
│   ├── writer_config.yaml     # 写手代理基础配置（+ publisher 配置）
│   ├── reviewer_config.yaml   # 评审代理配置
│   ├── authors/               # 多作者人设目录（每个 YAML 对应一个账号）
│   │   ├── default.yaml       # 默认：知识探索者
│   │   ├── fitness.yaml       # 健身博主：健身营养师小林
│   │   ├── fashion.yaml       # 穿搭博主：穿搭研究所所长
│   │   └── finance.yaml       # 理财博主：理财小白进阶手册
│   └── platforms/             # 平台配置目录（每个 YAML 对应一个发布平台）
│       └── xiaohongshu.yaml   # 小红书：平台写作规范 + 内容要求
├── agents/                    # 代理程序目录
│   ├── writer_agent.py        # 写手代理
│   └── reviewer_agent.py      # 评审代理
├── mcp_server/                # 内容生成 MCP 服务器（可选，网络搜索用）
├── publisher/
│   └── rednote.py             # 小红书发布器（通过 xhs-toolkit MCP 实现）
├── assets/
│   ├── placeholder.jpg        # 发布占位图（需手动生成，见下文）
│   └── generate_placeholder.py
├── utils/
├── venv_rednote/              # rnotegen_v2 独立 venv（不入库）
└── xhs-toolkit/               # git submodule：小红书浏览器自动化发布
    ├── venv_xhstool/          # xhs-toolkit 独立 venv（不入库）
    ├── .env                   # xhs-toolkit 配置（不入库）
    ├── xhs_cookies.json       # 登录 Cookie（不入库）
    └── xhs_toolkit.py
```

## 🛠️ 安装配置

### 1. 环境要求
- Python 3.8+
- OpenAI API 访问权限
- Google Chrome（用于小红书自动发布）
- ChromeDriver（版本须与 Chrome 完全一致）

---

### 2. 安装 rnotegen_v2 依赖
```powershell
cd rnotegen_v2
python -m venv venv_rednote
.\venv_rednote\Scripts\pip install -r requirements.txt
```

### 3. 配置 rnotegen_v2 环境变量
创建 `config/.env`：
```env
# OpenAI API
OPENAI_API_KEY=your_api_key
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4o
OPENAI_TEMPERATURE=0.4

# 发布质量门槛
CONTENT_QUALITY_THRESHOLD=7.0

# 日志
LOG_FILE=logs/columnist_agent_v2.log
```

> 如使用公司代理 API，需在运行命令前设置 `$env:NO_PROXY="your-api-host"`

### 4. 生成占位图
小红书发布必须附图，先用占位图：
```powershell
.\venv_rednote\Scripts\pip install Pillow
.\venv_rednote\Scripts\python assets\generate_placeholder.py
# 生成 assets/placeholder.jpg
```

---

### 5. 配置 xhs-toolkit（小红书自动发布）

xhs-toolkit 作为 git submodule 内嵌在 `xhs-toolkit/` 目录，使用**独立 venv `venv_xhstool`** 和独立进程运行。

#### 5.1 初始化 submodule
```powershell
git submodule update --init
```

#### 5.2 创建 venv 并安装依赖
```powershell
cd xhs-toolkit
python -m venv venv_xhstool
.\venv_xhstool\Scripts\pip install -r requirements.txt webdriver-manager
cd ..
```

#### 5.3 安装 Chrome 和 ChromeDriver
- 同版本下载页面：https://googlechromelabs.github.io/chrome-for-testing/
- 解压 ChromeDriver 到本地目录，记录路径备用

#### 5.4 配置 xhs-toolkit/.env
```env
# Chrome 可执行文件路径
CHROME_PATH=D:\path\to\chrome-win64\chrome.exe

# ChromeDriver 路径（留空则由 webdriver-manager 自动下载匹配版本）
WEBDRIVER_CHROME_DRIVER=D:\path\to\chromedriver.exe

# MCP server 端口
SERVER_HOST=0.0.0.0
SERVER_PORT=8000

# Cookie 文件
COOKIES_FILE=xhs_cookies.json

# 首次登录时用 false（显示浏览器界面），保存 Cookie 后改 true
HEADLESS=false

ENABLE_REMOTE_BROWSER=false
LOG_LEVEL=INFO
LOG_FILE=xhs_toolkit.log
```

验证配置：
```powershell
cd xhs-toolkit
.\venv_xhstool\Scripts\python xhs_toolkit.py status
# 应看到: 🔧 配置状态: ✅ 正常
```

#### 5.5 首次登录获取 Cookie（仅需一次）
```powershell
cd xhs-toolkit
.\venv_xhstool\Scripts\python xhs_toolkit.py cookie save
```

1. Chrome 弹出 → 手动登录小红书创作者中心
2. 确认能正常访问后，回到终端按 **Enter** 保存
3. 验证：`.\venv_xhstool\Scripts\python xhs_toolkit.py status` → `🍪 Cookies状态: ✅`
4. 将 `xhs-toolkit/.env` 中 `HEADLESS=false` 改为 `HEADLESS=true`

#### 5.6 启动 MCP Server

每次使用发布功能前，需先在后台启动 xhs-toolkit MCP server（监听 `http://localhost:8000`）。

**PowerShell（推荐）**：
```powershell
# 后台启动（不阻塞当前窗口）
$job = Start-Job -ScriptBlock {
    Set-Location D:\monopoly\monopoly_multimoney\rnotegen_v2\xhs-toolkit
    .\venv_xhstool\Scripts\python xhs_toolkit.py server start 2>&1
}
Start-Sleep 8
Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue
# 输出 State=Listen 说明 server 已就绪
```

**Windows 批处理**：
```powershell
# 新开一个 cmd 窗口运行（会阻塞该窗口）
.\start_xhs_server.bat
```

> ⚠️ 注意：不能用 `cd xhs-toolkit; .\venv_xhstool\Scripts\python xhs_toolkit.py server start` 直接运行，因为 Python 日志输出到 stderr，PowerShell 会误报 `NativeCommandError`。请使用 `Start-Job` 或 `start_xhs_server.bat`。

## 📖 使用指南

### 命令行接口

#### 查看可用作者人设
```powershell
.\venv_rednote\Scripts\python main.py --list-authors
# 输出:
# 📋 可用作者人设 (config/authors/):
#   --author default
#   --author fashion
#   --author finance
#   --author fitness
```

#### 查看可用平台
```powershell
.\venv_rednote\Scripts\python main.py --list-platforms
# 输出:
# 📋 可用平台配置 (config/platforms/):
#   --platform xiaohongshu
```

#### 生成单篇内容
```powershell
# 默认作者（知识探索者）
.\venv_rednote\Scripts\python main.py generate `
  --theme "人工智能在日常生活中的应用" `
  --requirements "写一篇适合小红书的科普文章，语言轻松有趣" `
  --materials "AI助手" "智能家居" "AI医疗应用"

# 指定健身博主人设
.\venv_rednote\Scripts\python main.py generate `
  --theme "增肌饮食计划" `
  --author fitness

# 指定平台（默认已是 xiaohongshu，此处仅做示例）
.\venv_rednote\Scripts\python main.py generate `
  --theme "增肌饮食计划" `
  --author fitness `
  --platform xiaohongshu

# 指定理财博主人设
.\venv_rednote\Scripts\python main.py generate `
  --theme "年终奖理财方案" `
  --author finance
```

#### 生成并发布（需先启动 MCP server）
```powershell
.\venv_rednote\Scripts\python main.py generate --theme "极简主义生活" --publish

# 用穿搭博主人设发布
.\venv_rednote\Scripts\python main.py generate --theme "秋冬通勤穿搭" --author fashion --publish
```

#### 批量生成内容
```powershell
.\venv_rednote\Scripts\python main.py batch `
  --themes "Python编程技巧" "数据科学入门" "机器学习实战" `
  --requirements "技术分享类文章" `
  --publish
```

#### 检查系统状态
```powershell
.\venv_rednote\Scripts\python main.py status
```

### 编程接口

```python
import asyncio
from main import ColumnistAgentCLI

async def example():
    cli = ColumnistAgentCLI()
    
    # 默认作者（知识探索者）
    result = await cli.generate_single_content(
        theme="Python编程入门",
        requirements="适合初学者的技术文章",
        materials=["基础语法", "实践项目", "学习资源"],
        publish=False
    )
    print(f"生成结果: {result['status']}")
    print(f"标题: {result['article']['title']}")
    print(f"评分: {result['review']['score']}")

    # 指定健身博主人设 + 小红书平台
    result = await cli.generate_single_content(
        theme="增肌饮食计划",
        author="fitness",
        platform="xiaohongshu",
        publish=False
    )
    print(f"健身博主: {result['article']['title']}")

# 运行示例
asyncio.run(example())
```

## 🌐 多平台系统

通过 `--platform` 参数指定目标平台，系统自动注入平台写作规范（追加到系统 prompt 末尾）和平台专属内容要求（替换 `_generate_article` 中的硬编码列表）。默认平台为 `xiaohongshu`。

### 已内置平台

| 参数值 | 平台名称 | 写作重点 |
|---|---|---|
| `xiaohongshu`（默认）| 小红书 | 移动端短段落、种草第一人称、互动结尾、5-8个话题标签 |

### 新增自定义平台

在 `config/platforms/` 新建 YAML 文件，包含两个字段：

```yaml
# config/platforms/weixin.yaml
name: "微信公众号"
description: "订阅号长图文内容"

platform_prompt: |
  ---
  你当前为【微信公众号】平台进行创作，请遵循以下规范：
  - 读者通过订阅获取内容，期待有深度的分析和见解
  - 段落可稍长（4-8句），逻辑递进清晰
  - 标题正式，可带副标题，字数不超过30字
  - 结尾引导关注和转发，而非评论互动

content_requirements:
  - "字数1500-3000字，适合深度阅读"
  - "标题清晰有力，可添加副标题补充说明"
  - "使用小标题（## 格式）划分章节"
  - "逻辑严密，有数据和案例支撑"
  - "结尾引导读者关注公众号或转发分享"
  - "可不加话题标签"
```

创建后立即可用：
```powershell
.\venv_rednote\Scripts\python main.py generate --theme "AI时代的职场技能" --platform weixin
```

### 平台与作者组合

平台规范追加在作者人设之后，两者叠加生效：
```powershell
# 健身博主 × 小红书：科学健身内容 + 小红书种草风格
.\venv_rednote\Scripts\python main.py generate `
  --theme "增肌饮食计划" --author fitness --platform xiaohongshu
```

---

## 👤 多作者人设系统

通过 `--author` 参数切换不同账号的写作风格和专业领域，每个作者对应 `config/authors/` 下的一个 YAML 文件。

### 已内置作者

| 参数值 | 名称 | 定位 | 适用主题 |
|---|---|---|---|
| `default`（默认）| 知识探索者 | 独立思考的专栏作家 | 社会现象、商业、科技、文化 |
| `fitness` | 健身营养师小林 | 科学健身和运动营养博主 | 增肌、减脂、健身餐、训练计划 |
| `fashion` | 穿搭研究所所长 | 高性价比穿搭分享博主 | 季节穿搭、通勤穿搭、种草 |
| `finance` | 理财小白进阶手册 | 个人理财规划博主 | 基金、保险、储蓄、财务规划 |

### 新增自定义作者

在 `config/authors/` 新建 YAML 文件，只需填写要**覆盖**的字段（其余继承 `writer_config.yaml`）：

```yaml
# config/authors/food.yaml
name: "美食探店小能手"
persona: "专注探店和家常菜的美食博主"

stance:
  core_values:
    - "真实体验，不收费安利"
    - "人均消费必须标清楚"
  writing_style:
    - "口语轻松，带图带价格"
    - "踩坑经历照实说"
  expertise_areas:
    - "中餐探店"
    - "家常菜做法"
    - "性价比外卖推荐"

content_preferences:
  tone: "真实种草，不夸大"
  structure: "进店→点单→口味→性价比→推荐人群"
```

创建后立即可用：
```powershell
.\venv_rednote\Scripts\python main.py generate --theme "北京探店碳水天花板" --author food
```

---

## �🔧 配置说明

### 写手代理配置 (writer_config.yaml)

```yaml
writer:
  model_config:
    temperature: 0.7
    max_tokens: 2000
  
  persona:
    role: "专业的小红书内容创作者"
    expertise: ["科技", "编程", "数据科学", "AI"]
    writing_style: "轻松有趣，深入浅出"
    target_audience: "对技术感兴趣的年轻人"
  
  content_requirements:
    min_word_count: 300
    max_word_count: 1000
    include_hashtags: true
    max_hashtags: 10
    include_summary: true
```

### 评审代理配置 (reviewer_config.yaml)

```yaml
reviewer:
  quality_threshold: 7.0
  excellent_threshold: 8.5
  
  evaluation_criteria:
    factual_accuracy:
      weight: 0.25
      description: "信息准确性和可靠性"
    
    originality:
      weight: 0.20
      description: "观点独特性和创新性"
    
    readability:
      weight: 0.20
      description: "表达清晰度和可读性"
    
    platform_compliance:
      weight: 0.15
      description: "平台适配性"
    
    logical_clarity:
      weight: 0.10
      description: "逻辑结构清晰度"
    
    engagement:
      weight: 0.10
      description: "互动性和吸引力"
```

## 🔄 工作流程

### 1. 内容生成流程
```mermaid
graph TD
    A[用户输入主题] --> B[写手代理分析素材]
    B --> C[MCP工具搜索信息]
    C --> D[生成文章内容]
    D --> E[评审代理评估质量]
    E --> F{质量是否达标?}
    F -->|是| G[输出最终内容]
    F -->|否| H{是否达到最大迭代次数?}
    H -->|否| I[反馈改进建议]
    I --> D
    H -->|是| J[输出最佳版本]
```

### 2. 质量评估维度
- **事实准确性** (25%): 信息的准确性和可靠性
- **观点独特性** (20%): 是否有独特见解和创新观点  
- **可读性** (20%): 表达是否清晰，易于理解
- **平台适配性** (15%): 是否符合小红书平台特点
- **逻辑清晰度** (10%): 逻辑结构是否清晰
- **互动性** (10%): 是否能引发读者思考和讨论

## 🛡️ MCP 工具集成

### 网络搜索工具
- **功能**: 实时网络信息搜索
- **API**: DuckDuckGo Search API
- **用途**: 获取最新信息和资料验证

### 事实核查工具  
- **功能**: 内容事实性验证
- **方法**: 启发式验证算法
- **用途**: 确保内容准确性和可信度

## 📤 发布集成

### 小红书发布器（通过 xhs-toolkit 浏览器自动化）
- **发布方式**: xhs-toolkit MCP server（Selenium 浏览器自动化，非官方 API）
- **功能**: 自动格式化、话题标签生成、图文 / 视频发布
- **模式**: 草稿模式（`--draft`）/ 正式发布（`--publish`）
- **限制**: 标题 ≤ 50 字，内容 ≤ 1000 字（超出自动截断），话题标签 ≤ 10 个
- **图片**: 必须附图，默认使用 `assets/placeholder.jpg`

### 发布流程

```
LLM 生成文章 → 评审打分（默认阈值 7.0）
    → publisher 调用 xhs-toolkit MCP（localhost:8000）
    → Selenium 打开 Chrome（无头模式）
    → 直接导航至 https://creator.xiaohongshu.com/publish/publish?from=menu&target=image
    → 上传图片 → 填写标题/内容/话题标签 → 点击发布
```

> **关键实现说明**：通过 URL `target` 参数（`image` / `video` / `article`）直接指定发布模式，避免了页面 tab 查找的不稳定问题。

### 发布命令
```powershell
# 正式发布（需先启动 MCP server，见上文 5.6）
.\venv_rednote\Scripts\python main.py generate --theme "极简主义生活" --publish

# 带额外要求和素材
.\venv_rednote\Scripts\python main.py generate `
  --theme "极简主义生活" `
  --requirements "小红书风格，轻松治愈" `
  --materials "整理衣橱" "减少购物" `
  --publish

# 仅生成不发布（草稿模式，不需要 xhs-toolkit）
.\venv_rednote\Scripts\python main.py generate --theme "极简主义生活" --draft
```

## 🔍 日志和监控

### 日志级别
- **INFO**: 系统运行状态
- **WARNING**: 潜在问题提醒  
- **ERROR**: 错误信息记录
- **DEBUG**: 详细调试信息

### 监控指标
- 内容生成成功率
- 平均质量评分
- 生成时间统计
- MCP工具调用成功率

## 🧪 测试和示例

### 平台功能验证
```powershell
# 列出所有平台
.\venv_rednote\Scripts\python main.py --list-platforms

# 用小红书平台生成（验证平台 prompt 注入）
.\venv_rednote\Scripts\python main.py generate --theme "测试主题" --platform xiaohongshu
```


### 运行示例
```bash
# 运行完整示例
python examples/example_usage.py

# 运行特定示例
python -c "
import asyncio
from examples.example_usage import example_single_generation
asyncio.run(example_single_generation())
"
```

### 测试 checklist
- [ ] `config/.env` 配置正确（API key / base URL）
- [ ] `.\venv_rednote\Scripts\python main.py status` 输出正常
- [ ] `xhs-toolkit/.env` 的 `CHROME_PATH` 和 `WEBDRIVER_CHROME_DRIVER` 路径正确
- [ ] Cookie 已保存：`.\venv_xhstool\Scripts\python xhs_toolkit.py status` → `🍪 ✅`
- [ ] `HEADLESS=true` 已设置
- [ ] MCP server 已通过 `Start-Job` 后台启动，端口 8000 处于 `Listen` 状态
- [ ] `assets/placeholder.jpg` 存在
- [ ] `.\venv_rednote\Scripts\python main.py generate --theme "测试主题" --publish` 成功发布

## 🚧 故障排除

### 常见问题

#### 1. OpenAI API 连接失败
```powershell
# 如使用公司内网代理 API，需设置 NO_PROXY
$env:NO_PROXY = "model-service.aihub.intel.com"   # 替换为实际 API host

# 测试连接
.\venv_rednote\Scripts\python -c "from openai import OpenAI; print(OpenAI().models.list())"
```

#### 2. MCP server 启动失败（端口 8000）
```powershell
# 检查端口是否已占用
Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue

# 清除旧进程再重启
Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue |
  ForEach-Object { Stop-Process -Id $_.OwningProcess -Force }
Start-Sleep 2

# 重新用 Start-Job 后台启动
$job = Start-Job -ScriptBlock {
    Set-Location D:\monopoly\monopoly_multimoney\rnotegen_v2\xhs-toolkit
    .\venv_xhstool\Scripts\python xhs_toolkit.py server start 2>&1
}
Start-Sleep 8; Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue
```

> ⚠️ 不要用 `cd xhs-toolkit; .\venv_xhstool\Scripts\python xhs_toolkit.py server start` 直接运行，PowerShell 会把 Python stderr 日志误判为 `NativeCommandError` 并提前退出。

#### 3. 发布失败：无法找到内容输入框
已通过 URL `target` 参数修复（`client.py` 中 `_publish_note_process`）。如仍出现，检查：
- Cookie 是否过期：`.\venv_xhstool\Scripts\python xhs_toolkit.py status`
- 将 `HEADLESS=true` 改为 `HEADLESS=false` 临时开启可见浏览器排查 DOM 结构变化

#### 4. Cookie 失效（发布失败 / 页面显示"遇到问题"）
```powershell
cd xhs-toolkit
# 设置 HEADLESS=false 后重新登录获取 Cookie
.\venv_xhstool\Scripts\python xhs_toolkit.py cookie save
# 保存后改回 HEADLESS=true
```

#### 5. ChromeDriver 版本不匹配
```
SessionNotCreatedException: This version of ChromeDriver only supports Chrome version XX
```
解决：访问 https://googlechromelabs.github.io/chrome-for-testing/ 下载与 Chrome 版本完全一致的 ChromeDriver，更新 `xhs-toolkit/.env` 中的 `WEBDRIVER_CHROME_DRIVER` 路径。

#### 6. 配置文件加载失败
```powershell
.\venv_rednote\Scripts\python -c "import yaml; yaml.safe_load(open('config/writer_config.yaml'))"
```

#### 7. 内容生成质量低
- 检查 `CONTENT_QUALITY_THRESHOLD` 设置（默认 7.0）
- 调整 `config/writer_config.yaml` 中的 `temperature` 参数
- 增加更多相关素材（`--materials`）


---

**Happy Writing! 🎉**