# EVA 夜巡 v1.0

[在线预览](https://498600589-byte.github.io/Zeekr-EVA-remix/night/#26) · [手势筛选](https://498600589-byte.github.io/Zeekr-EVA-remix/night/?hands=1#12) · [迎宾和拜拜前后对比](https://498600589-byte.github.io/Zeekr-EVA-remix/night/hands-compare.mp4) · [下载试用包](https://github.com/498600589-byte/Zeekr-EVA-remix/releases/download/night-v1.0/eva-night-full.zip)

这套表情从 27 款极氪 001 DC 联名款汲取灵感，保留 EVA 的眼神，用黑底、金色描边和飞蝠烘托情绪。由车友独立制作，与极氪及 DC 无官方合作关系。

| 动作 | 看点 |
| --- | --- |
| [012 主驾迎宾](https://498600589-byte.github.io/Zeekr-EVA-remix/night/#12) · [013 副驾迎宾](https://498600589-byte.github.io/Zeekr-EVA-remix/night/#13) · [014 拜拜](https://498600589-byte.github.io/Zeekr-EVA-remix/night/#14) | 两次慢挥、换边眨眼、快速挥别，手腕带动指尖 |
| [026 开机](https://498600589-byte.github.io/Zeekr-EVA-remix/night/#26) | 飞蝠聚拢成徽记，双眼亮起 |
| [051 卖萌](https://498600589-byte.github.io/Zeekr-EVA-remix/night/#51) · [052 害羞](https://498600589-byte.github.io/Zeekr-EVA-remix/night/#52) | 两手比心、分指捂脸和偷瞄 |
| [083 星光](https://498600589-byte.github.io/Zeekr-EVA-remix/night/#83) · [104 抱心](https://498600589-byte.github.io/Zeekr-EVA-remix/night/#104) | 指尖点亮星光，两手环抱跳动的红心 |

## Night Edition

This unofficial fan pack for EVA resource version 0.0.14 includes 116 mapped entries plus 13 compatibility files. Watch the startup animation and filter the gallery to see the 43 hand gestures. The package passed offline checks only. Playback on hardware is unverified. Keep the automatic backup and follow the [setup guide](eva-setup.md).

ZIP SHA-256 `506978acc8011d8ed059dcdbba58b47a3af6821185aaa69ebbda5d377b0973dd`


主表的 116 个编号逐项对应设备资源。目录附加的 117 至 129 是兼容文件的预览编号，不会向原厂映射表添加新编号。眼睛、道具和金色飞蝠都已写进实际表情文件，未添加头部或耳朵。开机资源 026 自带蝠群登场。

共 58 个纯矢量 Lottie 和 71 个 JPEG 帧序列。001 未连接沿用原厂单帧，保留“请在极+/极物完成绑定”。原厂缺失的 030、094 至 099、106 和 109 按后续资源盘规格制作，缺少原厂动作依据的编号按原创补位处理。

## 手势更新

本轮重绘了 39 项主表情和 4 项兼容资源。主驾迎宾舒展五指，副驾迎宾从另一侧挥手眨眼，拜拜加快摆腕。捂脸、比心、搓手、托光球、指星和拿道具分别配了手势。目录里带有 `"hands":true` 的条目可按手势筛选。

## 预览与实机差别

- 画廊直接播放包内文件。“每三轮变身”由网页播放器安排，设备端按原有触发和时长播放，开机以外没有跨动作计数器。
- DAT 保留文件尺寸和帧数，网页按每秒 25 帧预览。Lottie 保留源文件的起止帧、画布和帧率。
- 本包只替换表情素材并同步资源清单。驾驶提示有新图形，未验证真实车辆的提示效果。两个温度告警静态图、绑定逻辑、电机、固件和原厂映射均不改动。
- 已做离线逐帧检查和资源盘副本安装还原测试。实机解码、待机及车内触发尚未验证。

## 安装与还原

解压到电脑上的单独目录，保留完整目录。Windows 需 Python 3.9 或以上。在 install.py 所在目录打开 PowerShell。下面以 H 盘为例，使用前核对实际 EVA 可移动盘盘符。请在车辆停稳后操作。

```powershell
python .\install.py install H:\
```

程序会核对版本、映射、资源校验值和可用空间，先在本目录的 backup 文件夹保存当前文件及清单，再逐项写入并回读。等程序完全结束后再安全弹出、断电重连。请保留这份备份和对应的安装包。若播放有异常，重新接入资源盘并在同一目录还原。

```powershell
python .\install.py restore H:\
```

请勿将 local 文件夹直接覆盖到设备。手工覆盖会漏掉资源清单校验更新。还原操作恢复的是安装前的状态。
