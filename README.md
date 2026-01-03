# 健康文档语义检索系统 - 终极版

一个基于 FastAPI + React + Vite 的全栈健康文档语义检索系统，支持上传健康文档（TXT、JSON）并进行自然语言语义检索。

## 🚀 功能特性

### 核心功能
- ✅ **文档上传**：支持 TXT、JSON 格式的健康文档上传
- ✅ **语义检索**：基于向量相似度的自然语言搜索
- ✅ **双模式搜索**：结合文本匹配和向量匹配，提高检索准确率
- ✅ **Metadata 过滤**：支持按文件类型、来源、大小等条件过滤
- ✅ **实时结果**：搜索结果即时展示，支持相似度排序
- ✅ **文档管理**：查看和删除已上传的文档
- ✅ **友好界面**：现代化 React 前端，直观易用

### 技术亮点
- 🎯 **高性能**：优化的搜索算法，响应速度快
- 🛡️ **稳定可靠**：完善的错误处理机制
- 🔧 **易于扩展**：模块化设计，支持向量Bucket迁移
- 📊 **详细日志**：完整的操作日志，便于调试
- 🔄 **自动恢复**：异常情况下自动恢复，保证服务可用性

## 🛠️ 技术栈

### 后端
| 技术 | 版本 | 用途 |
|------|------|------|
| Python | 3.10+ | 开发语言 |
| FastAPI | 0.128.0 | Web 框架 |
| Uvicorn | 0.40.0 | ASGI 服务器 |
| oss2 | 2.19.1 | 阿里云 OSS SDK |
| requests | 2.32.5 | HTTP 客户端 |
| pydantic | 2.12.5 | 数据验证 |
| pydantic-settings | 2.0.3 | 环境配置 |
| python-dotenv | 1.2.1 | 环境变量加载 |

### 前端
| 技术 | 版本 | 用途 |
|------|------|------|
| Node.js | 20.x (LTS) | 运行环境 |
| React | 18.2.0 | UI 框架 |
| Vite | 5.0.8 | 构建工具 |
| axios | - | HTTP 客户端 |

### 存储与AI服务
| 服务 | 用途 |
|------|------|
| 阿里云 OSS | 文件存储 |
| 百炼大模型 | 文本向量化 |
| 本地向量存储 | 临时向量存储（待迁移到阿里云向量Bucket） |

## 📁 项目结构

```
健康UD/
├── backend/               # 后端代码
│   ├── app/               # FastAPI 应用
│   │   ├── services/      # 业务服务层
│   │   │   ├── document_service.py     # 文档处理服务
│   │   │   ├── vector_service.py       # 向量生成服务
│   │   │   ├── search_service.py       # 搜索服务（支持Metadata过滤）
│   │   │   └── oss_service.py          # OSS 存储服务
│   │   ├── config.py      # 配置管理
│   │   ├── routes.py      # API 路由
│   │   └── __init__.py
│   ├── vector_store/      # 本地向量存储目录
│   │   └── uploads/       # 上传文件存储
│   ├── .env               # 环境变量配置
│   ├── .env.example       # 环境变量示例
│   ├── main.py            # 应用入口
│   ├── requirements.txt   # 依赖列表
│   └── test_run.py        # 测试运行脚本
├── frontend/              # 前端代码
│   ├── src/               # React 应用
│   │   ├── App.jsx        # 主组件
│   │   ├── main.jsx       # 应用入口
│   │   └── index.css      # 样式文件
│   ├── index.html         # HTML 模板
│   ├── package.json       # 依赖配置
│   └── vite.config.js     # Vite 配置
├── README.md              # 项目文档
├── 快速开始.md            # 快速入门指南
├── 启动服务器.bat         # 一键启动后端服务
├── 修复前端依赖.bat       # 前端依赖修复脚本
├── test_metadata_filter.py # Metadata过滤功能测试脚本
└── test_fix.py            # 功能测试脚本
```

## 🔧 环境配置

### 1. 系统要求

