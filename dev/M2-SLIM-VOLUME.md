# M2 SLIM — 体积口径报告

## 口径

- 统计对象：当前工作树 / GitHub Pages 部署载荷，**不含 `.git` 历史对象**。
- 目标：删除至少 50% 体积，零功能损失。
- 基线：`f6896d6`（main 合并后）。`slim-2026-12-08` 已 rebase 到该提交。

## 基线（seen）

| 指标 | 值 |
|---|---:|
| 工作树文件数 | 123 |
| 工作树字节 | 15,887,718 |
| `assets/` 字节 | 15,600,785 |
| `assets/` 文件数 | 88 |
| 显式资源引用 | 62 |
| 基线缺失引用 | 0 |

## 删除清单（seen）

引用扫描覆盖全部 tracked 文本：`.html/.js/.css/.py/.txt/.md/.json/.xml/.yml/.yaml/.svg`。
匹配方式：完整相对路径 / 文件名 / 去扩展名，前后边界排除字母数字、`_`、`-`。
候选先复制到隔离区并逐文件 SHA-256 校验，再执行 `git rm`。

| 目录 | 文件数 | 字节 | 占删除量 |
|---|---:|---:|---:|
| `assets/img/tips/`（tip-1…tip-15） | 15 | 5,883,670 | 61.3% |
| `assets/img/base/`（base-1…base-8） | 8 | 3,710,318 | 38.7% |
| **合计** | **23** | **9,593,988** | **100%** |

这 23 个 JPG 在全部 tracked 文本中**零引用**（seen）；`og-default.png` 初次因扫描边界规则误判，已纠正并保留——18 个页面的 OG / Twitter / JSON-LD 均引用它。

## 结果（seen）

| 指标 | before | after（含本报告） | 差值 |
|---|---:|---:|---:|
| 工作树字节 | 15,887,718 | 6,297,346 | -9,590,372 |
| 文件数 | 123 | 101 | -22 |
| 显式资源引用 | 62 | 63 | +1（本报告列出路径） |
| 缺失引用 | 0 | 0 | 0 |
| 保留文件 SHA-256 不一致 | — | 0 | — |

实际删除 **9,593,988 B = 原始工作树的 60.3862%**；新增本报告 3,616 B 后，净降幅 **60.3634%**。两者均超过 50% 目标。

## 安全网（seen）

- 删除前：生成 `retained.sha256`（100 个保留文件）与 `delete_list.json`（23 项）。
- 删除后：100/100 保留文件哈希一致；63/63 资源引用可解析（含本报告新增的 1 条路径文本）；`m2_audit.py verify` = `pass: true`。
- 构建管线：`sync_urls.py` → `sync_stats.py` → `gen_sitemap.py` 三步全部退出码 0。
- `gen_sitemap.py` 按文件 mtime 改写 `lastmod`（2026-12-07 → 2026-12-08），属环境生成差异，已还原；该差异与删除无关。

## 未删部分保留理由

| 对象 | 理由 |
|---|---|
| `assets/img/gameplay.mp4`（4,444,271 B） | `media.html`、`updates.html`、`assets/js/data.js` 引用 |
| `assets/img/tips/hero.jpg`（162,711 B） | `.v_index.html`、`index.html`、`media.html`、`story.html`、`walkthrough.html` 等引用 |
| `assets/img/og-default.png`（93,237 B） | 18 个页面 OG / Twitter / JSON-LD 引用 |
| `assets/img/icons/*.webp`（920,372 B） | `data.js` 中按资源名引用 |
| 其余 HTML / JS / CSS / build 脚本 | 页面行为与部署管线必需；无删除证据 |

## 达标

**是（按工作树 / 部署载荷体积口径）。**

未覆盖：`.git` 历史体积未减少。要缩减历史需 rewrite + force push，属破坏性操作，本次不做。

## 回滚点

- 隔离副本：`F:/workbuddy/2026-12-07-21-59-17/m2-baseline/quarantine/`（23 文件，哈希已校验）。
- Git：`git restore --staged --worktree assets/img` 或 revert 本提交。
- 分支：`slim-2026-12-08`，基于 `f6896d6`。

## 未知与风险

- 未做浏览器运行时网络抓包（unknown）。静态引用扫描未发现模板化 `base-${n}.jpg` / `tip-${n}.jpg` 路径，残差风险低。
- 若外部站点热链这些图片，删除后对方会 404（inferred）。无证据表明存在此类热链。
