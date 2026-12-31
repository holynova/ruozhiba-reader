# 语料来源、清洗口径与权利说明

截至 2026-12-31 的第一版。**2,794 条收录语录，16 张来源索引卡，共 2,810 张阅读卡。** 并非完整贴吧档案，也不保证每条均为吧主选出的经典；精选题库与高互动标题分属不同口径。

## 文本收录：四个明确列出开源许可的整理项目

| 来源 | 本次投入条数 | 许可（来源声明） | 选择方式 |
| --- | ---: | --- | --- |
| [Better-Ruozhiba](https://github.com/FunnySaltyFish/Better-Ruozhiba/tree/1a9e0d35bc95b32fd432563f3c62a44f486de3a4) | 1,475 | Apache-2.0 | 只取 instruction，未转载 AI 回答 |
| [LLM-Ruozhiba-QA](https://github.com/hzwer/LLM-Ruozhiba-QA/tree/928fd2220f115a250a9bf91330568d7c6d6ba23f) | 1,465 | MIT | 只取 question，未转载回答或评论 |
| [HFL ruozhiba_gpt4](https://huggingface.co/datasets/hfl/ruozhiba_gpt4/tree/c581c5753c397f960b145933a6c8998bc50c61a9) | 2,285 | Apache-2.0 | 原始 2,449 问，预清洗及去重后取一版问题 |
| [kirp ruozhiba-raw](https://huggingface.co/datasets/kirp/ruozhiba-raw/tree/a6853a92d89e1ef2f042973825b85e450e042721) | 700 | Apache-2.0 | 原始 92,509 行；高回复量、短句与主题筛选，只取标题及原帖链接，不收录账号、帖子正文或回答 |

来源已注明；多套数据有共同上游，如 Better-Ruozhiba 基于 [LooksJuicy/ruozhiba](https://huggingface.co/datasets/LooksJuicy/ruozhiba)，LLM-Ruozhiba-QA 与其大量重叠。因此不能将各来源的记录数相加当作独立作品数。

## 年度佳帖与其他参考：索引及交叉核对，不整库搬运

- [Leymore/ruozhiba](https://github.com/Leymore/ruozhiba/tree/0c801f85a4506dcfdb9afced4ceaa5ab2757987d)：核对 2,597 条吧主推荐标题；记录与已收录文本一致时补上原帖链接。不整库转载。
- [dataxiv/data-ruozhiba](https://github.com/dataxiv/data-ruozhiba/tree/e8b662df69274f984d06d05063da57b1e94c4fa4)：核对 2018–2025 的九份年度归档（2021 上、下分开，共 2,820 个非空记录），核对文字一致的条目并补上相应年度盘点链接。没有明确许可的未匹配文本只在来源索引中指向合集。
- [2025 周年百条盘点](https://tieba.baidu.com/p/10130417881)、[腾讯文档·弱智吧集锦](https://docs.qq.com/sheet/DUlZ6aURhamdwb1RO)、[COIG-CQIA 的弱智吧子集](https://huggingface.co/datasets/m-a-p/COIG-CQIA/tree/main/ruozhiba)、[双关语分析数据](https://huggingface.co/datasets/hugfaceguy0001/retarded_bar) 等另以链接索引提供，未批量复制其全文。部分历史帖子可能被删除或要求登录。

## 合并去重

先对 5,925 条候选执行 NFKC Unicode 规范化、空白整理、基础内容筛选，移除明显不适合公开随机展示的候选行。按忽略标点和大小写的文字键合并完全重复（3,033 行），再对较长文本用字符三元组候选及 0.94 字符序列相似度保守合并近似异文（14 行）；所有合并均保留来源，异文标注为近似。共剔除 84 行（80 行基本筛选、4 行原数据标记），得到 2,794 条。进一步通过历史档案交叉匹配，143 条匹配推荐帖、78 条匹配年度盘点、693 条匹配高互动档案原帖；这些集合可能重叠。计数细节见 [data/stats.json](data/stats.json)，可重建逻辑见 [scripts/build_catalog.py](scripts/build_catalog.py)。这是自动清洗，不承诺逐条人工审核、语义完全去重或对所有原始发帖者完成核实。

## 权利和使用边界

本项目以开放许可整理数据为基础；Apache-2.0 与 MIT 许可原文及署名见 [licenses/](licenses/)，也随 EPUB 一起提供。Apache-2.0 亦为 HFL 与 kirp 数据卡所声明的许可，适用同一份许可文本。各数据项目的贡献者和贴吧发帖者不是本书作者；数据集许可证本身不能证明所有原始帖子的单独权利均已取得。保留源数据许可、引用来源、原帖链接与可能的异文标记，不主张对原作者文字享有独占版权。

若原作者对具体条目的署名或转载有疑问，欢迎在本仓库 Issues 提供来源链接或条目编号以便及时更正或下架。内容属于网络冷幽默，不代表项目作者的事实判断或现实行为建议；不上传帖子原始账号、回复或个人信息。本站与百度贴吧无官方关联。个人有权使用的其他资料可在网页本地导入，内容不会上传或加入公共电子书。

