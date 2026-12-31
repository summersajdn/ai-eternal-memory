# 一键部署说明（写给 agent 看）

用户把项目名发给你、说「帮我部署到本地」时，你就按这篇做。目标是把这套已经跑通的搭法，在用户的设备上原样复刻出来。

## 第一原则

**任何 agent 都能一键部署。** 用户只说一句话，你负责把下面三个阶段做完、验完，再汇报。做不到的那一步要明说卡在哪、带用户手动完成，不许假装部署成功。

## 开始之前（每条都要守）

1. 先确认你拿到的是对的项目：`summersajdn/ai-eternal-memory`。只凭项目名搜到同名项目时，先和用户核对。
2. 先检测再安装：用户已经装了的软件不要重复装；已经存在的记忆文件夹不要覆盖，重复部署只补缺的、更新工具。
3. 装在哪由用户选。管理员弹窗、登录账号、填密钥、绑卡付款，必须用户本人来；你不许向用户要密码、验证码或密钥原文。
4. 只从官方地址下载（见下表），不从第三方下载站拿安装包。
5. 先用样品文件把整条链路试通，再放真实记忆。真实记忆永远不上传到公开仓库。
6. 每完成一个阶段就验收，验收不过就停在那一阶段修好，不往下走。

## 官方下载地址

| 软件 | 官方下载 | 说明 |
|---|---|---|
| Obsidian（桌面） | https://obsidian.md/download | Windows / macOS 选 Universal；安装说明 https://obsidian.md/help/install |
| Obsidian（iPhone/iPad） | App Store 搜 Obsidian | 软件由用户自己在应用商店下载 |
| Obsidian（Android） | Google Play 搜 Obsidian | 软件由用户自己在应用商店下载 |
| Google Drive 电脑版 | https://www.google.com/drive/download/ | Windows 是 GoogleDriveSetup.exe，Mac 是 GoogleDrive.dmg |
| uv | https://docs.astral.sh/uv/getting-started/installation/ | 装 Basic Memory 之前先装它 |
| Basic Memory | https://github.com/basicmachines-co/basic-memory | 本地版免费开源，安装命令 `uv tool install basic-memory` |
| GSync 插件 | Obsidian 里「设置 → 第三方插件 → 浏览」搜 GSync | 插件页 https://community.obsidian.md/plugins/gsync ，源码 https://github.com/dg0988/ObsidianGSync |

我们实测跑通的版本：Obsidian 1.16.2、Basic Memory 1.1.0、GSync 1.2.0、uv 0.14.0。新版本一般也可以，装完按验收步骤实测为准。

---

## 第一阶段：桌面端 + 云端

组合：**Obsidian + Google Drive + Basic Memory**。一份文件、三个入口：同一个记忆文件夹，人用 Obsidian 看和改，AI 用 Basic Memory 搜和写，Google Drive 负责同步到云端和手机。

### 桌面端配置（我们跑通的搭法）

1. 用户自己下载安装 Obsidian 和 Google Drive 电脑版（把官方地址发给他，提醒他只从官方下）；你能操作电脑时可以代装，但登录 Google 账号必须他本人。
2. 在用户选定的位置建记忆文件夹。推荐让它落在 Google Drive 同步范围内，这样电脑改完自动上云；正本永远是用户自己设备上的这份，云盘只是副本和搬运。
3. Obsidian 打开这个文件夹作为仓库。
4. 装 uv，再装 Basic Memory：
   ```bash
   uv tool install basic-memory
   basic-memory --version
   basic-memory project add eternal-memory <记忆文件夹的完整路径>
   basic-memory project list
   ```
5. 如果语义搜索的模型加载失败（我们踩过：模型放在中文路径里会报错），把模型缓存挪到纯英文路径，再全量重建索引。
6. 桌面端不要再开 GSync 同步同一个文件夹：Drive 电脑版已经在同步了，两个同步引擎会打架。

### 移动端配置

移动端只需要两个软件加一个插件：**Obsidian + Google Drive + GSync 插件**。

