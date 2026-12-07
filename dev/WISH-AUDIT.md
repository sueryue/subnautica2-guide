# 许愿式编程体检 · subnautica2-guide

- 数据源：https://github.com/sueryue/subnautica2-guide
- 快照 commit：`f723b7b`（2026-09-01）
- 体检日期：2026-12-07
- 方式：只读扫描，未修改站点代码
- 体检脚本：`audit_sn2.js`（本地工作区临时文件，未入库）

## 实测基线

| 项 | 实测 |
|---|---|
| data.js 真实条目 | creatures 100 / crafting 44 / tips 76 / biomes 22 |
| 首页写死统计 | 19 creatures / 25 recipes（`index.html` 与 `.v_index.html` 同样） |
| 偏差 | 生物 −81、配方 −19 |
| CNAME | `subnautica2-guide.com` |
| canonical / og:url | 18 页全部指向 `sueryue.github.io/subnautica2-guide/...` |
| sitemap | 15 条 loc，同样全部指向 github.io；漏收 `easter-eggs.html`、`updates.html` |
| sitemap lastmod | 15 条全部写死 `2026-08-29`，与最新提交日期 `2026-09-01` 不符 |
| URL 信号不一致合计 | 18 canonical + 18 og:url + 15 loc = 51 处 |
| 本地内链失效 | 0 |
| 近期重复提交 | `PDA-assistant redesign` ×9（近 100 条） |

---

## 狠愿 1：全站 URL 信号单一来源化

### 痛点

每次域名变更都要人工改 51+ 处散落在页面里的硬编码 URL。历史上 `efa2fdf` 已把 canonical/sitemap/og 改到自定义域名，却又回退到 github.io——证明人工同步不可靠，靠人记着改必然再次漂移。搜索引擎收到的信号自相矛盾，自定义域名永远被当成镜像。

### 狠愿目标

把「改一次域名」从 51 处人工编辑压缩到 1 处配置改动：全站 canonical、og:url、sitemap loc、站内绝对链接由单一配置在构建期生成。硬编码域名字符串从 51 处归零；新增页面时 URL 信号自动继承，人工补写步骤归零。

### 死红线

- CNAME 不变；页面可见内容、导航、相对内链不变（当前失效率 0，不得退化）。
- 不触碰 AdSense 脚本与任何 `<script>` 加载顺序。
- 生成的 URL 必须与 CNAME 域名逐字一致，不得引入第二域名。

### 硬裁判尺

扩展 `audit_sn2.js`：非自定义域名 URL 计数 = 0；硬编码域名字符串计数 = 0；`FILES WITH BROKEN LINKS: 0`。

---

## 狠愿 2：站内一切数字由数据源单一生成

### 痛点

data.js 已增长到 creatures 100 / crafting 44，但首页仍写死 19 / 25，偏差 81 / 19。这不是一次笔误，而是「改数据不改页面」的系统性失效：每次内容扩充都会立刻制造新的错误数字，站点自我描述的可信度归零。人工同步数字这一步从未真正发生过。

### 狠愿目标

让页面里所有统计数字（creatures / recipes / biomes / tips 等）在构建期由 `window.S2DATA` 数组长度直接算出，写死数字归零。data.js 任何条目增删后，全站数字自动同步，人工改数字的步骤从 N 次归零，数据变更到页面可见的延迟归零。

### 死红线

- 不改 data.js 任何数据条目；不编造数字；测不到就写「未知」。
- stat 块的 DOM 结构与视觉样式不变。
- 页面内链失效保持 0。

### 硬裁判尺

脚本比对 `data.js` 各数组长度 vs 页面 stat 输出，差异项 = 0；`index.html` 与 `.v_index.html` 均通过；页面源码中 stat 区域的数字字面量计数 = 0。

---

## 狠愿 3：sitemap 与页面文件集自动同步

### 痛点

sitemap 需人工维护，结果是 18 个 HTML 只收录 15 个，漏掉 `easter-eggs.html` 与 `updates.html`；15 条 loc 全部指向错误的 github.io 路径；15 条 lastmod 全部写死 `2026-08-29`，与真实提交 `2026-09-01` 不符——虚构日期直接违背事实准确性铁律。三处问题同一根因：sitemap 是手抄的。

### 狠愿目标

sitemap 在构建期由页面文件集 + git 提交时间自动生成：新增或删除页面后人工维护步骤归零；漏收归零、幽灵归零、loc 与对应页 canonical 不一致归零、lastmod 与真实提交时间不符归零。可索引 17 页全部收录（`.v_index.html` 隐藏预览页排除）。

### 死红线

- 不收录 `.v_index.html`；不改页面内容。
- lastmod 必须来自真实 git 提交时间，禁止写死或编造。
- 不引入新重型依赖。

### 硬裁判尺

脚本输出 `NOT IN SITEMAP: 0`、`GHOST LOCS: 0`、loc 数 = 17、`loc≠canonical` 数 = 0、`lastmod≠git提交日期` 数 = 0。

---

## 当前状态

三个愿望的痛点与目标已按「不合理量级」重写。等待用户挑一个（或微调指标）后进入阶段二：worktree 隔离 → 独立盲审 → 裁判防死循环 → 停在分支等放行。
