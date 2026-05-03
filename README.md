# 废品回收站运营管理平台

## 项目简介

废品回收站运营管理平台是一个基于Python Flask + Vue.js的全栈Web应用，专门为废品回收站设计的数字化管理系统。系统覆盖从收货称重、计价付款到账务核算的全流程数字化管控，支持回收站日常经营与财务统计的全部管理场景。

## 功能特性

### 核心业务模块

1. **废品品类管理**
   - 品类档案维护
   - 基础价格设置
   - 默认杂质率配置
   - 税率设置

2. **车辆管理**
   - 车辆档案登记
   - 司机信息管理
   - 车辆皮重预设
   - 车辆类型分类

3. **过磅计量**
   - 车辆进场过磅
   - 毛重/皮重采集
   - 净重自动计算
   - 杂质扣重核算
   - 结算重量计算

4. **交易结算**
   - 按品类计价
   - 杂质扣重金额核算
   - 其他扣减项设置
   - 多种支付方式支持
   - 交易明细自动留存

5. **台账管理**
   - 收支台账自动生成
   - 会计期间管理
   - 对账功能支持
   - 财务统计报表

6. **杂质规则管理**
   - 按品类设置杂质规则
   - 按重量区间阶梯定价
   - 固定扣重/扣额设置
   - 规则优先级配置

### 硬件对接

- **磅秤接口**: 支持串口磅秤连接，自动读取重量数据
- **打印机接口**: 支持交易回单打印（PDF生成 + 系统打印）

## 技术架构

### 后端技术栈

- **框架**: Flask 3.0
- **数据库**: MySQL (SQLAlchemy ORM)
- **认证**: JWT (Flask-JWT-Extended)
- **API**: RESTful (Flask-RESTful)
- **跨域**: Flask-CORS
- **硬件对接**: pyserial (串口通信)
- **报表生成**: reportlab (PDF生成)

### 前端技术栈

- **框架**: Vue 3 (Composition API)
- **构建工具**: Vite
- **UI组件**: Element Plus
- **状态管理**: Pinia
- **路由**: Vue Router 4
- **HTTP客户端**: Axios
- **图表**: ECharts
- **日期处理**: Day.js

## 项目结构

```
50302/
├── backend/                    # 后端项目
│   ├── models/                # 数据模型
│   │   ├── __init__.py
│   │   ├── category.py        # 废品品类模型
│   │   ├── vehicle.py         # 车辆模型
│   │   ├── weight_record.py   # 过磅记录模型
│   │   ├── transaction.py     # 交易记录模型
│   │   ├── impurity_rule.py   # 杂质规则模型
│   │   ├── ledger.py          # 台账模型
│   │   └── user.py            # 用户模型
│   ├── routes/                # 路由/API
│   │   ├── __init__.py
│   │   └── api.py             # API接口定义
│   ├── utils/                 # 工具模块
│   │   ├── scale_interface.py # 磅秤接口
│   │   └── printer_interface.py # 打印机接口
│   ├── app.py                 # Flask应用入口
│   ├── config.py              # 配置文件
│   ├── init_db.py             # 数据库初始化脚本
│   ├── requirements.txt       # Python依赖
│   └── .env                   # 环境变量配置
├── frontend/                   # 前端项目
│   ├── src/
│   │   ├── api/               # API接口封装
│   │   │   ├── auth.js
│   │   │   └── index.js
│   │   ├── layouts/           # 布局组件
│   │   │   └── MainLayout.vue
│   │   ├── router/            # 路由配置
│   │   │   └── index.js
│   │   ├── stores/            # 状态管理
│   │   │   └── auth.js
│   │   ├── styles/            # 全局样式
│   │   │   └── index.scss
│   │   ├── utils/             # 工具函数
│   │   │   └── request.js
│   │   ├── views/             # 页面组件
│   │   │   ├── login/         # 登录页
│   │   │   ├── dashboard/     # 工作台
│   │   │   ├── categories/    # 品类管理
│   │   │   ├── vehicles/      # 车辆管理
│   │   │   ├── weighing/      # 过磅管理
│   │   │   ├── transaction/   # 交易结算
│   │   │   ├── ledger/        # 台账管理
│   │   │   └── impurity-rules/ # 杂质规则
│   │   ├── App.vue
│   │   └── main.js
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── start-backend.bat          # 后端启动脚本(Windows)
├── start-frontend.bat         # 前端启动脚本(Windows)
├── LICENSE
└── README.md
```

## 快速开始

### 环境准备

1. **Python 3.9+**
2. **Node.js 16+**
3. **MySQL 8.0+**

### 数据库准备

