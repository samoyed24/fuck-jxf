<div align="center">

<img src="docs/logo.png" alt="fuck-jxf banner" width="720" />

# fuck-jxf

**吉林大学计算机科学与技术学院「计小福」（`jlujxf.com`）自动打卡脚本**

<p align="center"><a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3.12%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python" /></a> <a href="https://github.com/samoyed24/fuck-jxf/actions/workflows/signin.yml"><img src="https://img.shields.io/github/actions/workflow/status/samoyed24/fuck-jxf/signin.yml?style=flat-square&logo=githubactions&logoColor=white&label=Auto%20Sign-in" alt="GitHub Actions" /></a> <a href="#使用第三方定时服务准时触发cron-joborg可选但强烈建议"><img src="https://img.shields.io/badge/Cron-cron--job.org-F97316?style=flat-square&logo=clockify&logoColor=white" alt="External Cron" /></a> <a href="https://github.com/samoyed24/fuck-jxf/stargazers"><img src="https://img.shields.io/github/stars/samoyed24/fuck-jxf?style=flat-square&logo=github&color=F59E0B" alt="GitHub Stars" /></a> <a href="https://github.com/samoyed24/fuck-jxf/commits/main"><img src="https://img.shields.io/github/last-commit/samoyed24/fuck-jxf?style=flat-square&logo=git&logoColor=white" alt="Last Commit" /></a> <a href="LICENSE"><img src="https://img.shields.io/badge/License-WTFPL%20v2-16A34A?style=flat-square" alt="License" /></a></p>

</div>

> **⚠️ 仅供学习与技术研究，请勿用于真实考勤打卡。**

## 免责声明

- 本项目仅作为协议分析与自动化流程的技术研究样本，**禁止在真实考勤场景中使用**。
- 仅限用于本人拥有且有权访问的账号，严禁用于他人账号、批量操作、商业用途或任何未授权测试。
- 使用脚本产生的一切后果（包括但不限于违反所在单位/学校规定或相关条款）均由使用者本人承担，作者不承担任何责任。

---

## 一、GitHub Actions 定时运行

