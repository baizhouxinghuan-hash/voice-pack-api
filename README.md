# Voice Pack API - 语音表情包系统

本地可运行的语音表情包系统，包含 REST API 和 Web 管理后台。

## 功能特性

- 🎵 语音上传、编辑、删除管理
- 🔍 多维检索（分类 + 标签，支持 any/all 匹配模式）
- 📦 批量查询接口
- 🌐 Web 管理后台（上传/编辑/删除/播放）
- 📖 Swagger API 文档
- 🗄️ SQLite 数据库，无需额外安装
- 🔄 CORS 跨域支持
- 🎯 分页查询支持

## 快速启动

### 方式一：直接运行（推荐）

```bash
# 1. 进入项目目录
cd voice-pack-api

# 2. 安装依赖
pip install -r requirements.txt

# 3. 启动服务（默认端口 3201）
python run.py
```

### 方式二：使用 uvicorn

```bash
cd voice-pack-api
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 3201 --reload
```

### 方式三：使用启动脚本（Windows）

双击 `start.bat` 即可启动，默认端口 3201。

## 访问地址

| 地址 | 说明 |
|------|------|
| http://localhost:3201/web | Web 管理后台 |
| http://localhost:3201/docs | Swagger API 文档 |
| http://localhost:3201/api/voices | 语音查询 API |

## 修改端口

### 方法一：修改环境变量

```bash
# Windows CMD
set PORT=8080 && python run.py

# Windows PowerShell
$env:PORT=8080; python run.py

# Linux / macOS
PORT=8080 python run.py
```

### 方法二：修改 run.py

编辑 `run.py` 文件，修改 `PORT` 变量值：

```python
PORT = 8080  # 修改为你想要的端口号
```

### 方法三：直接使用 uvicorn

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8080
```

## API 接口

### 对外 API (/api)

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /api/voices | 查询语音列表（支持 category, tags, match, limit, offset） |
| GET | /api/voice/{id} | 按 ID 获取语音 |
| GET | /api/voices/ids | 获取所有 ID 列表 |
| POST | /api/voices/batch | 批量查询 |

### 管理 API (/admin)

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | /admin/upload | 上传语音 |
| POST | /admin/edit/{id} | 编辑语音 |
| DELETE | /admin/delete/{id} | 删除语音 |

## 环境变量

| 变量 | 说明 | 默认值 |
|------|------|--------|
| PORT | 服务端口 | 3201 |
| BASE_URL | 部署域名 | http://localhost:3201 |

## 项目结构

```
voice-pack-api/
├── app/
│   ├── main.py              # FastAPI 入口
│   ├── core/                # 核心配置
│   │   ├── config.py        # 配置（BASE_URL、路径、环境变量）
│   │   ├── response.py      # API 统一返回格式
│   │   └── cors.py          # CORS 跨域配置
│   ├── db/                  # 数据库
│   │   ├── database.py      # SQLite 连接与初始化
│   │   ├── models.py        # Pydantic 数据模型
│   │   └── crud.py          # 数据库增删改查
│   ├── api/                 # API 路由
│   │   ├── voice_api.py     # 对外 REST API
│   │   └── admin_api.py     # 后台管理 API
│   ├── services/            # 业务逻辑
│   │   └── voice_service.py # 核心业务逻辑
│   ├── web/                 # 前端页面
│   │   ├── templates/       # HTML 模板
│   │   └── static/          # CSS/JS 文件
│   └── utils/               # 工具函数
│       ├── file_upload.py   # 文件上传
│       └── tag_parser.py    # 标签解析
├── data/                    # SQLite 数据库目录
├── storage/voices/          # 音频文件存储
├── run.py                   # 启动脚本
├── start.bat                # Windows 启动脚本
├── requirements.txt         # Python 依赖
├── .env.example             # 环境变量示例
├── .gitignore               # Git 忽略规则
├── LICENSE                  # 开源协议
└── CHANGELOG.md             # 更新日志
```

## Nginx 反向代理参考

```nginx
server {
    listen 443 ssl;
    server_name api.yourdomain.com;

    location / {
        proxy_pass http://127.0.0.1:3201;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }

    location /storage/ {
        proxy_pass http://127.0.0.1:3201;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }
}
```

## 开发说明

```bash
cd voice-pack-api
pip install -r requirements.txt
uvicorn app.main:app --reload --port 3201
```

## 许可证

[MIT](LICENSE)