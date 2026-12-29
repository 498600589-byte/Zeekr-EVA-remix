# 胖布欧 · 龙珠篇 v1.1

**[打开表情库](https://498600589-byte.github.io/Zeekr-EVA-remix/buu/#026) · [下载设备包](https://github.com/498600589-byte/Zeekr-EVA-remix/releases/download/buu-dragon-v1.1/EVA-Buu-Dragon.zip) · [下载电脑离线画廊](https://github.com/498600589-byte/Zeekr-EVA-remix/releases/download/buu-dragon-v1.1/EVA-Buu-Dragon-Gallery.zip)**

设备包会按盘上的实际资源自动选择动画。只想看效果，可以直接打开在线表情库，或将离线画廊解压后双击 `index.html`。GitHub 的 Source code 压缩包不含设备素材。

| 想看什么 | 先试这几段 |
| --- | --- |
| 七星聚愿 | [四星球开场 · 60 fps 设计预览](https://498600589-byte.github.io/Zeekr-EVA-remix/buu/Buu-Opening-60.mp4) · [设备文件解码 · 25 fps 开机接待机](https://498600589-byte.github.io/Zeekr-EVA-remix/buu/Buu-EVA-026-004.mp4) |
| 布欧的小动作 | [偷吃巧克力](https://498600589-byte.github.io/Zeekr-EVA-remix/buu/#097) · [鼓腮喷气](https://498600589-byte.github.io/Zeekr-EVA-remix/buu/#098) · [捂嘴偷笑](https://498600589-byte.github.io/Zeekr-EVA-remix/buu/#109) |
| 龙珠里的道具 | [筋斗云迎宾](https://498600589-byte.github.io/Zeekr-EVA-remix/buu/#012) · [如意棒打鼓](https://498600589-byte.github.io/Zeekr-EVA-remix/buu/#set-061) · [雷达寻珠](https://498600589-byte.github.io/Zeekr-EVA-remix/buu/#108) · [六款同屏](https://498600589-byte.github.io/Zeekr-EVA-remix/buu/Buu-Dragon-Props.mp4) |

开机 106 帧，按 25 fps 播放约 4.24 秒。选中分段动作后，点「整段播放」可以从起手一直看到收尾。动画不带声音。

## 先检查，再安装

使用 Windows 和 Python 3.9 或更高版本，无需另外安装依赖。请停车后操作，保持供电稳定。把设备包完整解压到电脑的独立目录，先在电脑上留一份 EVA 资源盘的完整备份。不要把 local 或 variants 文件夹直接复制到车机。已经安装其他表情的车友，请先用原安装包和原备份还原。

在包含 install.py 的文件夹打开 PowerShell。下面用 H 盘作示例，使用前务必换成自己的 EVA 可移动资源盘盘符。

1. 只读检查。也可以将盘符替换成电脑上完整资源盘备份的路径。

~~~powershell
python .\install.py check H:\
~~~

2. 看到 Matched 129 resources 后，确认盘符无误，再安装。

~~~powershell
python .\install.py install H:\
~~~

安装器根据资源盘里的文件选择匹配的动画，备份原始文件和索引，写入后逐项回读。看到 Verified 129 resources 且没有报错再安全弹出、重新连接。若提示资源不一致，请停止操作并检查备份，勿强行覆盖。

3. 如需还原，保留安装时的完整解压目录和自动生成的 backup，在原目录对同一台设备执行。

~~~powershell
python .\install.py restore H:\
~~~

一台 EVA 对应一个解压目录。请勿将带有个人备份的目录发给其他人。旧包产生的备份请用旧包还原。

## 怎样匹配

安装器根据原盘的映射、文件类型、画布、帧数、关键帧区间与帧率匹配。版本号只用于记录和核对备份，不能用它推断所有设备都兼容。遇到未知或混合规格、文件损坏或校验不一致会停止。仅更换表情和索引校验值，保留绑定逻辑、机械动作、映射和固件。

设备一次使用 116 个主编号和 13 个兼容文件。001 是单帧绑定提示，其余 128 项有动画。117–129 为画廊索引。原备份没有提供的 030、094–099、106、109 由本项目补绘，设备决定实际触发。开机 106 帧，按每秒 25 帧播放约 4.24 秒。

画廊、表情对照表和 catalog.json 显示标准素材。另有 7 份同动作的备用尺寸，仅当原盘匹配时由安装器选用，不增加表情总数。两组广播各三段，标准规格为 434×500 的 45、53、15 帧，备选为 384×448 的 27、52、16 帧。初次唤醒使用 384×448 的 91 帧或 390×450 的 125 帧。


## 校验与下载

两种规格的素材分别解码了 10,109 帧和 10,107 帧。在两份资源盘副本、按车友规格构建的副本和仅更改版本标记的副本上完成检查、安装、回读与还原。混合规格测试在替换前停止。

| 文件 | SHA-256 |
| --- | --- |
| [EVA-Buu-Dragon.zip](https://github.com/498600589-byte/Zeekr-EVA-remix/releases/download/buu-dragon-v1.1/EVA-Buu-Dragon.zip) | `62c86dc789fbeb057758366a413db82fff821f4ff1d686e3f5d8ba8d75d7a686` |
| [EVA-Buu-Dragon-Gallery.zip](https://github.com/498600589-byte/Zeekr-EVA-remix/releases/download/buu-dragon-v1.1/EVA-Buu-Dragon-Gallery.zip) | `b0deadb105e6e77819a245ec2cf67829020416b00b8ac987ce3863f1ae30d1f9` |

[查看自动匹配代码](../tools/buu_pack.py) · [历史安装包与还原入口](https://github.com/498600589-byte/Zeekr-EVA-remix/releases/tag/buu-dragon-v1.0)

## English

Extract the entire device ZIP on a Windows PC with Python 3.9 or newer. Back up the original resource drive first. Replace H: in the commands above with the actual removable drive. Run check for a read-only layout check, then install. The installer chooses files by matching the device's resource layout. Unrecognized or mixed layouts stop before replacement. Keep the extracted folder with its backup and use restore from the same folder for the same device. Backups made by an earlier installer require that original installer.
