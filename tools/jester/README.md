# 鬼牌戏法 · 动画源文件

在 Windows 电脑上进入本目录。需要 Python 3.10+、Playwright Chromium、Pillow、fontTools、FFmpeg 和系统自带的微软雅黑粗体。渲染尺寸、帧数和起止点保存在 spec.json。生成器不读取设备和备份。

```powershell
python -m pip install playwright pillow fonttools
python -m playwright install chromium
python vector_src/vector.py
python build.py dat
python verify.py
python gif.py
```

所有输出保存在本目录。校验器和动图导出工具复用仓库 docs/nailoong/jester/full 下的播放器。需更改状态牌时，suit-a.js 与 suit-b.js 负责牌面，stage.js 负责眼神、布景和翻牌，vector_src 负责矢量曲线。生成结果供预览和复核，不要直接写入设备。安装请选择 [经过验证的试用包](https://github.com/498600589-byte/Zeekr-EVA-remix/releases/tag/jester-v1.0)。
