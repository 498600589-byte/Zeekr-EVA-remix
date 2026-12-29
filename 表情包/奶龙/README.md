# 奶龙圆润版 · v2.5.1

[![圆润版开机与日常动作](../../使用说明/assets/nailoong/round251.gif)](../../使用说明/assets/nailoong/round251.gif)

[逐项看圆润版](https://498600589-byte.github.io/Zeekr-EVA-remix/round/)

从彩蛋里探头、侧耳听你说话，再到打盹，奶龙都保留了鼓起的脸颊和带高光的绿眼睛。眼皮、瞳孔和嘴角分开运动，闭眼时不会再叠出上一帧的眼白。

[敲木鱼](https://498600589-byte.github.io/Zeekr-EVA-remix/round/#076)恢复了“功德 +1”的中文提示。[俯视追光](https://498600589-byte.github.io/Zeekr-EVA-remix/round/#123)和[抬眼望星](https://498600589-byte.github.io/Zeekr-EVA-remix/round/#124)的视线已对齐。

**[下载设备包](https://github.com/498600589-byte/Zeekr-EVA-remix/releases/download/eva-nailoong-v2.5.1/eva-yellow-128-v2.5.1.zip)** · [新版动作清单](表情清单.csv) · [安装与还原](#安装与还原)

**026 开机**　彩蛋摇晃、鼓脸破壳大笑、眨眼回到待机。

116 个主编号和 13 个兼容文件，共 **129 项**。其中 128 项动态，001 绑定提示为单帧。同一动作的开始、持续和结束按各自占用的编号计数。

128 项动态中有 8 项沿用原厂提示，分别为地图导航、安全带提醒、超速提醒、疲劳提醒、分心提醒、哨兵模式、自适应巡航、红色警示。清单的“来源”列已逐项标明。

本版按设备文件回放，已逐帧检查 10,109 帧，并在两份资源盘副本上完成预检、安装、回读和还原。

## 安装与还原

适用 EVA 资源版本 **0.0.14**，仅更换表情资源。先核对资源盘根目录 `version.txt` 里的 `VERSION=0.0.14`。版本或映射不符时请停止，不要改写版本号。

1. [连接 EVA，完整备份资源盘](../../使用说明/eva-setup.md#3-back-up-the-drive)。备份放在电脑上的独立文件夹。若装过其他主题，先用原安装器和对应备份还原。
2. 在电脑上单独解压这个 ZIP。进入 `yellow` 文件夹，在 `check_pack.py` 所在位置打开 PowerShell。请使用 Python 3.10 或更新版本，把下面的 `H:\` 换成 EVA 的实际盘符。
3. 先执行只读预检。若出现版本、CRC、备份或空间错误，请保留现场和备份，停止安装。

```powershell
python check_pack.py H:\
```

预检通过后执行安装。写入期间保持连接，成功后安全弹出再重新接入。请保留整个解压目录和其中的 `backup` 文件夹，安装器只备份涉及的资源及索引。

```powershell
python family_pack.py install H:\
```

需要还原时，重新接入同一台 EVA，在上次安装的目录执行下方命令。不要混用其他设备或主题的备份。

```powershell
python family_pack.py restore H:\
```

**回退到 v2.5.0**　先用圆润版的备份还原，再单独解压 [v2.5.0 设备包](https://github.com/498600589-byte/Zeekr-EVA-remix/releases/download/eva-full-v2.5.0/eva-yellow-128.zip)，按 [旧版说明](https://github.com/498600589-byte/Zeekr-EVA-remix/blob/bddbc25b853fb8d3f0924904652e2fcc4206dd6d/表情包/奶龙/README.md) 预检并安装。[查看旧版清单](https://github.com/498600589-byte/Zeekr-EVA-remix/blob/bddbc25b853fb8d3f0924904652e2fcc4206dd6d/表情包/奶龙/表情清单.csv)。

<details>
<summary>核对本版下载文件</summary>

下载文件 `eva-yellow-128-v2.5.1.zip`

中文归档名 `奶龙-圆润版-v2.5.1-128动效-安装包.zip`

SHA-256 `5f0b2c9084be637e0c78a2fd54dc45b28f91456b33d3681ecf86ce6f9ad190b0`

</details>

<details>
<summary>核对旧版 v2.5.0 下载文件</summary>

文件名 `eva-yellow-128.zip`

SHA-256 `5656337584a5b1ee435281b5c3017e5246ecfebbe95c3ab40a52e5213a5c9fce`

</details>

<details>
<summary>历史版本 · 奶龙 · v2.4.2</summary>

[旧版画廊](https://498600589-byte.github.io/Zeekr-EVA-remix/library.html#library) · **[下载旧版设备包](https://github.com/498600589-byte/Zeekr-EVA-remix/releases/download/v2.4.2/eva-nailoong-v2.4.2.zip)** · [旧版安装说明](https://github.com/498600589-byte/Zeekr-EVA-remix/blob/739bcc4909d591adaa6d24a2844b2b89dbde3110/使用说明/nailoong/README.md) · [旧版清单](https://github.com/498600589-byte/Zeekr-EVA-remix/blob/739bcc4909d591adaa6d24a2844b2b89dbde3110/表情包/奶龙/表情清单.csv)

共 **77 项**，其中主编号 77 项，兼容文件 0 项。可动 76 项，001 绑定提示为单帧。

安装包包含 75 个表情、开机动画和待绑定画面。另有 39 个主编号与 13 个兼容文件沿用盘上原有资源。

清单按设备编号排列，同一动作的开始、持续与结束可能分别占用不同编号。安装前请备份原有资源。

文件名 `eva-nailoong-v2.4.2.zip`

SHA-256 `c3b07c95d6c3c609d3deddec884a8cddccb474abe755f8e26f4f7b5cb4bfdcd4`

</details>

[返回全部表情包](../) · [核对所有 ZIP](../数量核对.csv) · [历史发布](https://github.com/498600589-byte/Zeekr-EVA-remix/releases)
