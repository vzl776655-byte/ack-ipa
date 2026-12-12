# ACK

iOS 原生壳，用于把自建面板装成主屏 App。启动瞬间由 `AVAudioPlayer` 播放载入音（网页 PWA 做不到，iOS 冷启动禁自动播放）。

## 结构

```
capacitor.config.json   壳配置；server.url 由 CI 用 secret 注入，仓库里不含真实地址
www/index.html          连不上时的兜底页（重试按钮只 reload）
www/boot.wav            启动音，纯标准库合成
assets/icon-1024.png    App 图标
tools/patch_ios.py      CI 内改 Info.plist / AppDelegate / 图标 / 启动屏
.github/workflows/ios.yml  macOS runner 编译未签名 ipa
```

## 编译

仓库设置里加一个 Actions secret：

| Name | Value |
|---|---|
| `ACK_URL` | 面板完整地址（含查询参数） |

然后 `Actions → Build ACK ipa → Run workflow`，约 10–15 分钟，产物在 `Artifacts / ACK-ipa`。

## 安装

- iOS ≤ 17.0：TrollStore，把 `ACK.ipa` 改名为 `ACK.tipa` 直接装，永久有效
- iOS > 17.0：Sideloadly 自签，7 天有效，到期重签（不丢数据）

## 说明

壳只做两件事：全屏加载远端面板 + 启动播一声。面板内容改了不用重装，重启 App 即生效。