> [!WARNING]
> **GitHub Actions 内置 `schedule` 定时并不可靠**：平台在高峰期经常出现数十分钟至数小时的调度延迟，甚至偶发丢弃任务，容易导致打卡超时。
> **强烈建议配合第三方定时服务（如 [cron-job.org](https://cron-job.org)）通过 API 准时触发**，并保留仓库默认的 `schedule`（每周一北京时间 04:17）作为兜底。脚本内置并发保护与当天记录去重（当天已有记录时静默跳过，不重复打卡也不误发通知），两者同时启用互不冲突。

1. **Fork 本仓库**：点击右上角 **Fork** 复制到自己账号下（Secrets 只能配置在自己有写权限的仓库中）。
2. **启用 Actions**：进入 Fork 仓库的 **Actions** 页，点击 **I understand my workflows, go ahead and enable them**，并分别点进「自动签到」和「保活」两个 workflow 点击 **Enable workflow**。
   - GitHub 默认禁用 Fork 仓库的定时任务，且仓库 60 天无提交会自动停用 scheduled workflow；`.github/workflows/keepalive.yml` 会每月 1 日自动提交 `.keepalive` 防止兜底定时被停用。
3. **配置 Secrets**：进入 **Settings → Secrets and variables → Actions → New repository secret**，按下方[环境变量 / Secrets](#环境变量--secrets) 添加凭据与可选通知配置。
4. **手动测试与查看结果**：在 **Actions → 自动签到 → Run workflow** 中可手动触发（支持 `dry_run` 只走流程不提交、`force` 强制打卡），执行结果可在运行详情页的 **Summary** 查看。内置兜底定时默认每周一北京时间 04:17 执行。
5. **配置外部定时服务（强烈推荐）**：完成上方测试后，按下方[使用第三方定时服务准时触发（cron-job.org）](#使用第三方定时服务准时触发cron-joborg)配置外部 API 定时触发，避免 GitHub 调度延迟导致打卡超时。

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

### 使用第三方定时服务准时触发（cron-job.org，可选但强烈建议）

通过外部定时服务调用 GitHub REST API 的 `workflow_dispatch` 接口，可以在北京时间指定时刻准时拉起签到 workflow（且不受 GitHub 60 天不活跃停用 `schedule` 的限制）。下面以免费的 [cron-job.org](https://cron-job.org) 为例，默认配置为**每周一北京时间 08:00** 执行：

#### 第一步：创建 GitHub Fine-grained PAT

1. 打开 GitHub [新建 Fine-grained Token 页面](https://github.com/settings/personal-access-tokens/new)（或右上角头像 → **Settings → Developer settings → Personal access tokens → Fine-grained tokens → Generate new token**）。
2. 按以下最小权限填写（即使泄露也无法修改代码或读取仓库 Secrets）：
   - **Token name**：任意名称，如 `fuck-jxf-cron`
   - **Expiration**：个人仓库可选 **No expiration**（省心免续期），或按安全偏好设置有效期并在到期前更新
   - **Repository access**：选择 **Only select repositories**，仅勾选自己 Fork 的 `fuck-jxf`
   - **Permissions → Repository permissions**：找到 **Actions**，设为 **Read and write**（`Metadata: Read-only` 会自动附带，其余保持默认即可）
3. 点击 **Generate token**，立即复制以 `github_pat_` 开头的明文 Token（离开页面后无法再次查看）。

#### 第二步：在 cron-job.org 注册并添加定时任务

1. 访问 [console.cron-job.org/signup](https://console.cron-job.org/signup) 注册账号并完成邮箱验证。
   - **建议使用 Gmail 等海外邮箱注册**，部分国内邮箱可能收不到激活邮件或任务失败告警邮件。
2. 登录控制台，点击 **CREATE CRONJOB**，在 **Common** 标签页填写：
   - **Title**：`fuck-jxf`
   - **URL**：`https://api.github.com/repos/<你的GitHub用户名>/fuck-jxf/actions/workflows/signin.yml/dispatches`（请务必将 `<你的GitHub用户名>` 替换为自己的 GitHub 用户名）
   - **Enable job**：保持开启
   - **Execution schedule**：选择 **Custom**，配置为每周一 **08:00**（Days of month 全选、Days of week 仅选 `Monday`、Months 全选、Hours 仅选 `8`、Minutes 仅选 `0`，底部 Crontab 表达式应显示 `0 8 * * 1`）
3. 切换到 **Advanced** 标签页填写：
   - **Time zone**：选择 `Asia/Shanghai`（切回 Common 可确认右侧 Next executions 显示为 `Asia/Shanghai` 下周一 `8:00 AM`）
   - **Request method**：选择 `POST`
   - **Headers**（点击 **+ ADD** 依次添加以下 5 项）：

     | Key | Value |
     |---|---|
     | `Authorization` | `Bearer <第一步复制的Token>`（注意 `Bearer` 后有一个空格） |
     | `Accept` | `application/vnd.github+json` |
     | `Content-Type` | `application/json` |
     | `X-GitHub-Api-Version` | `2022-11-28` |
     | `User-Agent` | `cron-job-org` |

   - **Request body**：填写 `{"ref": "main"}`
     - 如需在不实际打卡的情况下先测试连通性，测试时可临时填写 `{"ref": "main", "inputs": {"dry_run": "true"}}`，确认通过后再改回 `{"ref": "main"}`。
4. 点击右下角 **TEST RUN** 验证：返回 **`204 No Content`** 即表示 API 触发成功（注意：`204` 仅代表 GitHub 已受理并排队执行，实际签到是否成功仍请查看 GitHub Actions 运行日志或通知邮件）。
5. 确认 **Request body** 为 `{"ref": "main"}` 后点击 **CREATE** 保存，回到 **Cronjobs** 列表确认任务处于绿色启用状态且下次执行时间为下周一即可。

<details>
<summary>展开查看 GitHub PAT 与 cron-job.org 配置截图</summary>

**1. 创建 GitHub Fine-grained PAT**

![填写 Token 名称、有效期与指定仓库](docs/pat-1.png)
![设置 Actions 为 Read and write 权限](docs/pat-2.png)
![复制生成的 Token](docs/pat-3.png)

**2. 配置 cron-job.org 定时任务**

![Common 标签页配置 URL 与每周一 08:00 调度](docs/cron-1.png)
![Advanced 标签页配置 Headers、时区、POST 与 JSON Body](docs/cron-2.png)
![点击 TEST RUN 验证返回 204 No Content](docs/cron-3.png)
![保存后在 Cronjobs 列表确认任务已启用](docs/cron-4.png)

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
- **自动跳过**：当天已有记录时静默跳过（不重复提交、不发送通知，配合外部定时与内置 `schedule` 双触发使用）；当前处于行程（请假/外出）起止日期内时默认不提交并发送通知。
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

- **定时任务未执行或延迟超时**：GitHub Actions 原生 `schedule` 存在平台级延迟甚至丢弃，建议按上文配置 `cron-job.org` 等外部定时服务；同时检查 Fork 后是否启用了 Actions、是否因长时间无活动被停用，以及 PAT 是否过期（cron-job.org 返回 `401/403` 时需重新生成 PAT）。
- **未收到通知**：确认对应开关开启、通道必填项完整（SMTP 密码须填授权码）、检查垃圾箱及 Actions 运行日志；若当天已由另一个定时触发完成签到，后续重复触发会静默跳过且不再发通知。
- **需要强制补签**：当天已有记录或处于行程内时脚本默认跳过，若确认小程序记录无效需要重签，可在 GitHub Actions 手动运行并勾选 `force`（或本地加 `--force`）。
- **验证码识别失败**：默认重试 6 次，若持续失败可能是目标接口验证码格式变更。
- **其他问题**：建议优先使用 Agent（如 Codex、Antigravity、Claude Code、DeepSeek Harness 等）结合运行日志自行排障；若确认为项目代码问题，欢迎直接提交 PR。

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
