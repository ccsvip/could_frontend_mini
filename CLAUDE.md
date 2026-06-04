# 索灵智能项目开发指南 (Project CLAUDE Guide)

本文件定义了项目范围内的常用开发命令、测试指令以及核心代码编写规范。

---

## 🛠️ 常用开发命令

### 1. 容器化统一部署 (Docker Compose)
*   **启动所有服务**：`docker-compose up -d`
*   **重新构建并启动**：`docker-compose up -d --build`
*   **停止所有服务**：`docker-compose down`
*   **查看容器日志**：`docker-compose logs -f [service_name]` (例如 `docker-compose logs -f backend`)
*   **查看后台任务监控**：访问本地 `FLOWER_PORT`（默认 [http://localhost:5555](http://localhost:5555)）

### 2. 后端开发常用命令 (`backend/`)
*   **激活虚拟环境**：
    *   Windows: `.\venv\Scripts\activate`
    *   Linux/macOS: `source venv/bin/activate`
*   **安装依赖**：`pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple`
*   **运行开发服务器**：`python manage.py runserver 0.0.0.0:8000`
*   **运行异步 Uvicorn 服务**：`uvicorn config.asgi:application --host 0.0.0.0 --port 8000 --reload`
*   **创建迁移文件**：`python manage.py makemigrations`
*   **执行数据库迁移**：`python manage.py migrate`
*   **创建超级管理员**：`python manage.py createsuperuser`
*   **生成测试设备数据**：`python manage.py seed_devices`
*   **同步定时任务设置**：`python manage.py seed_operations_periodic_tasks`
*   **收集静态文件**：`python manage.py collectstatic --noinput`
*   **启动 Celery Worker**：`celery -A config worker -l info -P eventlet` (Windows 下推荐使用 `-P eventlet`)
*   **启动 Celery Beat**：`celery -A config beat -l info --scheduler django_celery_beat.schedulers:DatabaseScheduler`

### 3. 前端开发常用命令 (`web/`)
*   **安装依赖**：`npm install` 或 `pnpm install`
*   **启动开发服务器**：`npm run dev`
*   **执行静态类型检查与打包构建**：`npm run build`
*   **本地预览打包产物**：`npm run preview`

---

## 🧪 测试执行与质量规范

### 后端单元测试
后端使用 Django 默认测试工具或 `pytest` 运行单元测试。
*   **运行全部测试**：`python manage.py test`
*   **运行指定应用的测试**：`python manage.py test apps.resources`
*   **主要测试覆盖范围**：
    *   `apps/resources/tests/test_voice_tone_api.py`：覆盖音色的 CRUD 核心字段、可见性逻辑、ASR 映射及文件上传。
    *   `apps/resources/tests/test_model_asset_api.py`：覆盖模型文件的唯一性校验、本地/云端存储逻辑及 API 返回的 `effectiveUrl` / `localUrl` 只读构造。
    *   `apps/resources/tests/test_admin_model_asset.py`：验证 Django Admin 资源分组显示，防止图片/视频资源与数字人模型资源在管理后台发生冲突。

### 前端质量规范
*   提交前必须执行 `npm run build`，确保 TypeScript 编译成功、无 Lint 报错。
*   主要质量覆盖关注点：
    *   `src/api/client.ts` 中的 401 响应处理与多并发 Token 刷新逻辑。
    *   `src/router/index.tsx` 的路由守卫与角色/页面权限过滤。
    *   `src/store/auth.ts` 中 Zustand 的状态变化与 LocalStorage 持久化一致性。

---

## 📝 代码编写规范与约定

### 后端代码规范 (Python/Django)
1.  **分层架构**：遵循 Django 标准的 Model-Serializer-View-URL 拆分。
2.  **API 响应规范**：
    *   通用 API 返回符合 JSON 标准的数据。
    *   文件下载与导出接口（如知识库单文件/批量 ZIP 下载）必须直接返回二进制流数据，错误时才返回标准的 JSON 格式，以便前端拦截器精准捕获。
3.  **大模型对接**：
    *   流式接口必须返回 `StreamingHttpResponse` 配合异步生成器，确保真正的边到边（End-to-End）流式输出。
    *   SSE 响应中的事件必须同时兼容 `data:{...}` 与 `data: {...}`，保障 LongCat 等各类第三方大模型服务兼容性。
    *   禁止在日志中打印用户的敏感 API Key 或对话正文，只允许记录 `conversation_id`、`provider_id`、`model_name` 以及响应状态。

### 前端代码规范 (React/TypeScript)
1.  **组件复用与隔离**：
    *   资源管理页面 (`src/views/resource-management/index.tsx`) 可能会被多个路由复用（如图片和视频）。在路由配置中需要指定唯一的 `key` 或在组件内通过 `useEffect` 彻底重置本地状态，防止切换路由时残留旧数据。
2.  **状态管理**：
    *   全局状态（如当前用户、Token、权限菜单）统一保存在 Zustand Store 中，禁止在非渲染相关的普通文件中滥用本地状态存储。
3.  **大模型聊天渲染**：
    *   流式聊天必须直接消费 SSE 接口，配合 `src/components/chat-markdown.tsx` 组件进行实时的 Markdown 渲染。
    *   避免在流式接收过程中使用本地虚拟队列模拟打字机，而要按 chunk 实时追加内容，确保交互的即时性与文字流畅度。
4.  **接口调用约定**：
    *   所有的接口定义必须放置在 `src/api/modules/` 中，必须定义严格的 TypeScript 数据模型（Interface）。
    *   知识库下载必须采用 `src/api/modules/knowledge-base.ts` 专用的独立 Axios 实例，独立处理 Blob 返回体及错误解包，避免干扰全局 Axios 拦截器。
