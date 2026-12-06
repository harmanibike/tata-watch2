#!/usr/bin/env python3
"""Inject a small always-visible TextClock into the launcher Activity."""
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

ANDROID_NS = "{http://schemas.android.com/apk/res/android}"

CLOCK_SMALI = r'''.class public Lcom/harmanibike/tatawatch/ClockInstaller;
.super Ljava/lang/Object;

.method public static install(Landroid/app/Activity;)V
    .locals 5

    new-instance v0, Landroid/widget/TextClock;
    invoke-direct {v0, p0}, Landroid/widget/TextClock;-><init>(Landroid/content/Context;)V

    const-string v1, "HH:mm:ss"
    invoke-virtual {v0, v1}, Landroid/widget/TextClock;->setFormat24Hour(Ljava/lang/CharSequence;)V
    invoke-virtual {v0, v1}, Landroid/widget/TextClock;->setFormat12Hour(Ljava/lang/CharSequence;)V

    const/high16 v1, 0x41a00000    # 20.0f
    invoke-virtual {v0, v1}, Landroid/widget/TextClock;->setTextSize(F)V

    const v1, -0x1
    invoke-virtual {v0, v1}, Landroid/widget/TextClock;->setTextColor(I)V

    const v1, 0x66000000
    invoke-virtual {v0, v1}, Landroid/widget/TextClock;->setBackgroundColor(I)V

    new-instance v1, Landroid/widget/FrameLayout$LayoutParams;
    const/4 v2, -0x2
    invoke-direct {v1, v2, v2}, Landroid/widget/FrameLayout$LayoutParams;-><init>(II)V
    const/16 v2, 0x35
    iput v2, v1, Landroid/widget/FrameLayout$LayoutParams;->gravity:I
    const/16 v2, 0x10
    invoke-virtual {v1, v2, v2, v2, v2}, Landroid/view/ViewGroup$MarginLayoutParams;->setMargins(IIII)V

    invoke-virtual {p0}, Landroid/app/Activity;->getWindow()Landroid/view/Window;
    move-result-object v2
    invoke-virtual {v2}, Landroid/view/Window;->getDecorView()Landroid/view/View;
    move-result-object v3
    check-cast v3, Landroid/view/ViewGroup;
    invoke-virtual {v3, v0, v1}, Landroid/view/ViewGroup;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V
    return-void
.end method
'''

def launcher_activity(manifest: Path) -> str:
    root = ET.parse(manifest).getroot()
    for app in root.findall("application"):
        for activity in list(app):
            if activity.tag.rsplit('}', 1)[-1] not in ('activity', 'activity-alias'):
                continue
            has_main = False
            has_launcher = False
            for f in activity.findall('intent-filter'):
                actions = [x.get(ANDROID_NS+'name') for x in f.findall('action')]
                cats = [x.get(ANDROID_NS+'name') for x in f.findall('category')]
                has_main |= 'android.intent.action.MAIN' in actions
                has_launcher |= 'android.intent.category.LAUNCHER' in cats
            if has_main and has_launcher:
                name = activity.get(ANDROID_NS+'name')
                if name.startswith('.'):
                    pkg = root.get(ANDROID_NS+'package')
                    name = pkg + name
                elif '.' not in name:
                    name = root.get(ANDROID_NS+'package') + '.' + name
                return name
    raise RuntimeError('Launcher activity tidak ditemukan')

def smali_path(decoded: Path, fqcn: str) -> Path:
    rel = Path(*fqcn.split('.')).with_suffix('.smali')
    candidates = list(decoded.glob('smali*/' + str(rel)))
    if not candidates:
        raise RuntimeError(f'Smali launcher tidak ditemukan: {rel}')
    return candidates[0]

def inject(activity: Path) -> None:
    text = activity.read_text(encoding='utf-8')
    method = re.search(r'(?m)^\.method[^\n]* onCreate\(Landroid/os/Bundle;\)V\n(?P<body>.*?)(?=^\.end method)', text, re.S)
    if not method:
        raise RuntimeError(f'onCreate(Bundle) tidak ditemukan di {activity}')
    body = method.group('body')
    if 'ClockInstaller;->install' in body:
        return
    m = re.search(r'(?m)^\s+\.(?:locals|registers)\s+\d+\s*$', body)
    if not m:
        raise RuntimeError('locals/registers onCreate tidak ditemukan')
    insertion = '\n    invoke-static {p0}, Lcom/harmanibike/tatawatch/ClockInstaller;->install(Landroid/app/Activity;)V\n'
    start = method.start('body') + m.end()
    text = text[:start] + insertion + text[start:]
    activity.write_text(text, encoding='utf-8')

def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit('usage: inject_clock.py <decoded-apk-dir>')
    decoded = Path(sys.argv[1]).resolve()
    manifest = decoded / 'AndroidManifest.xml'
    fqcn = launcher_activity(manifest)
    target = smali_path(decoded, fqcn)
    out = decoded / 'smali' / 'com' / 'harmanibike' / 'tatawatch' / 'ClockInstaller.smali'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(CLOCK_SMALI, encoding='utf-8')
    inject(target)
    print(f'Injected TextClock into {fqcn} ({target})')

if __name__ == '__main__':
    main()
