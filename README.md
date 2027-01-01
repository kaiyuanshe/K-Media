# K-Media

K-Media is the public repository of the KaiSource media team. It holds publication drafts, a social media account register, and a publication status table. Each article keeps its Chinese source and English translation in the same folder. Publish the website editions first, then adapt the article for other channels. Record publication links in the Chinese source and regenerate the status table.

## 仓库用途

- [发布内容源稿](content/)存放中文源稿、英文版、配图和渠道改编稿。
- [社媒账号台账](accounts/README.md)记录各渠道的负责人与交接方式。
- [发布状态表](STATUS.md)汇总每篇内容在各渠道的发布进度。

每篇内容只有一份源稿，中英两个文件放在同一个文件夹。先发官网中英文页，再发需要引用官网链接的海外渠道。公众号可以跟官网中文页同日发。发布状态只记在中文源稿的 frontmatter `channels:` 里。[发布状态表](STATUS.md)由脚本生成，请勿手改。

这是公开仓库，只放可以公开的稿件。理事会通讯里还没表决的内容、未公开的合作等，先在内部审阅，获准公开后再开 PR。仓库里不放任何密码、手机号或邮箱。

## 目录结构

```text
content/<年>/<YYYY-MM-DD>-<slug>/
  index.md
  index.en.md
  assets/
  channels/
    wechat.md
    linkedin-en.md
    x-en.md
    fb-zh-tw.md
    shipinhao.md
    bilibili.md
    youtube.md
```

- `index.md` 是中文源稿。立项后可复制 [内容模板](content/_template/)起草。
- `index.en.md` 是英文版，在 frontmatter 写 `translation_of: index.md`。
- `assets/` 存放封面和正文配图，每张小于 1 MB。
- `channels/` 存放各渠道改编稿，在 frontmatter 写 `master: ../index.md`。

## 发布流程

| 步骤 | 做什么 | 谁 | 完成标志 |
| --- | --- | --- | --- |
| 1、立项 | 用「新内容立项」模板开 issue，列出发布日期和渠道 | 作者、媒体组 | issue 进入内容排期 |
| 2、写中文源稿 | 开 PR，提交 `index.md` 和配图 | 作者 | 稿件可审，主办和支持单位的表述已核对 |
| 3、审稿定稿 | 按下方规则审阅，通过后把 `status` 改为 `final` 并合并 | 媒体组、相关工作组、一位理事 | PR 合入 `master` 即定稿 |
| 4、制作英文版 | 在 issue 里公开认领翻译和校对，完成翻译初稿并由志愿者校对，另开 PR 加入 `index.en.md` | 翻译协调人、作者 | 英文版 PR 合并 |
| 5、上官网 | 按稿件类型选分类，发布中英文页并关联，检查语言切换 | 官网维护人 | 中英文页同日上线，链接写回 `channels:` |
| 6、按渠道改编并发布 | 按渠道表准备改编稿，长文配转发导语，发布后记录链接 | 各渠道负责人 | 对应渠道的发布链接写回 `channels:` |
| 7、回填并复盘 | 补齐发布状态、链接、日期和记录人，运行状态脚本，月底检查漏发 | 媒体组 | 根目录状态表已更新 |

媒体组 1 人和相关工作组 1 人各给出一次 Approve 后合并。理事会通讯、声明类另请一位理事审阅，正式发布仍按这类文件原有的批准程序。角色和渠道负责人的对应关系见 [社媒账号台账](accounts/README.md)。

## 渠道表

| 渠道 | 语言与显示名 | 发什么 | 改编要点 |
| --- | --- | --- | --- |
| 官网（kaiyuanshe.cn／kaisource.org） | 简体中文、英文 | 所有定稿 | Announcement 用于组织级官方发声，包括理事会决议与通讯、声明、规则、年度招募和报告。Blog 用于技术文章、访谈、复盘、活动预告与回顾、署名原创 |
| 微信公众号 | 简体中文「开源社 KaiSource」 | 中文长文 | 正文不放站外超链接，统一放在文末「参考链接」。准备 2.35:1 封面和方图，文末放关注图 |
| 视频号 | 简体中文「开源社 KaiSource」 | 视频片段 | 剪成竖屏短视频 |
| B 站 | 简体中文「开源社 KaiSource」 | 视频完整版 | 使用横屏，添加章节 |
| YouTube | 繁体中文显示名「KaiSource 開源社」 | 视频 | 提供繁体中文、简体中文和英文字幕，添加章节 |
| LinkedIn | 英文帖，中文显示名「KaiSource 開源社」 | 英文短帖 | 开头交代重点，附官网英文页链接 |
| X | 英文帖，中文显示名「KaiSource 開源社」 | 英文短帖 | 压缩成单条或串帖，附官网英文页链接 |
| Facebook | 繁体中文「KaiSource 開源社」 | 选发 | 用台湾地区用语，附官网链接 |
| GitHub | 英文为主 | 公开存档和重要公告 | K-Media 存源稿，重要公告可同步到组织的 Discussions |

中文品牌名写「开源社」。英文写「KaiSource」，K 和 S 大写，禁用「KAIYUANSHE®」。logo 只用 2026-11-12 定稿版，logo 文件向媒体组索取。

## Frontmatter 规范

Frontmatter 放在文件开头，用两行 `---` 包围。字段值可用普通文本或引号包起来。作者用行内列表。渠道用多行列表，每个渠道只列一次。公开记录可用角色名填写 `authors` 和 `by`。

中文源稿 `index.md` 示例

```yaml
---
title: "社区活动回顾"
slug: community-event-recap
date: 2026-12-20
type: blog
authors: ["作者"]
lang: zh
status: final
channels:
  - channel: website-zh
    status: published
    url: https://example.org/zh/community-event-recap
    date: 2026-12-20
    by: "官网维护人"
  - channel: linkedin
    status: planned
    url: ""
    date: ""
    by: "各渠道负责人"
---
```

英文版 `index.en.md` 示例

```yaml
---
title: "Community Event Recap"
lang: en
translation_of: index.md
---
```

文章类型 `type` 可填 `announcement` 或 `blog`。文章状态 `status` 可填 `draft` 或 `final`，定稿至少要列一个渠道。渠道状态可填 `planned`、`published` 或 `skipped`，标为 `published` 时必须填 `url` 和 `date`。日期用 `YYYY-MM-DD`。

| `channel` | 渠道 |
| --- | --- |
| `website-zh` | 官网中文页 |
| `website-en` | 官网英文页 |
| `wechat` | 微信公众号 |
| `shipinhao` | 视频号 |
| `bilibili` | B 站 |
| `youtube` | YouTube |
| `linkedin` | LinkedIn |
| `x` | X |
| `facebook` | Facebook |
| `github` | GitHub |

## 更新发布状态表

在仓库根目录运行以下命令。需要 Python 3.9 或以上版本，只用标准库。

```sh
python3 scripts/status.py --check
python3 scripts/status.py
python3 scripts/test_status.py
```

第一条只检查稿件，发现问题时返回非零退出码。第二条检查通过后生成 `STATUS.md`。第三条运行脚本的单元测试。生成状态表时会跳过以 `_` 开头的目录。