创建MySQL数据库：
```sql
CREATE DATABASE recycling_station CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

修改后端配置文件 `backend/.env`：
```env
FLASK_APP=app.py
FLASK_ENV=development
SECRET_KEY=your-secret-key-change-in-production
DATABASE_URL=mysql+pymysql://用户名:密码@localhost:3306/recycling_station
JWT_SECRET_KEY=your-jwt-secret-key-change-in-production
```

### 启动项目

#### 方式一：使用启动脚本(Windows)

1. **启动后端服务**:
   - 双击运行 `start-backend.bat`

2. **启动前端服务**:
   - 双击运行 `start-frontend.bat`

#### 方式二：手动启动

**后端**:
```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python init_db.py    # 初始化数据库
python app.py         # 启动服务
```

**前端**:
```bash
cd frontend
npm install
npm run dev
```

### 访问系统

- **前端地址**: http://localhost:3000
- **后端API**: http://localhost:5000/api
- **默认账号**: admin / admin123

## API接口文档

### 认证接口

| 接口 | 方法 | 描述 |
|------|------|------|
| `/api/auth/login` | POST | 用户登录 |
| `/api/auth/me` | GET | 获取当前用户信息 |

### 品类管理接口

| 接口 | 方法 | 描述 |
|------|------|------|
| `/api/categories` | GET | 获取品类列表 |
| `/api/categories` | POST | 创建品类 |
| `/api/categories/<id>` | GET | 获取品类详情 |
| `/api/categories/<id>` | PUT | 更新品类 |
| `/api/categories/<id>` | DELETE | 删除品类 |

### 过磅管理接口

| 接口 | 方法 | 描述 |
|------|------|------|
| `/api/weight-records` | GET | 获取过磅记录列表 |
| `/api/weight-records` | POST | 创建过磅记录 |
| `/api/weight-records/<id>/complete` | POST | 完成过磅 |

### 交易结算接口

| 接口 | 方法 | 描述 |
|------|------|------|
| `/api/transactions` | GET | 获取交易列表 |
| `/api/transactions` | POST | 创建交易 |
| `/api/transactions/<id>` | GET | 获取交易详情 |

### 台账管理接口

| 接口 | 方法 | 描述 |
|------|------|------|
| `/api/ledgers` | GET | 获取台账列表 |
| `/api/ledgers/reconcile` | POST | 对账操作 |

### 统计接口

| 接口 | 方法 | 描述 |
|------|------|------|
| `/api/statistics/dashboard` | GET | 获取工作台统计数据 |

## 数据库表结构

### 核心数据表

- **users**: 用户表
- **categories**: 废品品类表
- **vehicles**: 车辆信息表
- **weight_records**: 过磅记录表
- **transactions**: 交易记录表
- **impurity_rules**: 杂质规则表
- **ledgers**: 台账记录表

## 业务流程说明

### 收购业务流程

1. **车辆进场** → 车辆信息登记/查询
2. **毛重过磅** → 记录毛重重量
3. **卸货完成** → 车辆出站
4. **皮重过磅** → 记录皮重重量
5. **重量计算** → 自动计算净重、杂质扣重、结算重量
6. **交易结算** → 选择品类、确认价格、计算金额
7. **款项支付** → 选择支付方式、完成支付
8. **回单打印** → 打印收购凭证
9. **台账生成** → 自动生成收支台账

### 杂质扣重规则说明

系统支持灵活的杂质扣重规则配置：

1. **按品类设置**: 不同废品品类可设置不同的杂质率
2. **重量区间阶梯**: 根据重量区间设置不同的杂质率
3. **递增杂质率**: 超过一定重量后，每增加100kg额外增加杂质率
4. **固定扣重**: 支持固定重量扣减或固定金额扣减

## 硬件对接说明

### 磅秤接口

系统支持通过串口连接电子磅秤：

```python
from utils.scale_interface import init_scale, get_scale

# 初始化磅秤（模拟模式）
init_scale({'mock': True})

# 初始化磅秤（真实设备）
init_scale({'port': 'COM1', 'baudrate': 9600})

# 获取重量
scale = get_scale()
success, weight, message = scale.get_weight()
```

### 打印机接口

系统支持打印收购回单：

```python
from utils.printer_interface import init_printer, get_printer

# 初始化打印机（模拟模式，生成PDF）
init_printer({'mock': True})

# 打印交易回单
printer = get_printer()
printer.print_receipt(transaction_data)
```

## 开发说明

### 后端开发

1. 进入后端目录: `cd backend`
2. 激活虚拟环境: `venv\Scripts\activate`
3. 安装依赖: `pip install -r requirements.txt`
4. 运行开发服务器: `python app.py`
5. 数据库迁移: 使用Flask-Migrate

### 前端开发

1. 进入前端目录: `cd frontend`
2. 安装依赖: `npm install`
3. 启动开发服务器: `npm run dev`
4. 构建生产版本: `npm run build`

## 部署说明

### 后端部署

1. 安装生产依赖
2. 配置环境变量（生产环境）
3. 使用Gunicorn或uWSGI作为WSGI服务器
4. 配置Nginx反向代理

### 前端部署

1. 执行 `npm run build` 构建生产版本
2. 将 `dist` 目录部署到Web服务器
3. 配置Nginx或其他Web服务器

## 许可证

MIT License

## 联系方式

如有问题或建议，请联系项目维护者。
