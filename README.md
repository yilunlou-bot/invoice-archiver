# invoice-archiver — 发票归档助手

> 从邮箱自动下载发票附件，或处理本地 PDF/ZIP，按「**开票单位\_日期\_金额**」重命名归档，并一键生成 Excel 统计表。

---

## 目录结构

```
invoice-archiver/
├── README.md           本文档
├── config.yaml         ⭐ 你的个人配置（路径、邮箱等）
├── skill.md            AI 助手指令文件
├── scripts/
│   ├── fetch_invoices.py   从邮箱 IMAP 下载发票附件
│   └── make_excel.py       扫描归档目录生成 Excel 统计表
└── install.sh          一键安装脚本（macOS / Linux）
```

---

## 快速开始

### 第一步：填写配置

打开 `config.yaml`，填写：
- `paths.archive` → 你的发票归档目录（必填）
- `email.user` + `email.password` → 邮箱地址和授权码（从邮箱下载时才需要）

```yaml
paths:
  archive: "~/Documents/发票"        # 改成你自己的路径

email:
  user: "yourname@126.com"
  password: "your_auth_code"        # 邮箱授权码，不是登录密码
```

### 第二步：安装

```bash
bash install.sh
```

### 第三步：使用

在 AI 对话中直接说：
- **"帮我整理发票"** — 处理本地 PDF
- **"从邮箱下载最近一个月的发票"** — 连接邮箱下载
- **"把这个 ZIP 里的发票归档"** — 解压并归档

---

## 各平台安装方式

### Claude Code（推荐）

```bash
cp skill.md ~/.claude/skills/invoice-archiver.md
```

安装后在对话中输入 `/invoice-archiver` 或说「帮我整理发票」触发。

---

### 通义千问 / Qwen Code

1. 打开 Qwen Code 设置 → **自定义指令 / Custom Instructions**
2. 将 `skill.md` 的全部内容粘贴进去
3. 保存后，在对话中说「帮我整理发票」触发

---

### Kimi / Moonshot

1. 进入 Kimi 对话 → 点击左上角头像 → **我的设置 → 自定义指令**
2. 将 `skill.md` 内容粘贴到「你希望 Kimi 知道什么？」
3. 或在每次对话开始时，直接粘贴 `skill.md` 内容作为首条消息

---

### 通义灵码 / Lingma（VS Code 插件）

1. VS Code 中打开 `skill.md`
2. 在灵码对话框中选「引用当前文件」
3. 输入「请按照这个文件的说明帮我整理发票」

---

### Cursor

1. 在项目根目录创建或编辑 `.cursorrules` 文件
2. 将 `skill.md` 的内容追加到 `.cursorrules`
3. 或在 Cursor Chat 中直接粘贴 `skill.md` 内容

---

### GitHub Copilot / VS Code Copilot

1. 在 Workspace 根目录创建 `.github/copilot-instructions.md`
2. 将 `skill.md` 内容粘贴进去
3. 在 Copilot Chat 中说「帮我整理发票」

---

### 直接命令行使用（不依赖 AI）

```bash
# 安装依赖
pip install pyyaml openpyxl

# 从邮箱下载发票附件
python scripts/fetch_invoices.py

# 生成 Excel 统计表（归档完成后运行）
python scripts/make_excel.py
```

> ⚠️ 重命名和 mv 归档步骤需要借助 AI 读取 PDF 内容提取元数据，命令行脚本不包含这部分。

---

## 命名格式说明

| 字段 | 来源 |
|---|---|
| 开票单位 | 发票「销售方」名称 |
| 日期 | 发票「开票日期」，格式 YYYYMMDD |
| 金额 | 「价税合计（小写）」，保留两位小数 |

示例：
```
深圳市某餐饮有限公司_20260426_218.00元.pdf
东莞市某高速服务区_20260116_465.00元.pdf
```

---

## 支持的邮箱

| 邮箱服务 | IMAP 服务器 | 端口 |
|---|---|---|
| 163 / 126 邮箱 | imap.126.com | 993 |
| QQ 邮箱 | imap.qq.com | 993 |
| Gmail | imap.gmail.com | 993 |
| Outlook | outlook.office365.com | 993 |
| 企业邮箱 | 联系 IT 获取 | 993 |

> 授权码（App Password）获取方式：邮箱设置 → 账户 → POP3/IMAP/SMTP → 开启 → 生成授权码

---

## 依赖

```
Python >= 3.8
pyyaml
openpyxl
```

```bash
pip install pyyaml openpyxl
```

---

## 常见问题

**Q: 连接邮箱失败？**
A: 确认邮箱已开启 IMAP，且使用的是「授权码」而非登录密码。

**Q: PDF 读不出内容？**
A: 部分加密或扫描 PDF 需要 OCR，AI 助手通常能直接识别图像版发票。

**Q: Excel 里的金额不对？**
A: 以文件名中的金额为准，若文件名命名有误需手动修正文件名后重新运行 `make_excel.py`。

---

## License

MIT — 自由使用和修改，请保留来源说明。
