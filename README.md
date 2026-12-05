# fuck-jxf

> **⚠️ 仅供学习与技术研究，请勿用于真实考勤打卡。**

针对 `jlujxf.com` 小程序的技术研究记录，内容涵盖 HTTP 接口分析、算术验证码 OCR 识别及 GitHub Actions 定时任务配置。

## 免责声明

- 本项目仅作为协议分析与自动化流程的技术研究样本，**不建议在真实考勤场景中使用**。
- 仅限用于本人拥有且有权访问的账号，严禁用于他人账号、批量操作、商业用途或任何未授权测试。
- 使用脚本产生的一切后果（包括但不限于违反所在单位/学校规定或相关条款）均由使用者本人承担，作者不承担任何责任。

---

## 一、GitHub Actions 定时运行

1. **Fork 本仓库**：点击右上角 **Fork** 复制到自己账号下（Secrets 只能配置在自己有写权限的仓库中）。
2. **启用 Actions**：进入 Fork 仓库的 **Actions** 页，点击 **I understand my workflows, go ahead and enable them**，并分别点进「自动签到」和「保活」两个 workflow 点击 **Enable workflow**。
   - GitHub 默认禁用 Fork 仓库的定时任务，且仓库 60 天无提交会自动停用 scheduled workflow；`.github/workflows/keepalive.yml` 会每月 1 日自动提交 `.keepalive` 防止停用。
