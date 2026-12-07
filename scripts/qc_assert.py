"""Fact assertions on OCR of the rendered film: qc_assert.py <ocr.txt>
这是模板:复制到新项目后,必须改下面三组数据(标了「每项目必改」)。
用法:先用 qc2.py 抽帧(模式 grid + 把下面各组帧号都放进 extra),
再跑 ocr.ps1 得到 ocr.txt,最后跑本脚本。

关键教训(2026-12-07,云大项目成就卡翻车):
- 每条文案必须绑定到「它该在的那一帧」断言。整片(anywhere)搜索会被别处
  出现的同名词放行——取样帧号算错了段,「4/4」照样 PASS。
- 文案常量本身写错时,OCR 断言也会放过;断言只保证「写进片的」和「想写的」一致,
  事实核对要在写文案那一步对照官方原文做。
- OCR 在花背景上会漏字:先 Read 那一帧看图,再判断是不是渲染问题。
"""
import re
import sys

# ---------- 每项目必改 ①:禁词表(上一版带进来的错误 / 参考片学校模板残留) ----------
BANNED = ['1902', '124', '贵州', '贵大', 'GZU', 'GUIZHOU']
# ---------- 每项目必改 ②:全片任意位置必须出现的词 ----------
MUST = {'school name': '云南大学', 'english name': 'YUNNAN'}
# ---------- 每项目必改 ③:分组断言——每组给出(帧号, 该帧应有的文案片段) ----------
# 帧号取法:段起点 + 该条稳定可见后的偏移(避开淡入),flash 取起始帧+2,cards 取步进+8
GROUPS = {
    'flash': [  # 十六闪,每条一行
        (85, '私立东陆大学'), (88, '同龄'), (92, '熊庆来'), (96, '百科全书'),
    ],
    'card': [  # 校史卡,每张一张卡
        (700, '私立东陆大学'), (715, '熊庆来出任校长'),
    ],
    'hero': [  # 成就卡
        (825, '多年生稻'), (840, '十大科学突破'),
    ],
    'climax': [  # 高潮字幕
        (878, '三通道同时成像'), (909, '真彩色纪录片'),
    ],
}

txt = open(sys.argv[1], encoding='utf-8-sig').read()
parts = re.split(r'===== (\S+) =====', txt)
frames = {}
for i in range(1, len(parts) - 1, 2):
    frames[int(parts[i].split('_')[1])] = re.sub(r'\s+', '', parts[i + 1])
alltext = ''.join(frames.values())
print('ocr frames=%d chars=%d' % (len(frames), len(alltext)))

ok = True
for b in BANNED:
    hits = [n for n, t in frames.items() if b in t]
    if hits:
        ok = False
        print('FAIL banned "%s" in frames %s' % (b, hits[:8]))
for name, s in MUST.items():
    if s not in alltext:
        ok = False
        print('FAIL missing %s' % name)
for group, pairs in GROUPS.items():
    miss = [(n, s) for n, s in pairs if n not in frames or s not in frames[n]]
    print('%s: %d/%d found in their own frames%s' % (
        group, len(pairs) - len(miss), len(pairs),
        ('  MISSING ' + ' | '.join('%d:%s' % m for m in miss)) if miss else ''))
    if miss:
        ok = False
print('RESULT:', 'PASS' if ok else 'FAIL')
