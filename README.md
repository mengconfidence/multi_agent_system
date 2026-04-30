# 小米Token项目 - Xiaomitoken

包含多个AI系统的综合项目。

## 项目结构

```
xiaomitoken/
├── ai_writing_assistant/     # AI写作助手
│   ├── main.py
│   ├── requirements.txt
│   └── ...
├── multi_agent_system/       # 多Agent协同运营自动化系统
│   ├── README.md
│   ├── main.py
│   └── ...
└── logs/                     # 日志目录
```

## 项目说明

### 1. AI写作助手 (ai_writing_assistant)
一个基于GUI的AI写作助手应用。

### 2. 多Agent协同运营自动化系统 (multi_agent_system)
完整的多Agent协同运营平台，包含：
- 运营Agent
- 客服Agent
- 分析Agent
- 调度Agent
- 营销Agent
- 工作流引擎
- 消息通信系统

详细说明请查看 `multi_agent_system/README.md`

## 安装依赖

### 多Agent系统
```bash
cd multi_agent_system
pip install -r requirements.txt
```

## 快速开始

### 运行多Agent系统示例
```bash
python -m multi_agent_system.examples
```

## 技术栈
- Python 3.8+
- asyncio
- pyyaml

## 许可证
MIT