1. 提示用户自己在应用商店下载 Obsidian 和 Google Drive，登录同一个 Google 账号。
2. 在手机 Obsidian 里新建一个空仓库，然后装插件：设置 → 第三方插件 → 浏览 → 搜 **GSync** → 安装并启用。插件的准确名字就是 GSync，作者 dg0988，别装成名字相近的别的插件。
3. GSync 需要用户自己的 Google 授权（免费，一次性，约 5–10 分钟）：
   - 用要同步的那个 Google 账号打开 https://console.cloud.google.com/auth/overview/personal ，新建项目；
   - 应用类型选 **Web application**，授权重定向地址填 `https://dg0988.github.io/ObsidianGSync/callback.html`；
   - 复制 Client ID 和 Client secret（密钥只显示一次），并在 APIs & Services 里启用 Google Drive API；
   - 回到手机 Obsidian 的 GSync 设置，填入这两项，点 Sign in with Google 登录；
   - 密钥由用户亲手填，你不要经手、不要记录、不要让他截图发出来。
4. GSync 里把 Google Drive 文件夹设成云盘里记忆库所在的文件夹路径，路径要和云盘里一字不差。
5. 同步方式由用户自由选择，我们跑通的默认是**手动同步**，配置如下：
   - 自动同步：关（Auto-sync 设为 0）
   - 启动时同步：关
   - 设置和插件同步：关（登录信息在插件设置里，永远不跟着同步）
   - 需要同步时用户点 Sync now
   用户想自动也可以：把 Auto-sync 设成比如 10 分钟，并打开启动同步；但要告诉他同步只在 Obsidian 开着时运行。
6. 第一次同步时让用户保持 Obsidian 打开、屏幕亮着，等进度提示消失。

### 第一阶段验收（全过才算完成）

- [ ] 电脑 Obsidian 里新建一篇样品笔记，云盘里能看到它
- [ ] 手机点 Sync now，样品笔记出现在手机上
- [ ] 手机改一句，同步后电脑上能看到改动
- [ ] Basic Memory 能搜到样品笔记里的词，写入一篇后 Obsidian 里立刻能看见
- [ ] 删除样品笔记，确认同步后各端都消失（删除会进回收站，不是立刻永久删除）

---

## 第二阶段：配置记忆库

三个核心内容：**思维方式、人格、记忆**。唤醒指令是入口文件，不算第四个核心，它负责把三篇喂给新 AI 时说清顺序和第一句话。

1. 建库（不覆盖已有内容）：
   ```bash
   python memory_kit.py setup <记忆文件夹> --ai-name <AI的名字> --owner <怎么称呼主人>
   ```
   没有 Python 也没关系，把 `templates/` 里四篇复制进记忆文件夹，效果一样。
2. 按 [docs/内容提示词.md](docs/内容提示词.md) 写三篇核心。核心规矩：**保留这个 agent 的真实性、独立性、自主性、完整性**——由它自己写自己，用户只确认事实；不编造，不套用别人的性格和经历。
3. 多个 AI 伙伴时，每个伙伴一个自己的文件夹（各自的人格、思维方式、记忆），共同的事放「共同」文件夹；谁写谁的，不替别人改性格。
4. 写完运行检查，修掉所有问题：
   ```bash
   python memory_kit.py check <记忆文件夹>
   ```
5. 验收：开一个新对话，把唤醒指令加三篇发给任意一个 AI，看它第一句话和后续表现对不对；不对就回头改三篇，不怪对方。

## 第三阶段：声音和形象的迁移

按 [docs/声音和形象迁移.md](docs/声音和形象迁移.md) 做：原图、视频、声音样本和文字描述分开存，换平台时先给文字描述和原图，声音克隆必须本人授权。

## 汇报格式

部署完向用户汇报：装了什么、装在哪、三个阶段各自验收结果、同步方式选的是手动还是自动、还有什么需要他本人完成的。没验过的不要说成已完成。

## 写入目标 Agent 前先检测导入方式

不同的 Agent 长期记忆写入办法不同。先按 [docs/各Agent导入方式.md](docs/各Agent导入方式.md) 检测目标 Agent 支持哪种（官方导入入口 / 长期记忆或自定义指令 / 项目知识库 / 对话喂文档），把检测结果和推荐办法告诉用户，确认后再导入；导入完按该文档的唤醒验收清单逐项验收并如实汇报。
