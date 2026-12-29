# 大眼猫 · v2.5.0

**[下载设备包](https://github.com/498600589-byte/Zeekr-EVA-remix/releases/download/eva-full-v2.5.0/eva-cat-128.zip)** · [新版动作清单](表情清单.csv) · [安装与还原](#安装与还原)

**026 开机**　毛线球滚过，胡须展开，大眼猫探头撒娇。

116 个主编号和 13 个兼容文件，共 **129 项**。其中 128 项动态，001 绑定提示为单帧。同一动作的开始、持续和结束按各自占用的编号计数。

想看猫咪撒娇，可以从 023 玩球、032 洗脸、044 吃鱼和 077 求摸摸看起。

历史画廊展示的是旧版动作。本版各位置的内容请查看上方新版清单。

## 安装与还原

适用 EVA 资源版本 **0.0.14**，仅更换表情资源。先核对资源盘根目录 `version.txt` 里的 `VERSION=0.0.14`。版本或映射不符时请停止，不要改写版本号。

1. [连接 EVA，完整备份资源盘](../../使用说明/eva-setup.md#3-back-up-the-drive)。备份放在电脑上的独立文件夹。若装过其他主题，先用原安装器和对应备份还原。
2. 在电脑上单独解压这个 ZIP。进入 `cat` 文件夹，在 `check_pack.py` 所在位置打开 PowerShell。请使用 Python 3.10 或更新版本，把下面的 `H:\` 换成 EVA 的实际盘符。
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

本版已完成离线逐帧检查，并在两份资源盘副本上核对了预检、安装、回读与还原。

<details>
<summary>核对本版下载文件</summary>

下载文件 `eva-cat-128.zip`

中文归档名 `大眼猫-v2.5.0-128动效-安装包.zip`

SHA-256 `2cf77948587ab031de313118ebd8796e68a5b2ae3ce32b82b8f803f332f5485f`

</details>

<details>
<summary>历史版本 · 大眼猫 · v2.3.1</summary>

[旧版画廊](https://498600589-byte.github.io/Zeekr-EVA-remix/kitten/) · **[下载旧版设备包](https://github.com/498600589-byte/Zeekr-EVA-remix/releases/download/v2.3.1/eva-kitten-v2.3.1.zip)** · [旧版安装说明](https://github.com/498600589-byte/Zeekr-EVA-remix/blob/739bcc4909d591adaa6d24a2844b2b89dbde3110/使用说明/family-v2.3.md) · [旧版清单](https://github.com/498600589-byte/Zeekr-EVA-remix/blob/739bcc4909d591adaa6d24a2844b2b89dbde3110/表情包/大眼猫/表情清单.csv)

共 **8 项**，其中主编号 8 项，兼容文件 0 项。可动 8 项。

吃鱼、玩球、洗脸、蹭蹭、求摸摸、害羞、打盹和贴贴。清单同时列出原厂触发场景和对应的猫咪动作。

清单按设备编号排列，同一动作的开始、持续与结束可能分别占用不同编号。安装前请备份原有资源。

文件名 `eva-kitten-v2.3.1.zip`

SHA-256 `8b016127b21bac5135385b680b8ebdb5edf0837906d067fd4f897e23d6e7bed3`

</details>

[返回全部表情包](../) · [核对所有 ZIP](../数量核对.csv) · [历史发布](https://github.com/498600589-byte/Zeekr-EVA-remix/releases)
