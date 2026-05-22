# Multi-Model CLI Chat

命令行多模型对话工具，支持 **DeepSeek** / **MiniMax** / **小米 MiMo** 三个大语言模型自由切换。

## 功能特性

- 命令行交互，支持 `/switch` 在 DeepSeek、MiniMax、MiMo 间实时切换
- 会话上下文记忆，多轮对话自动保持上下文
- 对话历史可保存为 JSON 文件，下次可加载恢复
- 自动统计每轮对话的输入/输出 Token 数和响应耗时
- 通过 `config.yaml` 管理 API Key，不硬编码敏感信息
- 支持环境变量覆盖 API Key，方便 CI/CD 部署

## 目录结构

```
multi-model-cli-chat/
├── main.py                  # 入口文件
├── config.yaml              # 配置文件（需自行创建，不提交）
├── config.yaml.template     # 配置文件模板
├── requirements.txt         # Python 依赖
├── README.md
├── .gitignore
├── src/
│   ├── __init__.py
│   ├── config.py            # 配置加载模块
│   ├── session.py           # 会话管理与历史记录
│   ├── cli.py               # 命令行交互界面
│   └── clients/
│       ├── __init__.py
│       ├── base.py          # 客户端抽象基类
│       ├── deepseek.py      # DeepSeek 客户端
│       ├── minimax.py       # MiniMax 客户端
│       └── mimo.py          # MiMo 客户端
└── sessions/                # 对话历史存档目录
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置 API Key

```bash
# 复制模板
cp config.yaml.template config.yaml

# 编辑 config.yaml，填入你的 API Key
# 或通过环境变量设置（优先级更高）：
#   export DEEPSEEK_API_KEY="sk-xxx"
#   export MINIMAX_API_KEY="xxx"
#   export MIMO_API_KEY="xxx"
```

### 3. 启动

```bash
python main.py
```

## 使用示例

启动后进入交互界面：

```
当前模型: deepseek | 输入 /help 查看命令

你: 用 Python 写一个快速排序

deepseek:
def quick_sort(arr):
    if len(arr) <= 1:
        return arr
    pivot = arr[len(arr) // 2]
    left = [x for x in arr if x < pivot]
    middle = [x for x in arr if x == pivot]
    right = [x for x in arr if x > pivot]
    return quick_sort(left) + middle + quick_sort(right)

输入: 45 tokens | 输出: 128 tokens | 耗时: 1.23s

你: /switch minimax
已切换到: minimax

你: 把这段代码改成一行，不要太长的
...
```

## 内置命令

| 命令 | 说明 |
|------|------|
| `/help` | 显示帮助信息 |
| `/switch <模型>` | 切换模型（deepseek / minimax / mimo） |
| `/model` | 查看当前使用的模型 |
| `/save [文件名]` | 保存当前对话到 sessions/ 目录 |
| `/load <文件路径>` | 从文件恢复对话历史 |
| `/clear` | 清空当前对话上下文 |
| `/stats` | 查看 Token 消耗统计 |
| `/quit` | 退出程序 |

## 配置文件说明

```yaml
api_keys:
  deepseek: "sk-xxx"         # DeepSeek API Key
  minimax: "xxx"             # MiniMax API Key
  mimo: "xxx"                # MiMo API Key

models:
  deepseek: "deepseek-chat"  # 模型名称（按官方文档）
  minimax: "abab6.5s-chat"
  mimo: "mimo-chat"

endpoints:
  deepseek: "https://api.deepseek.com"
  minimax: "https://api.minimaxi.com"
  mimo: "https://api.mimo.xiaomi.com"    # 请以官方文档为准

defaults:
  model: "deepseek"          # 默认模型
  max_tokens: 2048
  temperature: 0.7
```

## 对话文件格式

保存的对话文件为 JSON 格式：

```json
{
  "session_id": "20260518_120000",
  "saved_at": "2026-05-18T12:00:00",
  "messages": [
    {"role": "user", "content": "..."},
    {"role": "assistant", "content": "..."}
  ],
  "statistics": {
    "rounds": 5,
    "total_prompt_tokens": 500,
    "total_completion_tokens": 800,
    "total_tokens": 1300,
    "total_elapsed": 6.5
  },
  "token_stats": [...]
}
```

## 环境变量

所有 API Key 均可用环境变量设置（优先级高于 config.yaml）：

- `DEEPSEEK_API_KEY`
- `MINIMAX_API_KEY`
- `MIMO_API_KEY`

## License

MIT
