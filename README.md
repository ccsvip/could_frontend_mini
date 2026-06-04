# 索灵智能数字人管理平台 (Solin Digital Human Management Platform)

本项目是一个功能完善的数字人后台管理平台系统，包含前端管理界面与后端业务 API，支持数字人设备管理、账号申请与审核、音色/模型等资源管理、知识库文档库管理以及功能强大的 AI 实时对话聊天室。

---

## 📌 项目概述

项目由两个核心模块以及容器化部署配置组成：
*   **前端 (`web/`)**：基于 React 18 + TypeScript + Ant Design 5 构建的单页面后台管理系统。
*   **后端 (`backend/`)**：基于 Django 5.2 + Django REST Framework + Celery + PostgreSQL 构建的高性能业务 API 服务。
*   **部署与配置**：使用 Docker Compose 实现一键化多容器统一部署。

---

## 🛠️ 系统技术栈

### 前端 (Frontend - `web`)
*   **核心框架**：React 18.3 & React DOM
*   **构建工具**：Vite 5
*   **脚本语言**：TypeScript 5
*   **UI 组件库**：Ant Design 5 (antd)
*   **状态管理**：Zustand 5
*   **路由管理**：React Router DOM 6
*   **样式体系**：TailwindCSS 3 & PostCSS & Vanilla CSS
*   **网络请求**：Axios (支持请求/响应拦截器、JWT 令牌自动刷新、401 自动登出)
*   **日期处理**：Day.js

### 后端 (Backend - `backend`)
*   **核心框架**：Django 5.2.6 & Django REST Framework (DRF)
*   **认证授权**：django-rest-framework-simplejwt (JWT 认证)
*   **后台管理**：django-simpleui (现代化的 Admin 界面)
*   **接口文档**：drf-spectacular (自动生成 OpenAPI 3.0 / Swagger UI / Redoc)
*   **异步任务**：Celery 5.5 & django-celery-results & django-celery-beat (定时任务与后台任务)
*   **数据存储**：PostgreSQL 16 & Redis 7 (缓存与 Celery Broker)
*   **文件存储**：MinIO Object Storage & 本地 Media 存储
*   **音频处理**：Pillow (图片处理) & httpx (异步 HTTP 请求)
*   **运行容器/服务器**：Uvicorn (ASGI 服务) & Gunicorn

---

## 📁 目录结构说明

```text
could_frontend/                   # 项目根目录
├── .env                          # 根目录环境变量（配置容器映射端口）
├── docker-compose.yaml           # Docker 容器编排文件
├── docs/                         # 项目文档目录
│   └── docker-compose-workflow.html
├── web/                          # 前端项目根目录
│   ├── .env                      # 前端环境变量
│   ├── package.json              # 前端依赖配置
│   ├── vite.config.ts            # Vite 配置
│   ├── tailwind.config.ts        # TailwindCSS 配置
│   ├── tsconfig.json             # TypeScript 配置
│   └── src/                      # 前端源代码
│       ├── api/                  # 请求接口封装 (client.ts 及业务 modules)
│       ├── components/           # 通用可复用组件 (如 chat-markdown 等)
│       ├── layouts/              # 页面布局模版 (dashboard-layout 等)
│       ├── router/               # 路由定义与路由守卫
│       ├── store/                # Zustand 全局状态 (auth 等)
│       └── views/                # 业务页面视图 (登录、设备、资源、聊天室等)
└── backend/                      # 后端项目根目录
    ├── .env                      # 后端环境变量
    ├── manage.py                 # Django 管理脚本
    ├── requirements.txt          # Python 依赖清单
    ├── config/                   # Django 全局配置目录
    │   ├── settings/             # 配置文件 (base.py, dev.py, prod.py)
    │   ├── urls.py               # 全局路由映射
    │   ├── celery.py             # Celery 初始化
    │   └── asgi.py / wsgi.py     # 异步/同步服务入口
    └── apps/                     # 业务子应用目录
        ├── accounts/             # 用户认证、账号申请与权限
        ├── devices/              # 设备注册、状态监控与心跳
        ├── resources/            # 资源管理 (图片、视频、音色、数字人模型)
        ├── knowledge_base/       # 知识库文档上传与下载
        └── ai_models/            # AI 聊天会话与大模型集成 (流式/SSE)
```