| 组件 | 版本要求 | 备注 |
|------|----------|------|
| Python | 3.10+ | 推荐 3.11 |
| Node.js | 20.x LTS | 必须使用 LTS 版本 |
| npm | 10.x+ | 随 Node.js 安装 |
| 操作系统 | Windows 10/11 | 其他系统请参考相应指南 |

### 2. 安装依赖

#### 后端依赖安装

**方法一：手动安装（推荐）**
```bash
# 进入后端目录
cd backend

# 创建虚拟环境（可选但强烈推荐）
python -m venv venv

# 激活虚拟环境（Windows）
venv\Scripts\activate
# 或使用快速激活命令
.\venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

**方法二：使用批处理文件**
直接运行 `启动服务器.bat` 文件，会自动激活虚拟环境并启动服务。

#### 前端依赖安装

**方法一：正常安装**
```bash
# 进入前端目录
cd frontend

# 安装依赖
npm install
```

**方法二：使用cnpm（解决网络问题）**
```bash
# 安装cnpm（如果未安装）
npm install -g cnpm --registry=https://registry.npmmirror.com

# 使用cnpm安装依赖
cnpm install
```

**方法三：使用批处理文件**
- `修复前端依赖.bat` - 修复前端依赖
- `修复前端依赖-网络问题.bat` - 针对网络问题的依赖修复
- `使用cnpm安装.bat` - 使用cnpm安装依赖

### 3. 配置环境变量

#### 后端配置

**步骤1：复制配置文件**
```bash
# 进入后端目录
cd backend

# 复制配置文件（Windows）
copy .env.example .env
```

**步骤2：编辑 .env 文件**
使用文本编辑器打开 `.env` 文件，填入以下配置：

```env
# 阿里云OSS配置（必填）
ALIBABA_CLOUD_ACCESS_KEY_ID=your_access_key_id
ALIBABA_CLOUD_ACCESS_KEY_SECRET=your_access_key_secret
ALIBABA_CLOUD_OSS_BUCKET=your_bucket_name
ALIBABA_CLOUD_OSS_ENDPOINT=your_oss_endpoint

# 百炼大模型配置（必填）
BAI_LIAN_API_KEY=your_bai_lian_api_key

# 应用配置（可选，默认即可）
APP_HOST=0.0.0.0
APP_PORT=8000
APP_DEBUG=True

# 向量存储配置（可选，默认即可）
VECTOR_STORE_PATH=vector_store
UPLOAD_PATH=vector_store/uploads
```

**配置说明：**
- `ALIBABA_CLOUD_ACCESS_KEY_ID` 和 `ALIBABA_CLOUD_ACCESS_KEY_SECRET`：阿里云账号的访问密钥
- `ALIBABA_CLOUD_OSS_BUCKET`：阿里云OSS存储桶名称
- `ALIBABA_CLOUD_OSS_ENDPOINT`：阿里云OSS地域节点（如：oss-cn-hangzhou.aliyuncs.com）
- `BAI_LIAN_API_KEY`：百炼大模型API密钥

**注意事项：**
- 如果没有阿里云OSS或百炼大模型的密钥，可以不填写，系统会自动使用本地模拟实现
- 开发环境下 `APP_DEBUG` 建议设置为 `True`，生产环境设置为 `False`

#### 前端配置

前端无需额外配置，Vite已内置代理配置，自动将 `/api` 请求转发到后端。

## 🚀 运行项目

### 1. 启动后端服务

**方法一：使用批处理文件（推荐）**
直接双击运行 `启动服务器.bat` 文件，会自动：
- 激活虚拟环境
- 启动后端服务
- 显示服务运行状态

**方法二：手动运行**
```bash
# 进入后端目录
cd backend

# 激活虚拟环境
venv\Scripts\activate

# 启动服务
python -m uvicorn main:app --reload
```

**方法三：使用应用入口文件**
```bash
# 进入后端目录
cd backend

