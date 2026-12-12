"""在 CI 里对 npx cap add ios 生成的工程做三件事：
1. Info.plist：显示名 ACK、允许明文 HTTP、浅色状态栏
2. AppDelegate.swift：启动时用 AVAudioPlayer 播 public/boot.wav（不受网页自动播放限制）
3. 替换 AppIcon 为 assets/icon-1024.png，并把启动屏背景改成深色
"""
import os
import re
import glob
import shutil
import plistlib

ROOT = os.getcwd()
IOS = os.path.join(ROOT, 'ios', 'App')
APP = os.path.join(IOS, 'App')


def log(*a):
    print('[patch]', *a, flush=True)


# ---------- 1. Info.plist ----------
info = os.path.join(APP, 'Info.plist')
if os.path.exists(info):
    with open(info, 'rb') as f:
        d = plistlib.load(f)
    d['CFBundleDisplayName'] = 'ACK'
    d['CFBundleName'] = 'ACK'
    ats = d.get('NSAppTransportSecurity') or {}
    ats['NSAllowsArbitraryLoads'] = True
    ats['NSAllowsLocalNetworking'] = True
    d['NSAppTransportSecurity'] = ats
    d['UIStatusBarStyle'] = 'UIStatusBarStyleLightContent'
    d['UIViewControllerBasedStatusBarAppearance'] = False
    d['UISupportedInterfaceOrientations'] = ['UIInterfaceOrientationPortrait']
    with open(info, 'wb') as f:
        plistlib.dump(d, f)
    log('Info.plist ok')
else:
    log('Info.plist NOT FOUND at', info)

# ---------- 2. AppDelegate.swift ----------
cands = glob.glob(os.path.join(APP, 'AppDelegate.swift'))
if cands:
    p = cands[0]
    s = open(p, encoding='utf-8').read()
    if 'AVAudioPlayer' not in s:
        if 'import AVFoundation' not in s:
            s = s.replace('import Capacitor', 'import Capacitor\nimport AVFoundation', 1)
        if 'var bootPlayer' not in s:
            s = s.replace(
                'class AppDelegate: UIResponder, UIApplicationDelegate {',
                'class AppDelegate: UIResponder, UIApplicationDelegate {\n\n    var bootPlayer: AVAudioPlayer?',
                1,
            )
        hook = (
            '\n'
            '        // ACK: 原生启动音效，规避网页的自动播放限制\n'
            '        // 设为 playback 分类，静音拨片打开时依然出声\n'
            '        do {\n'
            '            try AVAudioSession.sharedInstance().setCategory(.playback, mode: .default, options: [.mixWithOthers])\n'
            '            try AVAudioSession.sharedInstance().setActive(true)\n'
            '        } catch {\n'
            '            NSLog("ACK audio session failed: \\(error)")\n'
            '        }\n'
            '        if let bp = Bundle.main.path(forResource: "boot", ofType: "wav", inDirectory: "public") {\n'
            '            do {\n'
            '                let ap = try AVAudioPlayer(contentsOf: URL(fileURLWithPath: bp))\n'
            '                ap.volume = 0.9\n'
            '                ap.prepareToPlay()\n'
            '                ap.play()\n'
            '                self.bootPlayer = ap\n'
            '            } catch {\n'
            '                NSLog("ACK boot sound failed")\n'
            '            }\n'
            '        }\n'
        )
        m = re.search(r'didFinishLaunchingWithOptions[^\{]*\{', s)
        if m:
            s = s[:m.end()] + hook + s[m.end():]
            log('AppDelegate audio hook inserted')
        else:
            log('WARN: didFinishLaunchingWithOptions not found')
    else:
        log('AppDelegate already patched')
    open(p, 'w', encoding='utf-8').write(s)
else:
    log('AppDelegate.swift NOT FOUND')

# ---------- 3. 图标 ----------
src_icon = os.path.join(ROOT, 'assets', 'icon-1024.png')
icon_dir = os.path.join(APP, 'Assets.xcassets', 'AppIcon.appiconset')
if os.path.exists(src_icon):
    os.makedirs(icon_dir, exist_ok=True)
    pngs = glob.glob(os.path.join(icon_dir, '*.png'))
    if pngs:
        for f in pngs:
            shutil.copy(src_icon, f)
        log('icon replaced x%d' % len(pngs))
    else:
        target = os.path.join(icon_dir, 'AppIcon-512@2x.png')
        shutil.copy(src_icon, target)
        with open(os.path.join(icon_dir, 'Contents.json'), 'w', encoding='utf-8') as f:
            f.write(
                '{"images":[{"filename":"AppIcon-512@2x.png","idiom":"universal",'
                '"platform":"ios","size":"1024x1024"}],'
                '"info":{"author":"xcode","version":1}}'
            )
        log('icon created')
else:
    log('assets/icon-1024.png NOT FOUND')

# ---------- 4. 启动屏底色 ----------
for ls in glob.glob(os.path.join(APP, 'Base.lproj', 'LaunchScreen.storyboard')):
    s = open(ls, encoding='utf-8').read()
    s = s.replace(
        'systemColor="systemBackgroundColor"',
        'red="0.1137" green="0.1137" blue="0.1137" alpha="1" colorSpace="custom" customColorSpace="sRGB"',
    )
    s = s.replace(
        '<color key="backgroundColor" red="1" green="1" blue="1" alpha="1" colorSpace="custom" customColorSpace="sRGB"/>',
        '<color key="backgroundColor" red="0.1137" green="0.1137" blue="0.1137" alpha="1" colorSpace="custom" customColorSpace="sRGB"/>',
    )
    open(ls, 'w', encoding='utf-8').write(s)
    log('LaunchScreen background patched')

log('done')
