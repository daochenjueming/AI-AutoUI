# 代码实现路线

此文档列举了项目所需的代码样例和组件，按优先级排列。

## 优先级 1（核心基础）

### 1.1 后端 LLM 适配器框架
**文件**：`backend/services/llm/base.py` 和具体适配器

这是 LLM 集成的核心，包括：
- 基类接口定义
- OpenAI/Azure 适配器
- Ollama/本地 HTTP 适配器
- 错误处理与回退机制
- API key 的 keyring 管理

**预计代码量**：500-800 行

**关键功能**：
```python
class BaseLLMProvider:
    async def call(prompt, model, max_tokens, temperature)
    def get_api_key()  # 从 keyring 获取
    async def test_connection()

# 各适配器实现
class OpenAIAdapter(BaseLLMProvider)
class OllamaAdapter(BaseLLMProvider)
# 等...
```

### 1.2 规则引擎
**文件**：`backend/services/rule_engine.py`

基于 JSON 规则库的轻量化判定引擎，支持：
- 关键字匹配
- 正则表达式
- 模糊匹配（Levenshtein 距离）
- 规则组合与逻辑判定
- 热加载配置文件

**预计代码量**：600-900 行

**关键函数**：
```python
class RuleEngine:
    def load_rules(rules_file)
    def evaluate(ocr_result, fields)
    def extract_issues() -> List[Issue]
    def reload_rules()  # 支持热加载
```

### 1.3 FastAPI 后端主文件
**文件**：`backend/app/main.py`

最小化 FastAPI 应用，包括：
- 初始化配置
- 中间件（日志、错误处理）
- 路由注册
- CORS 配置（允许前端调用）
- 应用启动/关闭钩子

**预计代码量**：200-300 行

**关键端点**：
```python
@app.post("/api/ocr")
@app.post("/api/extract")
@app.post("/api/llm/call")
@app.get("/api/status")
@app.post("/api/activate")
```

---

## 优先级 2（前端与集成）

### 2.1 Electron 主进程与配置
**文件**：`electron-app/main.js`

Electron 应用入口，负责：
- 主窗口创建与管理
- 后端服务启动（Python 子进程）
- IPC 通信与事件处理
- 应用生命周期管理

**预计代码量**：300-500 行

### 2.2 设置/LLM 配置面板（React 组件）
**文件**：`electron-app/src/panels/LLMConfig.jsx`

关键 UI 组件，包括：
- Provider 管理（新增/编辑/删除）
- API Key 安全存储（通过 keyring）
- 测试连接按钮
- Prompt 模板编辑器
- 配置验证与保存

**预计代码量**：400-600 行

**UI 结构**：
- Provider 列表表格
- 编辑模态框（名称、base_url、model、timeout）
- API Key 输入框（密码类型）
- 测试连接结果展示
- Prompt 模板编辑器（带变量预览）

### 2.3 激活面板（React 组件）
**文件**：`electron-app/src/panels/ActivationPanel.jsx`

一次性激活面板，支持：
- 在线激活（输入激活码）
- 离线激活（导入授权文件）
- 激活状态查询与显示
- 授权信息展示

**预计代码量**：300-450 行

---

## 优先级 3（打包与自动化）

### 3.1 打包脚本
**文件**：`scripts/build-backend.sh` 和 `scripts/build-frontend.sh`

自动化构建脚本，包括：
- PyInstaller 配置与打包后端
- electron-builder 配置与打包前端
- 资源文件整合
- 版本号管理

**预计代码量**：200-300 行（shell + JSON 配置）

### 3.2 GitHub Actions CI/CD
**文件**：`.github/workflows/build.yml`（可选）

自动化构建与发布流程（补充 Mermaid 渲染 Action）：
- 测试运行
- 打包生成
- Release 发布

---

## 优先级 4（高级功能）

### 4.1 数据库与审计模块
**文件**：`backend/services/audit_service.py`

SQLite 数据库管理与审计日志：
- 结果持久化
- 审计日志记录
- 数据导出（JSON/CSV）

**预计代码量**：400-600 行

### 4.2 激活与授权模块
**文件**：`backend/services/auth_service.py`

离线激活与授权验证：
- 机器指纹计算
- 授权文件签名验证
- 在线激活接口调用
- 本地授权状态管理

**预计代码量**：400-600 行

---

## 建议实现顺序

1. **第 1 周**：
   - LLM 适配器框架（base.py + openai_adapter.py）
   - 规则引擎基础版本
   - FastAPI 主文件与基础路由

2. **第 2 周**：
   - 完成所有 LLM 适配器（Ollama、Azure、Baidu）
   - Electron 主进程与 IPC 通信
   - LLMConfig 与 ActivationPanel 组件

3. **第 3 周**：
   - 打包脚本与配置
   - 集成测试与 bug 修复
   - 文档完善

---

## 代码质量建议

- **类型提示**：Python 使用 `typing` 模块；前端使用 PropTypes 或 TypeScript
- **测试覆盖**：后端 API 与规则引擎单元测试（pytest）
- **日志记录**：使用 Python logging；前端使用 electron-log
- **错误处理**：完整的异常捕获与用户提示
- **文档**：Docstring 与 JSDoc 注释

---

## 何时需要代码实现

你可以根据需要选择：

1. **完整代码样例**：我可以提供上述每个模块的完整实现（每个 300-800 行）
2. **代码框架与伪代码**：快速概览，便于理解架构
3. **具体问题排查**：遇到具体实现问题时，我会提供精确的代码片段

请告诉我你的优先级需求！例如：
- "先给我 LLM 适配器的完整实现"
- "需要 Electron 主进程和 IPC 通信的示例"
- "想要完整的打包脚本"
- "给出所有代码框架，我们团队来实现细节"
