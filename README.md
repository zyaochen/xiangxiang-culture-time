# 想想的中国文化与时间长河馆 · 3–6 岁

[![六馆首页](https://img.shields.io/badge/🏠-六馆首页-f5d8b5?style=flat-square)](https://zyaochen.github.io/xiangxiang/)

> 献给想想妈妈和想想的 3–6 岁中华传统理解绘本馆与零广告 PWA 游乐场

## 这是什么

一套家庭私享的「中华文化 + 时间与传承」启蒙工具，专为 3–6 岁的孩子和妈妈 / 爸爸设计：

- **📖 电子书**（`book/`）：19 篇 Markdown，覆盖 12 个中华传统节日 + 12 只生肖双面故事 + 60 句中华成语寓言 + 20 个中华神话故事 + 20 个真实历史趣事 + 16 张古今对比翻翻卡。使用 MkDocs Material 自动发布到 GitHub Pages（CI 已配好）。
- **🎮 游乐场**（`playground/`）：离线零广告 PWA + 10 个 tab（12 个节日 / 12 生肖 / 60 句成语 / 20 神话 / 20 历史 / 24 节气 / 时间长河 / 生肖年份店 / 文化问答 / A4 打印），全部数据只存本机（localStorage / IndexedDB）。
- **🖨️ 打印中心**：5 种 A4 纸卡（生肖 / 成语 / 神话 / 历史 / 节日），每周一件亲子小事。

## 亮点

- **零广告 · 零上传**：100% 本机存储，无跟踪脚本。
- **三层口播**：3 岁指着看 / 4 岁为什么 / 5–6 岁小科学家。
- **护眼舒适**：3 色温（无波点暖纸 / 暖杏护眼 / 柔和暗夜）+ 3 档字号 + 15 分钟温柔提醒。
- **全离线**：浏览器开飞行模式也可玩。
- **完全自绘**：10 幅 SVG 故事卡，1 个主题 Q 版图标，1 套暖纸护眼底座，皆为自家手绘。

## 快速开始（本地预览）

```bash
# 安装依赖
python3 -m venv .venv && source .venv/bin/activate
pip install -r docs-site/requirements.txt

# 全部生成一次（数据 → md → SVG → PWA）
cd tools
python3 seed_culture.py
python3 sync_data.py
python3 build_figures.py
cd ..

# 本地预览电子书（http://127.0.0.1:8000）
mkdocs serve -f mkdocs.yml

# 或本地起 PWA 游乐场（http://127.0.0.1:8080/playground/）
python3 -m http.server 8080 -d .
```

## 部署

- **GitHub Pages**：本仓库已启用 `gh api -X POST /repos/zyaochen/xiangxiang-culture-time/pages -f build_type=workflow`，每次 push `main` 都会自动构建并发布 `https://zyaochen.github.io/xiangxiang-culture-time/` 与 `https://zyaochen.github.io/xiangxiang-culture-time/playground/`。

## 姐妹馆

- 🌿 [自然大百科](https://zyaochen.github.io/xiangxiang-encyclopedia/)
- 🎠 [3–6 岁成长手账](https://zyaochen.github.io/xiangxiang-3to6/)
- 🌍 [世界地图与中国游历](https://zyaochen.github.io/xiangxiang-atlas/)
- 🎨 [名画、古典乐与手作](https://zyaochen.github.io/xiangxiang-art-music/)
- 🏙️ [城市运转与生活社会](https://zyaochen.github.io/xiangxiang-city-life/)

## 许可

- 代码：MIT（本仓库根目录 `LICENSE`）
- 全部内容与插画：原创手绘 + 自有编写，详见 `CREDITS.md`

---

> 「当人们教会孩子温柔地理解传统，孩子同时也会温柔地理解他和世界的关系。」