3. **配置 Secrets**：进入 **Settings → Secrets and variables → Actions → New repository secret**，按下方[环境变量 / Secrets](#环境变量--secrets) 添加凭据与可选通知配置。
4. **手动测试与查看结果**：在 **Actions → 自动签到 → Run workflow** 中可手动触发（支持 `dry_run` 只走流程不提交、`force` 强制打卡），执行结果可在运行详情页的 **Summary** 查看。定时任务默认每周一北京时间 04:17 自动执行。

<details>
<summary>展开查看 GitHub 操作截图（Fork / 启用 Actions / Secrets / 手动触发）</summary>

**1. Fork 仓库**

![点击 Fork](docs/fork-1.png)
![确认创建 Fork](docs/fork-2.png)

**2. 启用 Actions 与 workflows**

![启用 Actions](docs/action-1.png)
![启用签到 workflow](docs/action-3.png)
![启用保活 workflow](docs/action-2.png)

**3. 添加 Secrets**

![进入 Secrets 设置](docs/secret-3.png)
![新建 Secret](docs/secret-2.png)
![填写 Secret](docs/secret-1.png)

**4. 手动触发与查看摘要**

![手动触发](docs/run-manually-1.png)
![查看运行日志](docs/run-manually-2.png)

</details>

### 同步上游更新

在 Fork 仓库首页点击 **Sync fork → Update branch** 即可（同步后建议确认 Actions 中的 workflow 仍处于启用状态）。

---

## 二、本地运行

```bash
uv venv --python 3.12
uv pip install -r requirements.txt

cp .env.example .env      # 填入学号、密码及可选通知配置
.venv/bin/python signin.py
```

常用参数：

```bash
python signin.py            # 执行签到
python signin.py --check    # 仅查询当天记录，不提交
python signin.py --dry-run  # 走完整流程（含取坐标），不实际提交
python signin.py --force    # 忽略「当天已有记录 / 当前在行程内」限制强制提交
```

运行规则说明：
- **坐标策略**：无需手动配置，自动复用近 30 天最近一次成功记录的坐标；若近 30 天无记录会报错退出，需先在小程序手动签到一次。
- **自动跳过**：当天已有记录或当前处于行程（请假/外出）起止日期内时，默认不重复提交并发送通知。
- **退出码**：`0` 表示脚本流程正常结束且启用的通知均发送成功（含跳过或业务拒绝）；`1` 表示登录/取坐标失败或任一通知通道发送失败（通知失败不影响已完成的签到结果）。

---

## 环境变量 / Secrets

本地写在 `.env`，CI 配在 GitHub Secrets，**变量名完全一致**（环境变量优先级高于 `.env`）。

### 必填

| 变量名 | 说明 |
|---|---|
| `JXF_USERNAME` | 登录账号（学号） |
| `JXF_PASSWORD` | 登录密码 |

### 通知开关（可选）

| 变量名 | 默认值 | 说明 |
|---|---|---|
| `JXF_NOTIFY_SUCCESS` | `true` | 成功时是否通知（可作运行心跳检测） |
| `JXF_NOTIFY_FAILURE` | `true` | 失败或跳过时是否通知 |

> 布尔值接受 `true/false`、`yes/no`、`1/0`、`on/off`（写错直接报错退出）；兼容旧变量名 `JXF_MAIL_NOTIFY_SUCCESS` / `JXF_MAIL_NOTIFY_FAILURE`。

### 通知通道 1：Portcloud Notify（可选）

在 [notify.portcloud.online](https://notify.portcloud.online) 使用 GitHub 登录，按控制台引导给对应仓库点 Star（未 Star 返回 `403 STAR_REQUIRED`），添加邮箱/ntfy 渠道并创建 API Key：

| 变量名 | 默认值 | 说明 |
|---|---|---|
| `JXF_PC_KEY` | — | API Key（形如 `pck_xxx`） |
| `JXF_PC_TO` | — | 非预设模式必填：已验证邮箱或完整 ntfy topic |
| `JXF_PC_TYPE` | `email` | 非预设模式渠道类型：`email` 或 `ntfy` |
| `JXF_PC_USE_PRESET` | `false` | 设为 `true` 时使用控制台预设，忽略 `TYPE` / `TO` |
| `JXF_PC_URL` | `https://notify.portcloud.online` | 站点地址（不带 `/api/v1`），一般无需填写 |

<details>
<summary>展开查看 Portcloud Notify 配置截图</summary>

![给仓库点 Star](docs/notify-1.png)
![添加接收邮箱](docs/notify-2.png)
![创建 API Key](docs/notify-3.png)
![填写 Portcloud Secret](docs/notify-4.png)

</details>

### 通知通道 2：SMTP 邮件（可选）

若启用 SMTP，前四项必须**同时配置**（缺一直接报错）：

| 变量名 | 默认值 | 说明 |
|---|---|---|
| `JXF_MAIL_HOST` | — | SMTP 服务器（如 `smtp.qq.com`、`smtp.163.com`） |
| `JXF_MAIL_USER` | — | 发件邮箱 |
| `JXF_MAIL_PASSWORD` | — | 邮箱**授权码**（非登录密码） |
| `JXF_MAIL_TO` | — | 收件邮箱 |
| `JXF_MAIL_PORT` | `465` | SMTP SSL 端口 |

> 两个通道可同时启用；均未配置则仅输出日志。

---

## 常见问题

- **定时任务未执行**：检查 Fork 后是否启用了 Actions、是否因长时间无活动被停用，或遇到了 GitHub Actions 平台 cron 延迟。
- **未收到通知**：确认对应开关开启、通道必填项完整（SMTP 密码须填授权码）、检查垃圾箱及 Actions 运行日志。
- **提示「今天已有记录，未提交」**：预检查生效；确认小程序已有有效记录即可忽略，若记录无效可用 `--force` 重试。
- **验证码识别失败**：默认重试 6 次，若持续失败可能是目标接口验证码格式变更。

---

## 文件说明与反馈

| 路径 | 说明 |
|---|---|
| `signin.py` | 主程序 |
| `.env.example` | 环境变量模板 |
| `requirements.txt` | Python 依赖 |
| `.github/workflows/signin.yml` | 定时执行 workflow |
| `.github/workflows/keepalive.yml` | 保活 workflow |
| `docs/` | 操作截图 |

反馈问题请提交 [Issue](https://github.com/samoyed24/fuck-jxf/issues) 或 [PR](https://github.com/samoyed24/fuck-jxf/pulls)，**提交日志前请务必移除学号、密码与坐标等个人信息**。

许可证：[WTFPL v2](LICENSE)
