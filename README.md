# MovieTicketSystem · 影院订票管理系统

《数据库系统实践》课程设计 · 任务一。模拟真实线上影院的核心票务流程，覆盖观众端购票与影院端经营两条主线。

- 学号：8208240230
- 姓名：宋子谦
- 数据库：MySQL 8.0
- 演示端：浏览器（前后端分离 Web 应用）

---

## 技术栈

| 层次 | 选型 | 说明 |
|---|---|---|
| 前端 | Vue 3 + Vite + TypeScript | 组合式 API，类型约束 |
| 样式 | Tailwind CSS 4 | 原子化样式，统一设计令牌 |
| 组件库 | Naive UI | 主题可配置，TS 友好 |
| 状态 / 路由 | Pinia + Vue Router 4 | 登录态集中管理，路由守卫 |
| 图表 | ECharts | 票房与上座率统计 |
| 后端 | Spring Boot 3 + Java 17 | 分层架构，依赖注入 |
| 持久层 | MyBatis 3（XML Mapper） | SQL 与代码分离，便于审查 |
| 认证 | JWT + BCrypt | 无状态令牌，密码加盐哈希 |
| 接口文档 | springdoc-openapi | Swagger UI 自动生成 |
| 数据库 | MySQL 8.0（InnoDB / utf8mb4_0900_ai_ci） | 19 表（核心 16 + 卖品 3）+ 3 视图 + 4 触发器 + 2 存储过程 |

---

## 目录结构

```
MovieTicketSystem/
├── docs/                          课程文档
│   ├── 00-任务书/                  课程任务书原件
│   ├── 01-需求分析/                需求分析报告（第 10 周）
│   ├── 02-系统设计/                系统设计报告（第 11 周提交版 + 修订版）
│   ├── 03-开发指南/                开发实施指南
│   └── 04-架构规范/                架构约定与扩展指南
├── database/                      数据库脚本
│   ├── cinema_booking.sql          建库脚本（结构 + 种子数据）
│   └── refresh_demo.sql            演示数据刷新脚本
├── assets/figures/                报告插图源文件（PNG，可复用于 PPT）
│   ├── 需求分析/
│   └── 系统设计/
├── backend/                       Spring Boot 工程（待建）
└── frontend/                      Vue 3 工程（待建）
```

---

## 快速开始

> 最省事的方式：双击项目根目录的 启动程序.bat，会自动拉起后端与前端并打开浏览器。


### 1. 准备数据库

MySQL 8.0 已安装并启动（服务名 `MySQL80`），执行建库脚本：

```powershell
& "D:\mysql\MySQL Server 8.0\bin\mysql.exe" -u root -p `
  --default-character-set=utf8mb4 < database\cinema_booking.sql
```

> 脚本第一行会 `DROP DATABASE IF EXISTS cinema_booking`，重复执行会清空已有数据。

### 2. 数据过期怎么办

种子数据按执行当天生成未来 7 天的排片。如果放置几天后首页没有可买场次，不必重建库，执行刷新脚本：

```powershell
& "D:\mysql\MySQL Server 8.0\bin\mysql.exe" -u root -p `
  --default-character-set=utf8mb4 < database\refresh_demo.sql
```

该脚本会重置订单与评论，并重新生成未来 7 天的场次、6 笔覆盖各状态的样例订单。

### 3. 演示账号

| 角色 | 账号 | 密码 |
|---|---|---|
| 观众 | 13800000001 ~ 13800000005 | 123456 |
| 管理员（超级） | admin | admin123 |
| 管理员（影院） | cinema01 / cinema02 / cinema03 | admin123 |

> 密码在库中以 BCrypt 哈希存储，哈希串本身包含盐值。

### 4. 启动前后端

**后端**（需 JDK 17，工程自带 Maven Wrapper，首次运行会自动下载 Maven 与依赖）：

```powershell
cd backend
.\mvnw.cmd spring-boot:run
```

启动后：
- 接口地址 `http://localhost:8080/api/v1`
- 接口文档 `http://localhost:8080/swagger-ui.html`

**前端**（需 Node 18+）：

```powershell
cd frontend
npm install
npm run dev
```

浏览器打开 `http://localhost:5173`，用上面的演示账号登录。Vite 已配置 `/api` 代理到 8080，无需额外处理跨域。

> 若命令行报 `JAVA_HOME` 未设置，说明环境变量还没生效：关闭并重新打开终端再试。

---

## 文档导航

| 文档 | 内容 |
|---|---|
| [需求分析报告](docs/01-需求分析/) | 角色、功能清单、业务规则、实体与数据需求 |
| [系统设计报告](docs/02-系统设计/) | 架构、接口、E-R、表结构、索引与数据库对象 |
| [开发实施指南](docs/03-开发指南/) | 环境搭建、开发顺序、调试手册、答辩准备 |
| [架构与开发约定](docs/04-架构规范/ARCHITECTURE.md) | 分层规则、新增功能的固定流程、命名规范 |
| [开发交接](docs/00-项目状态/开发交接.md) | 当前进度、已定决策、踩过的坑、下一步 |
| [高并发与隐患分析](docs/00-项目状态/高并发与隐患分析.md) | 容量估算、并发风险与改造建议 |
| [开发对话记录](docs/08-对话记录/8208240230-宋子谦-开发对话记录.docx) | 45 轮完整开发对话（Word/PDF/Markdown 三版） |

---

## 开发进度

- [x] 需求分析报告
- [x] 系统设计报告（含建库脚本，已在本机 MySQL 实跑验证）
- [x] 数据库结构、视图、触发器、存储过程、测试数据
- [x] 后端工程骨架与登录鉴权（Spring Boot 3.5 + MyBatis + JWT + Swagger）
- [x] 前端工程骨架与登录页（Vue 3 + TS + Tailwind 4 + Naive UI）
- [x] 注册、个人设置、头像菜单
- [x] 影片列表与详情（只读，游客可浏览）
- [x] 场次列表与座位图（只读）
- [x] 选座下单（15 分钟锁座，超时自动释放）
- [x] 我的订单与会员成长进度
- [x] 支付（收银台、模拟渠道，积分与会员等级自动更新）
- [x] 退票申请与审核
- [x] 英文模式（界面 + 接口错误提示，中英切换）
- [x] 管理端第一批：管理员登录与后台框架
- [x] 管理端第二批：影片、影院、影厅管理（含海报上传）
- [x] 管理端第三批：排片管理（单条/批量/改价/停售）
- [x] 管理端第四批：订单管理、退票审核、取票核销、操作留痕
- [x] 管理端第五批：数据统计、用户管理、评论审核、管理员账号
- [ ] 联调、测试、演示材料

---

## 说明

本仓库为课程设计用途。资料中的影院、影片、用户等信息均为虚构，仅用于演示。
