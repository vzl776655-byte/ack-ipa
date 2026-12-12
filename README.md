# ACK iOS App

把面板 `http://47.109.23.54/?k=Kq7m2Vp9x` 打包成一个真正的 iPhone App。
App 加载的是服务器上的实时页面，**以后改网页不用重装 App**。

---

## 你需要准备

- 一台 Windows 电脑（你已有）
- 一个 GitHub 账号（免费，`github.com` 注册，邮箱即可）
- 你的 Apple ID（就是登录 iCloud 那个）

---

## 第一步：把文件传到 GitHub

1. 电脑浏览器打开 `https://github.com`，注册或登录
2. 右上角 `+` → `New repository`
3. `Repository name` 填 `ack`，选 `Public`，点 `Create repository`
4. 在新仓库页面点 `uploading an existing file`（或 `Add file` → `Upload files`）
5. **把本压缩包解压后里面的所有内容拖进网页**
   - 要能看到 `.github`、`assets`、`tools`、`www`、`package.json`、`capacitor.config.json`
   - 如果 `.github` 文件夹没被拖进去，需要单独再拖一次
6. 页面下方点绿色 `Commit changes`

## 第二步：让 GitHub 帮你编译

1. 仓库顶部点 `Actions`
2. 左侧点 `Build ACK ipa`
3. 右侧点 `Run workflow` → 绿色 `Run workflow` 按钮
4. 等 10–15 分钟，页面会自己刷新出一次运行记录
5. 点进那条记录，滚到底部 `Artifacts`，下载 `ACK-ipa`
6. 解压得到一个 `ACK.ipa`

> 编译失败的话：点进失败的记录，把红色报错那段截图发我，我改。

## 第三步：装进手机

### 方式 A：TrollStore（永久，最省事）
仅当 **iOS ≤ 17.0** 可用。装好 TrollStore 后，把 `ACK.ipa` 改名为 `ACK.tipa`，用 TrollStore 打开即可安装。

### 方式 B：Sideloadly 自签（任何版本都能用，7 天有效期）
1. Windows 装 [Sideloadly](https://sideloadly.io/) 和 iTunes（微软商店版）
2. 手机连电脑，信任此电脑
3. Sideloadly 里选 `ACK.ipa`，`Apple ID` 填你的账号，点 `Start`
4. 手机上：设置 → 通用 → VPN与设备管理 → 信任你的开发者证书
5. 7 天后过期，重复第 3 步重签即可（App 数据保留）

---

## 以后要改什么

| 想改的东西 | 怎么做 |
|---|---|
| 面板的界面、功能 | 我直接改服务器，你重启 App 就是新版，**不用重装** |
| App 图标 / 名字 | 改 `assets/icon-1024.png`、`capacitor.config.json` 里的 `appName`，重新跑一次 Actions |
| 服务器 IP / 地址 | 改 `capacitor.config.json` 里 `server.url` 那一行，重新跑一次 Actions，重新装 |

---

## 这个 App 做了什么

- 全屏 WKWebView，无地址栏，直接加载你的面板
- 启动瞬间用原生 `AVAudioPlayer` 播 `boot.wav`（`tools/make_boot_wav.py` 合成的 MC 风格四音上行）——**原生音频不受网页自动播放限制，这是唯一能「打开就响」的路子**
- 允许明文 HTTP（`NSAllowsArbitraryLoads`），因为你用的是 http + 裸 IP
- 启动屏背景改成深色 `#1d1d1d`，避免白闪
- 状态栏浅色文字
- 只允许竖屏

## 目录说明

```
ack-app/
├─ capacitor.config.json      App 配置（地址、名字、图标来源都在这）
├─ package.json               Capacitor 依赖
├─ www/
│  ├─ index.html              兜底页（正常看不到）
│  └─ boot.wav                启动音（会被打进 App 包）
├─ assets/
│  └─ icon-1024.png           App 图标
├─ tools/
│  ├─ make_boot_wav.py        重新生成启动音
│  └─ patch_ios.py            CI 里自动改 Info.plist / AppDelegate / 图标
└─ .github/workflows/ios.yml  自动编译脚本
```