# 运行应用入口
python main.py
```

**后端服务状态检查：**
- 服务启动后，访问 http://localhost:8000 检查服务是否正常运行
- 访问 http://localhost:8000/docs 查看 Swagger API 文档
- 访问 http://localhost:8000/redoc 查看 ReDoc API 文档

**重要提示：**
- 服务绑定地址：`http://127.0.0.1:8000`
- 客户端访问地址：`http://localhost:8000`
- 请勿直接访问 `0.0.0.0:8000`，这是服务器内部绑定地址，浏览器无法正常解析

### 2. 启动前端服务

**方法一：手动运行**
```bash
# 进入前端目录
cd frontend

# 启动开发服务器
npm run dev
```

**方法二：使用VS Code调试**
1. 在VS Code中打开前端目录
2. 按下 `F5` 键或点击调试按钮
3. 选择 "Debug Vite" 选项

**前端服务状态检查：**
- 服务启动后，访问 http://localhost:3000 检查服务是否正常运行
- 前端会自动连接后端服务，无需额外配置

### 3. 访问应用

在浏览器中访问：http://localhost:3000

## 📖 使用指南

### 1. 上传文档

1. **选择文件**：点击 "点击或拖拽文件到此处上传" 区域
2. **选择文档**：选择 TXT 或 JSON 格式的健康文档
3. **上传文件**：点击 "上传文件" 按钮
4. **查看结果**：上传成功后会显示 "文件上传成功" 提示

**支持的文件格式：**
- **TXT**：纯文本健康文档
- **JSON**：结构化健康数据，如：
  ```json
  {
    "patient_id": "123456",
    "name": "张三",
    "age": 35,
    "reports": [
      {
        "date": "2024-01-01",
        "type": "体检报告",
        "content": "血压：120/80 mmHg，心率：72 次/分，一切正常。"
      }
    ]
  }
  ```

### 2. 语义检索

1. **输入关键词**：在搜索框中输入自然语言查询（如："血压"、"高血压 体检报告"）
2. **执行搜索**：点击 "搜索" 按钮或按下回车键
3. **查看结果**：
   - 搜索结果按相似度降序排列
   - 显示文档名称、相似度百分比和内容摘要
   - 支持查看完整文档内容

**搜索示例：**
- 精确搜索："张三 2024年体检"
- 模糊搜索："高血压 治疗方案"
- 自然语言："谁的血压偏高？"

### 3. 管理文档

- **查看文档**：在 "已上传文档" 列表中查看所有上传的文档
- **删除文档**：点击文档右侧的 "删除" 按钮删除文档
- **查看详情**：点击文档名称查看完整内容（支持JSON格式化显示）

## 📊 API 文档

### 主要 API 端点

| 方法 | 路径 | 功能 | 权限 |
|------|------|------|------|
| GET | / | 健康检查 | 公开 |
| POST | /api/upload | 上传健康文档 | 公开 |
| GET | /api/search | 语义检索文档（支持Metadata过滤） | 公开 |
| GET | /api/documents | 获取所有文档 | 公开 |
| DELETE | /api/documents/{id} | 删除指定文档 | 公开 |
| GET | /api/documents/{id} | 获取文档详情 | 公开 |

### API 调用示例

#### 1. 上传文档
```bash
curl -X POST "http://localhost:8000/api/upload" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@test_health_report.json"
```

#### 2. 搜索文档
```bash
curl -X GET "http://localhost:8000/api/search?query=血压&top_k=3"
```

#### 3. 获取文档列表
```bash
curl -X GET "http://localhost:8000/api/documents"
```

#### 4. 删除文档
```bash
curl -X DELETE "http://localhost:8000/api/documents/28f8e090-3ad3-4e49-b788-3303e09a11bd"
```