---

## ⚙️ 环境配置说明

项目包含三级环境变量配置文件：

### 1. 根目录环境变量 (`.env`)
配置 Docker Compose 暴露到宿主机的端口，避免端口冲突：
```ini
WEB_PORT=5175       # 前端访问端口
API_PORT=8880       # 后端 API 端口
DB_PORT=5433        # PostgreSQL 数据库端口
REDIS_PORT=6380     # Redis 端口
FLOWER_PORT=5555    # Celery Flower 监控端口
```

### 2. 前端环境变量 (`web/.env`)
配置前端构建参数及 API 请求基地址：
```ini
VITE_API_BASE_URL=http://localhost:8880/api/v1  # 后端 API 基地址
VITE_APP_TITLE=数字人管理平台                     # 系统网页标题
VITE_CONTROL_COMMAND_TOOL_NAME_PREFIX=command_
VITE_NAVIGATE_TO_TOOL_NAME_PREFIX=navigate_to_
```

### 3. 后端环境变量 (`backend/.env`)
包含 Django 密钥、数据库连接、Redis 缓存、飞书通知 Webhook、阿里云 ASR/TTS、MinIO 视频直传等核心配置：
*   **核心配置**：`DJANGO_SECRET_KEY`、`DATABASE_URL` (指向容器内 `db:5432`)、`REDIS_URL`。
*   **飞书机器人**：`FEISHU_WEBHOOK_URL` (用于账号申请及设备异常通知)。
*   **阿里云服务**：`ALIYUN_ASR_API_KEY` 与 `ALIYUN_TTS_API_KEY` 相关的实时语音及合成参数。
*   **对象存储**：`MINIO_ENDPOINT`、`MINIO_ACCESS_KEY`、`MINIO_SECRET_KEY` 以及 `MINIO_BUCKET_NAME` (用于大文件/视频的高效存取)。

---

## 🚀 快速启动与部署

### 方式一：使用 Docker Compose 一键部署（推荐）

1.  **准备环境**：确保您的宿主机已安装 Docker 和 Docker Compose。
2.  **启动服务**：在项目根目录下执行以下命令：
    ```bash
    docker-compose up -d --build
    ```
    此命令会拉取基础镜像，构建前端和后端 Docker 镜像，并启动 `db` (Postgres)、`redis`、`backend` (Django)、`celery_worker`、`celery_beat`、`flower` 以及 `web` (React) 等所有服务。
3.  **自动执行的初始化流程**：
    `backend` 容器启动时会自动执行以下步骤：
    *   执行数据库迁移 (`python manage.py migrate`)。
    *   载入定时任务配置 (`python manage.py seed_operations_periodic_tasks`)。
    *   收集静态文件到静态目录 (`python manage.py collectstatic`)。
    *   自动创建默认超级管理员账号：用户名 `admin`，密码 `admin123456`，邮箱 `admin@example.com`（若不存在该账号）。
    *   生成预置模拟设备数据 (`python manage.py seed_devices`)。
