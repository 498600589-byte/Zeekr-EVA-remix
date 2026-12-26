# 鬼牌戏法 v1.0

[进入画廊](https://498600589-byte.github.io/Zeekr-EVA-remix/jester/full/#26) · [下载 ZIP](https://github.com/498600589-byte/Zeekr-EVA-remix/releases/download/jester-v1.0/eva-jester-full.zip) · [全部表情缩略图](nailoong/jester/full/contact.jpg) · [生成器](../tools/jester) · [检查记录](nailoong/jester/full/validation.json)

| 场景 | 动作 |
| --- | --- |
| [听歌](https://498600589-byte.github.io/Zeekr-EVA-remix/jester/full/#set-58) · [萨克斯](https://498600589-byte.github.io/Zeekr-EVA-remix/jester/full/#set-18) · [打鼓](https://498600589-byte.github.io/Zeekr-EVA-remix/jester/full/#set-61) | 纸牌翻到正面，耳机、按键或鼓槌开始动作，结束后收牌。 |
| [主驾](https://498600589-byte.github.io/Zeekr-EVA-remix/jester/full/#set-6) · [副驾](https://498600589-byte.github.io/Zeekr-EVA-remix/jester/full/#set-9) | 眼神和话筒朝向驾驶者或副驾，声纹随聆听起落。 |
| [开机](https://498600589-byte.github.io/Zeekr-EVA-remix/jester/full/#26) · [眨眼](https://498600589-byte.github.io/Zeekr-EVA-remix/jester/full/#4) · [睡觉](https://498600589-byte.github.io/Zeekr-EVA-remix/jester/full/#24) | 金铃帽登场，待机时轻眨眼，困了翻出月牙牌。 |
| [充电](https://498600589-byte.github.io/Zeekr-EVA-remix/jester/full/#set-33) · [充电完成](https://498600589-byte.github.io/Zeekr-EVA-remix/jester/full/#36) | 电量逐格变化，完成时显示勾号。 |

预览画廊读取安装包里的表情文件。「整段连播」可连续查看起手、持续和收尾。旧版 [六幕试妆](https://498600589-byte.github.io/Zeekr-EVA-remix/jester/) 保留了原始 5 秒登场演示。设备版按原厂 106 帧适配开机，按每秒 25 帧预览约 4.24 秒。

## 发布检查

共解码 10,109 帧，未检出全黑帧，129 个文件的画面序列均不相同。已对两套资源盘副本执行安装、回读和还原，并比对文件。离线检查无法确认设备端的播放流畅度或触发时机。

ZIP SHA-256 `48c703b5b0f713d98facdc6325410c2f4a3c7d1e10eb2e8053fbc7b7eec4477b`

## EVA 0.0.14 试用包

116 个主编号和 13 个兼容文件。117 到 129 是画廊为了查找而加的顺序号，不会改写设备编号。共 58 份矢量动画和 71 份 JPEG 帧序列。001 是原厂单帧绑定提示，026 开机为 106 帧的鬼牌登场。其余动作按原资源规格制作。动画不带声音。

## 适配范围

- 原厂备份里有 107 个编号能找到素材。030、094 至 099、106、109 采用后续资源盘中的文件规格，画面由本项目补绘。未确认的编号不代表已知车辆功能。
- 播放器以每秒 25 帧预览帧序列。在线连播方便检查过渡，车内触发顺序由 EVA 决定。本包仅替换表情和相应资源清单校验值，保留设备映射、固件、电机与温度告警图。
- 已在电脑逐帧解码检查。未在实体 EVA 上验证开机、待机、提示和资源占用。

## Windows 安装与回退

将整个 ZIP 完整解压到电脑目录，保留原目录结构。需 Windows 和 Python 3.9 或以上。请停车后接入 EVA，在电脑上核对资源盘盘符。以下以 H 盘为例。在解压后含有 install.py 的文件夹打开 PowerShell。

```powershell
python .\install.py install H:\
```

脚本会核对版本、映射、现有文件的校验值和空间，先保存原始资源到电脑的 backup 目录，再逐一写入并回读。请保留此目录和对应安装包，不要直接覆盖设备上的 local 文件夹。遇到不匹配提示请停止操作。等待命令结束，再安全弹出并重新连接。

如需恢复安装前状态，在同一目录、保留原备份的情况下运行下方命令。

```powershell
python .\install.py restore H:\
```

## English

Fan-made trial pack for EVA resources 0.0.14 only. The 116 primary entries and 13 compatibility files retain the existing map. Nine missing entries use later file specifications and original artwork. The unpaired prompt is a single frame. Playback on physical hardware has not been verified.

Extract the ZIP on your PC. With Windows and Python 3.9+, open PowerShell next to install.py. Substitute your verified removable EVA drive for H: in the commands above. Keep this folder and its automatic backup for recovery. Do not copy the local folder manually.