#### 5. 使用Metadata过滤搜索
```bash
# 按文件类型过滤
curl -X GET "http://localhost:8000/api/search?query=健康&file_type=txt"

# 按来源过滤
curl -X GET "http://localhost:8000/api/search?query=健康&source=local"

# 按文件名包含关键词过滤
curl -X GET "http://localhost:8000/api/search?query=健康&filename_contains=report"

# 复合条件过滤
curl -X GET "http://localhost:8000/api/search?query=健康&file_type=json&source=local"

# 按文件大小范围过滤
curl -X GET "http://localhost:8000/api/search?query=健康&min_size=1000&max_size=10000"

# 调整返回结果数量
curl -X GET "http://localhost:8000/api/search?query=健康&top_k=10"
```

## 🔍 故障排除

### 1. 后端常见问题

| 问题 | 解决方案 |
|------|----------|
| 端口被占用 | 1. 修改 `.env` 文件中的 `APP_PORT` 配置，改为其他端口（如8001）<br>2. 或使用命令查找并关闭占用端口的程序：<br>   - Windows: `netstat -ano | findstr :8000` 找到PID，然后 `taskkill /PID <PID> /F`<br>   - Linux/Mac: `lsof -i :8000` 找到PID，然后 `kill -9 <PID>` |
| 依赖安装失败 | 1. 使用 `pip install --upgrade pip` 升级pip<br>2. 或使用 `pip install -r requirements.txt --user` 安装到用户目录<br>3. 或使用 `pip install -r requirements.txt --no-cache-dir` 清除缓存后安装 |
| 虚拟环境激活失败 | 确保使用正确的激活命令，Windows使用 `venv\Scripts\activate`，Linux/Mac使用 `source venv/bin/activate` |
| OSS配置错误 | 1. 检查 `.env` 文件中的OSS配置，确保密钥和存储桶名称正确<br>2. 或暂时不填写OSS配置，系统会自动使用本地存储模式 |
| 服务启动失败 | 1. 查看终端输出的错误信息，根据提示修复问题<br>2. 确保Python版本 >= 3.10<br>3. 确保所有依赖已正确安装 |

### 2. 前端常见问题

| 问题 | 解决方案 |
|------|----------|
| 依赖安装失败 | 运行 `修复前端依赖.bat` 或使用cnpm安装 |
| 端口被占用 | 修改 `vite.config.js` 中的端口配置 |
| 无法连接后端 | 确保后端服务正在运行，检查代理配置 |
| 页面空白 | 清除浏览器缓存，或使用无痕模式访问 |
| 样式异常 | 重新安装依赖，或检查CSS文件是否正确 |

### 3. 网络问题

| 问题 | 解决方案 |
|------|----------|
| npm安装慢 | 使用cnpm或设置淘宝镜像：`npm config set registry https://registry.npmmirror.com` |
| API调用失败 | 检查网络连接，确保防火墙没有阻止请求 |
| OSS访问超时 | 检查OSS配置和网络连接，或使用本地存储模式 |
| 百炼API调用失败 | 检查API密钥，或使用本地向量模拟 |

## 📊 技术架构

### 系统流程

```mermaid
sequenceDiagram
    participant User as 用户
    participant Frontend as 前端(React)
    participant Backend as 后端(FastAPI)
    participant OSS as 阿里云OSS
    participant AI as 百炼大模型
    participant Vector as 向量存储
    
    User->>Frontend: 上传健康文档
    Frontend->>Backend: POST /api/upload
    Backend->>Backend: 验证文件格式
    Backend->>Backend: 解析文档内容
    Backend->>OSS: 保存文件（可选）
    Backend->>AI: 调用向量生成API
    AI-->>Backend: 返回文档向量
    Backend->>Vector: 保存向量和文档信息
    Backend-->>Frontend: 返回上传成功
    
    User->>Frontend: 输入搜索关键词
    Frontend->>Backend: GET /api/search?query=血压
    Backend->>Backend: 文本匹配搜索
    alt 文本匹配成功
        Backend-->>Frontend: 返回匹配结果
    else 无文本匹配
        Backend->>AI: 生成查询向量
        AI-->>Backend: 返回查询向量
        Backend->>Vector: 计算向量相似度
        Backend-->>Frontend: 返回向量搜索结果
    end
    Frontend-->>User: 显示搜索结果
```

