# 荒谬小册 · Absurd Reader

一页一本正经。弱智吧文化阅读集与来源索引。

**[在线随机翻阅](https://holynova.github.io/ruozhiba-reader/) · [下载电子书 EPUB](https://holynova.github.io/ruozhiba-reader/books/ruozhiba-reader.epub)**

首版收录语录 **2,794** 条、来源索引 16 张，共 2,810 张阅读卡；核对 2018–2025 年度归档。四套标注开源许可的数据集去重合并；保留来源、异文及许可说明。

参考作者的 [Haiku Flow](https://github.com/holynova/haiku-flow) 及 [Poetry Flow](https://github.com/holynova/poetry-flow) 两个项目的滑卡交互，使用原生 HTML / CSS / JS 重新实现暖纸日光、夜幕两种主题、随机洗牌、左滑略过与右滑收藏。

- 随机牌堆循环阅读，支持触屏拖动和方向键，撤销、收藏、复制文字带来源、分享单卡链接。
- 目录全文搜索（含来源、分类）和本地收藏。进度与收藏存于浏览器；不需要登录。
- 逐条标示收录语录 / 来源索引；来源可直接点击。
- [EPUB 阅读本](books/ruozhiba-reader.epub)，按序分组章节、保留来源；使用 Python 标准库可重建。

## 运行

```sh
python3 -m http.server 8080
# 浏览器打开 http://localhost:8080/
python3 scripts/make_epub.py
```

## 关于语料

参见 [SOURCES.md](SOURCES.md)。整理语料的许可证不代表每一位原始发帖者的单独授权；不保证所有条目已经核实原帖。来源索引仅作指引，不转载所链接集合的全部正文。读者可在每张卡片中打开来源。

本项目不属于百度贴吧官方产品。

构建脚本还会把 `licenses/` 中的来源许可原文与 `SOURCES.md` 编入 EPUB 许可章节，并生成 `data/licenses.json` 供网页的“小册 / EPUB”页查看完整许可及来源。

“小册 / EPUB”页可选择用户自行有权使用的本地 JSON 文件，当前会话内混合随机阅读；文本不会上传或写入公开电子书。刷新后本地补充消失。