4.  **访问入口**：
    *   **前端管理后台**：[http://localhost:5175](http://localhost:5175)
    *   **后端 API 根视图**：[http://localhost:8880/api/v1/](http://localhost:8880/api/v1/)
    *   **Swagger 接口文档**：[http://localhost:8880/api/docs/](http://localhost:8880/api/docs/)
    *   **Django Admin 管理后台**：[http://localhost:8880/admin/](http://localhost:8880/admin/) (支持使用超级管理员登录)
    *   **Celery Flower 监控**：[http://localhost:5555](http://localhost:5555)

### 方式二：本地开发调试模式（无 Docker 依赖）

#### 1. 启动后端 API 服务
1.  进入 `backend` 目录，创建虚拟环境并安装依赖：
    ```bash
    cd backend
    python -m venv venv
    # 激活虚拟环境 (Windows)
    .\venv\Scripts\activate
    # 安装依赖
    pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
    ```
2.  确保本地有已运行的 PostgreSQL 和 Redis，并在 `backend/.env` 中修改连接配置。
3.  执行数据迁移与管理员创建：
    ```bash
    python manage.py migrate
    python manage.py shell -c "from django.contrib.auth import get_user_model; User = get_user_model(); User.objects.filter(username='admin').exists() or User.objects.create_superuser('admin', 'admin@example.com', 'admin123456')"
    ```
4.  启动 Django 开发服务或 Uvicorn ASGI 服务：
    ```bash
    # 方式 A：Django 开发模式
    python manage.py runserver 0.0.0.0:8000
    # 方式 B：Uvicorn 异步模式
    uvicorn config.asgi:application --host 0.0.0.0 --port 8000 --reload
    ```
5.  启动 Celery 异步任务与定时任务（需另开终端）：
    ```bash
    # 启动 Worker
    celery -A config worker -l info -P eventlet
    # 启动 Beat 定时调度
    celery -A config beat -l info --scheduler django_celery_beat.schedulers:DatabaseScheduler
    ```

#### 2. 启动前端 Web 界面
1.  进入 `web` 目录并安装依赖：
    ```bash
    cd web
    npm install
    ```
2.  启动 Vite 本地开发服务器：
    ```bash
    npm run dev
    ```
3.  访问终端输出的本地地址（默认 [http://localhost:5173](http://localhost:5173) 或配置端口）。

---

## 🎯 核心功能与模块设计

### 1. 认证与账号管理 (`apps/accounts`)
*   提供标准的 JWT 认证体系（包含 Access / Refresh Token 机制）。
*   提供**账号申请通道**：外部用户可在线提交申请（姓名、电话、邮箱、申请原因），提交后通过飞书机器人通知管理员。
*   管理员在 Django Admin 的 SimpleUI 界面中审批申请，同意后系统将自动生成用户账号并激活。

### 2. 设备管理与状态监控 (`apps/devices`)
*   设备注册、绑定以及状态分类维护。
*   **心跳与统计**：支持设备定时心跳上报，并在 `/devices/stats/` 接口进行快速状态汇总，为前端提供全局健康度看板。

### 3. 资源库管理 (`apps/resources`)
*   **资源分类**：包括图片、视频、滚动字幕等数字人演播所需素材。
*   **音色管理 (`VoiceTone`)**：支持音色名称、唯一 `voiceCode`、ASR识别文本的维护，支持上传语音图标与音频样片。
*   **模型管理 (`ModelAsset`)**：支持数字人 2D/3D 模型文件管理，包括横屏/竖屏方向、缩略图、模型文件大小。包含安全控制，前端仅能在后端运行时解析的 `localUrl` 下进行只读渲染。

### 4. 知识库管理 (`apps/knowledge_base`)
*   数字人专业领域的参考文档仓库。
*   **并发上传池**：前端上传执行最多 3 个文件的并发池控制，维护细粒度进度。
*   **严格的状态流转**：文档处理状态固定为 `pending -> processing -> completed / failed`，处理状态仅由超级管理员或后台任务更新，普通用户无法通过业务 API 篡改。
*   **分流下载**：提供单文件及打包批量下载 API (ZIP 压缩包)，能够区分 Blob 成功流体与 JSON 错误信息。

### 5. 大模型聊天室 (`apps/ai_models`)
*   **会话管理**：支持多会话建立、搜索、删除，以及首轮回复完成后基于当前大模型自动生成中文会话标题。
*   **参数微调**：支持在聊天界面右侧配置系统提示词 (System Prompt)、Temperature 以及 Max Tokens 并持久化到会话上下文。
*   **极致的流式体验**：基于 `httpx.AsyncClient` 异步读取上游 SSE，通过异步流式生成器 `StreamingHttpResponse` 边到边实时传输到浏览器。
*   **SSE 兼容性保障**：在 API 层和前端解析器中均兼容了有空格/无空格的前缀（如 `data:{...}` 与 `data: {...}`），支持 LongCat、OpenAI 兼容协议的大模型。
*   **前端 Markdown 实时渲染**：前端移除了模拟打字机造成的延迟，改为直接对流式 chunk 进行 Markdown 渲染（支持表格、代码块独立复制等），避免临时气泡闪烁。
*   **重生成与历史追溯**：支持对最新的一条助手回复进行重新生成。