### 搜索算法

系统采用 **三阶段搜索** 策略，确保搜索结果的准确性、效率和灵活性：

1. **Metadata过滤阶段**：
   - 根据用户指定的过滤条件筛选文档
   - 支持多种过滤条件：
     - 文件类型（txt, json）
     - 来源（local, oss）
     - 文件名包含关键词
     - 文件大小范围
   - 大幅减少后续处理的文档数量，提高搜索性能

2. **文本匹配阶段**：
   - 对过滤后的文档进行关键词匹配
   - 使用快速文本匹配算法，响应时间 < 10ms
   - 匹配成功直接返回结果，相似度设置为0.9

3. **向量匹配阶段**：
   - 仅在文本匹配失败时执行
   - 调用百炼大模型生成查询向量
   - 使用余弦相似度计算查询向量与文档向量的相似度
   - 结果按相似度降序排列

4. **结果优化**：
   - 限制返回结果数量（默认5个，可通过参数调整）
   - 对长文档进行内容截断（前200字符+...）
   - 显示相似度百分比，便于用户判断
   - 返回结果包含完整的元数据信息

## 🚩 注意事项

### 1. 性能优化建议

- 文档内容过长时会自动截断（前1000字符），减少向量计算开销
- 向量存储只保存完整向量，确保检索准确性
- 搜索结果限制返回前5个，提高响应速度
- 开发环境下使用 `--reload` 参数支持热重载，生产环境请移除

### 2. 安全建议

- 生产环境中建议配置 HTTPS
- 敏感数据加密存储
- 定期备份 OSS 中的文件
- 限制 API 访问频率
- 生产环境中不要将密钥直接写入代码

### 3. 部署建议

- 生产环境推荐使用 Docker 容器化部署
- 使用 Nginx 作为反向代理
- 配置域名和SSL证书
- 开启日志监控和告警
- 定期更新依赖包

## 🔮 后续规划

### 近期计划
- ✅ 优化搜索算法，提高检索准确率
- ✅ 增强错误处理，提高系统稳定性
- ✅ 完善文档管理功能
- ✅ 支持Metadata过滤搜索
- ✅ 支持更多文件格式（PDF、DOCX）

### 远期计划
- 📌 集成阿里云向量 Bucket
- 📌 添加用户认证和权限管理
- 📌 支持文档分类和标签功能
- 📌 添加搜索结果可视化
- 📌 支持多语言搜索
- 📌 部署到云端，支持公网访问
- 📌 添加文档版本控制
- 📌 支持批量上传和批量删除

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

### 开发流程
1. Fork 仓库
2. 创建特性分支：`git checkout -b feature/xxx`
3. 提交代码：`git commit -m "Add feature: xxx"`
4. 推送分支：`git push origin feature/xxx`
5. 创建 Pull Request

### 代码规范
- 遵循 PEP 8 代码风格（Python）
- 遵循 ESLint 代码风格（JavaScript/React）
- 提交信息清晰明了
- 添加必要的注释
- 确保测试通过

## 📄 许可证

本项目采用 MIT 许可证，详见 [LICENSE](LICENSE) 文件。

## 📞 联系方式

如有问题或建议，欢迎联系：

- 项目地址：https://github.com/your-repo/health-document-search
- 邮箱：hello2306@yeah.net

## 🙏 致谢

感谢以下开源项目的支持：

- [FastAPI](https://fastapi.tiangolo.com/) - 现代化的 Python Web 框架
- [React](https://react.dev/) - 用于构建用户界面的 JavaScript 库
- [Vite](https://vitejs.dev/) - 下一代前端构建工具
- [aliyun-python-sdk-oss](https://github.com/aliyun/aliyun-oss-python-sdk) - 阿里云 OSS Python SDK

---

**健康文档语义检索系统** - 让健康文档检索更智能、更高效！ 🩺💡

**版本号**: v1.0.0
**发布日期**: 2026-01-02
**开发者**: Rose
