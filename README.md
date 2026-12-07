# campus-promo-remake

高校快剪宣传片复刻技能——给一个抖音参考片 + 目标学校,复刻一支同手法、事实无误、素材可溯源的宣传片。

从真实项目蒸馏而来:复刻抖音@土土寸「贵州大学·反重力」手法制作云南大学宣传片,三版迭代(v1 版式靠猜有事实错 → v2 逐帧看参考片重排并纠错 → v3 科研场景全部换成可溯源实景),全部验收通过后把管线固化成本技能。

## 它做什么

输入:参考片链接(或本地文件)+ 学校名。
输出:同结构同手法的成片(1920×1080 / 30fps,Remotion 工程)+ 四份文档(风格拆解报告 / 分镜表含事实与照片出处 / 交付说明 / 旧版备份)。

六阶段:**参考片破解 → 母版对齐 → 事实核实 → 素材收集 → Remotion 工程 → 验收交付**。详细流程见 [references/pipeline.md](references/pipeline.md)。

## 安装(ZCode / Claude Code 类 agent 环境)

把整个文件夹复制到技能目录即可:

```bash
# Windows
cp -r campus-promo-remake ~/.zcode/skills/
# macOS / Linux
cp -r campus-promo-remake ~/.codex/skills/   # 或对应的 skills 目录
```

之后对 agent 说「复刻 XX 大学宣传片,参考这个抖音链接」即可触发;也可显式调用 `$campus-promo-remake`。

配套(可选):母版素材技能 `tsinghua-promo-prompts`(清华 v4 成片 + 复刻手册),提供 17 段分镜的既定边界;没有它本技能也能跑,改为按逐帧拆解结果自定母版。

## 自带脚本(scripts/)

| 脚本 | 用途 |
| --- | --- |
| `qc2.py` | 精确抽帧(fps/总帧数自动从流读)+ 流信息 + 帧差切点检测 |
| `ocr.ps1` | WinRT OCR(zh-Hans-CN),零依赖,还原成片/参考片字幕 |
| `qc_assert.py` | 文案断言模板:禁词表 + **每条文案绑定到帧号**(模板,每项目必改三组数据) |
| `sheet.py` / `pick.py` / `contact.py` | 缩略图表三种拼法(网格 / 挑帧 / 跨目录候选对比) |
| `imgurls.py` | 列出网页里的图片地址 + 图说(找官方原图用) |
| `fetch.py` | 下载图片并报告像素尺寸 |
| `stills.mjs` | Remotion 批量静帧(复制到工程 `tools/` 下,`--comp` 指定 composition id) |

环境要求:Python 经 `uv` 调用(如 `uv run --no-project --with pillow python -I -X utf8`);ffmpeg/ffprobe 用 Remotion 自带的精简版即可;`qc2.py` 顶部两个路径按机器改。

## 踩过的坑(写进了技能,别再踩)

- **先逐帧看参考画面再定版式**——只凭 OCR 文字和手册做,版式全靠猜,还会把参考片学校的年份当目标学校的。
- **Remotion `<Sequence>` 内 `useCurrentFrame()` 是局部帧**,混用全局帧号 spring/interpolate 全算负数。
- **精确抽帧目标时间写在帧 pts 之前**(`-ss n/fps-0.0005`);写 `+` 抽到的是下一帧,且抽不出最后一帧。
- **QC 要读回内容**,且每条文案绑定它该在的帧;整片搜索会被别处出现的同名词放行。
- **素材贴「实景/示意图」标签前先查来源**,拿不准就像素比对。

## License

[MIT](LICENSE)
