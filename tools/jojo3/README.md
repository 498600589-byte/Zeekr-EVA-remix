# JOJO 3.0 漫画眼制作工具

[逐项回放](https://498600589-byte.github.io/Zeekr-EVA-remix/jojo3/) · [设备包](https://github.com/498600589-byte/Zeekr-EVA-remix/releases/download/jojo-motion-v3.0.0/eva-jojo-3.0.0.zip) · [安装与还原](../../表情包/JOJO漫画/安装与还原.md)

在 Windows 的本目录运行。构建工具使用 Python 3.11、Playwright Chromium、NumPy、Pillow 和系统自带的微软雅黑、Arial。安装设备包只需要 Python 标准库。

1. 从解压的设备包取出 `local/emoji/Disconnect.json`，复制到本目录。也可用同规格原版单帧，构建时会核对哈希。请勿上传整盘备份。
2. 安装依赖并渲染。首次完整构建需要几分钟，字体和浏览器版本会影响导出字节。

```powershell
python -m pip install playwright numpy pillow
python -m playwright install chromium
python -B -X utf8 build3.py --binding .\Disconnect.json
python -B -X utf8 package3.py
python -B -X utf8 preview3.py
```

- `slots3.json` 固定资源路径、方向、尺寸和原厂时间轴，001 只读保留。用 `build3.py --sample` 快速查看分镜。
- `show.js` 控制眼神、眨眼、分段和 026 闪电开场。`plates.js` 与 `ink.js` 绘制漫画眉眼、网点和字效。
- `vectorProps.js`、`tracks.py` 生成内嵌图层的 Lottie。用 `--vectors` 单独重建。`datProps.js`、`packed.py` 生成基线 JPEG 帧和 DAT 索引。用 `--raster` 单独重建。
- 完整 ZIP 在 `build/`。回放结果在 `preview/`，包括逐帧校验、循环首尾差异、动图和总览。以上命令都不写入设备。

- 生成网页时，将 FFmpeg 和 ffprobe 放在 PATH 中，执行 `python -B -X utf8 gallery3.py`。通过本地 HTTP 服务打开 `preview/gallery/`，按编号或场景回放。DAT 按原帧率转为静音 MP4，Lottie 直接读取包内文件。
- 如有离线资源盘备份，可执行 `python -B -X utf8 test_install3.py "备份目录"`。测试脚本会在临时目录内复制所需文件，检查安装、重复安装、校验失败和还原。请勿把备份提交到仓库。
