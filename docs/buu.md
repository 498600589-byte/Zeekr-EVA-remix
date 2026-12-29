# 胖布欧 · 龙珠篇 v1.0

**[在线选表情](https://498600589-byte.github.io/Zeekr-EVA-remix/buu/#026) · [下载 EVA 0.0.14 设备包](https://github.com/498600589-byte/Zeekr-EVA-remix/releases/download/buu-dragon-v1.0/EVA-Buu-Dragon-0.0.14.zip) · [下载电脑离线画廊](https://github.com/498600589-byte/Zeekr-EVA-remix/releases/download/buu-dragon-v1.0/EVA-Buu-Dragon-Gallery-0.0.14.zip)**

设备包只适配资源版本 `0.0.14`。请先核对资源盘 `version.txt`，其他版本可以直接看网页或解压离线画廊，双击 `index.html`。安装请使用上方的设备包，GitHub 自动生成的 Source code 压缩包里没有设备资源。

| 想看什么 | 先试这几段 |
| --- | --- |
| 七星聚愿 | [四星球开场 · 60 fps 设计预览](https://498600589-byte.github.io/Zeekr-EVA-remix/buu/Buu-Opening-60.mp4) · [设备文件解码 · 25 fps 开机接待机](https://498600589-byte.github.io/Zeekr-EVA-remix/buu/Buu-EVA-026-004.mp4) |
| 布欧的小动作 | [偷吃巧克力](https://498600589-byte.github.io/Zeekr-EVA-remix/buu/#097) · [鼓腮喷气](https://498600589-byte.github.io/Zeekr-EVA-remix/buu/#098) · [捂嘴偷笑](https://498600589-byte.github.io/Zeekr-EVA-remix/buu/#109) |
| 龙珠里的道具 | [筋斗云迎宾](https://498600589-byte.github.io/Zeekr-EVA-remix/buu/#012) · [如意棒打鼓](https://498600589-byte.github.io/Zeekr-EVA-remix/buu/#set-061) · [雷达寻珠](https://498600589-byte.github.io/Zeekr-EVA-remix/buu/#108) · [六款同屏](https://498600589-byte.github.io/Zeekr-EVA-remix/buu/Buu-Dragon-Props.mp4) |

开机 106 帧，按 25 fps 播放约 4.24 秒。选中分段动作后，点「整段播放」可以从起手一直看到收尾。动画不带声音。

## 文件与适配

适用 Windows 和资源版本 0.0.14。为非官方角色主题。保留原厂事件、机械动作及映射，仅替换表情资源。版本号以资源盘 version.txt 内的 VERSION 为准。不要用于 0.0.16。

116 个主编号，13 个已有兼容文件。117 至 129 只在对照表和离线画廊中用作索引。原始备份缺失的 030、094 至 099、106 和 109 都有新素材，实际触发由设备负责。001 为单帧绑定提示，其余 128 项有动画。设备沿用原厂帧数、分段起点和 25 fps 时间基准。71 项为 JPEG 序列 DAT，58 项为矢量 Lottie。详见表情对照表.csv。

## 安装前

先在电脑上将本压缩包完整解压到新文件夹，不要把 local 文件夹直接覆盖到设备。先留好原资源盘的完整副本。若已安装其他主题，建议先用其对应的备份和工具还原，避免跨主题混用备份。勿在行车过程中操作。保持设备供电稳定，关闭其他可能写入的程序。

## 安装和还原

在含 install.py 的目录打开 PowerShell。需 Python 3.9 或以上版本。下方用 H 盘作示例，务必换成自己的 EVA 可移动资源盘盘符。

~~~powershell
python .\install.py install H:\
~~~

工具会检查资源版本、映射、清单和原文件校验值，在电脑的 backup 子目录备份本次涉及的原文件及索引，再写入并回读验证。若校验不符，请保留原盘和备份，检查版本及文件完整性。显示 Verified 129 resources 且无报错后，安全弹出并重新连接，先查看开机和待机，再切换听歌与主副驾动作。请为每台设备保存其独立的解压目录及 backup，切勿将带备份的文件夹分享给他人。

如需恢复，在同一台 EVA、同一解压目录、保留对应 backup 的情况下执行下方命令。确认盘符是否变化。

~~~powershell
python .\install.py restore H:\
~~~

## 离线检查

10,109 帧已逐帧解码，完整包通过清单核对。分段连接检查覆盖 15 组动作的 30 个接缝，开机为 106 帧，单帧不超过 7,400 字节。备份还原测试在电脑上的资源盘副本运行。安装包不含原车备份、固件、密钥或设备映射表。

## 校验与下载

| 文件 | SHA-256 |
| --- | --- |
| [EVA-Buu-Dragon-0.0.14.zip](https://github.com/498600589-byte/Zeekr-EVA-remix/releases/download/buu-dragon-v1.0/EVA-Buu-Dragon-0.0.14.zip) | `56de9c74fd4364bad25bbb7d3335126ea4dba7b16a20d4f9639f5598acf72cb9` |
| [EVA-Buu-Dragon-Gallery-0.0.14.zip](https://github.com/498600589-byte/Zeekr-EVA-remix/releases/download/buu-dragon-v1.0/EVA-Buu-Dragon-Gallery-0.0.14.zip) | `34d9a69d95bb362d426ecf570428f3ce7cc54e5c62d9a8897b6ec24073a46b63` |

## English

This fan-made pack supports **EVA resource version 0.0.14 only**. It covers 116 stock IDs and 13 compatibility files. The binding screen is static. The [browser gallery](https://498600589-byte.github.io/Zeekr-EVA-remix/buu/) plays the same assets used by the device package. To view offline, extract the gallery ZIP and open `index.html`.

For installation on Windows, keep a full copy of the resource drive, verify its version, extract the device ZIP, then run the installation command above in the directory containing `install.py`. Replace `H:` with the actual removable drive letter. Keep the generated `backup` folder with that copy of the installer. To roll back, use the restore command from the same folder with the same device. [Windows setup guide](eva-setup.md).
