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

**事实（seen）**：CNAME 指向 `subnautica2-guide.com`，但 18 个页面的 canonical、18 个 og:url、15 条 sitemap loc 全部写成 `sueryue.github.io/subnautica2-guide/...`，合计 51 处与 CNAME 不一致。提交 `efa2fdf` 的标题为「Point canonical/sitemap/og URLs to custom domain」，而当前 main 快照中这些 URL 仍是 github.io——两者状态相反，回退发生的时间与原因未在历史中查明。

**伤害（seen）**：Google Search Console 报告（用户 2026-12-07 提供）——网页因「备用网页（有适当的规范标记）」与「网页会自动重定向」两类新原因无法编入索引。前者是 canonical 指向 github.io、而页面实际由自定义域名提供服务时的典型判定；后者与 GitHub Pages 对 github.io 路径的重定向行为一致。

**伤害（inferred）**：自定义域名的索引信号被削弱，受影响页面不出现在 Google 结果中。

### 修复方案（针对推断伤害，优先级最高）

前提：`deploy.py` 当前只做 Contents API 上传，没有构建阶段。三项修复统一新增 `build/` 目录，并在 `deploy.py` 收集文件前依次调用。

1. 新增 `build/config.py`，定义唯一常量 `SITE_ORIGIN = "https://subnautica2-guide.com"`。
2. 新增 `build/sync_urls.py`：遍历所有 `.html` 与 `sitemap.xml`，把 `https://sueryue.github.io/subnautica2-guide/` 替换为 `SITE_ORIGIN + "/"`。只改 URL 字面量，不碰其他内容。
3. 在 `deploy.py` 第 40 行「collect files」之前调用 `sync_urls.py`，作为发布门禁。
4. 验收：扩展 `audit_sn2.js` 后输出「非自定义域名 URL 计数 = 0」「硬编码 github.io 字符串 = 0」，且内链失效仍为 0。

代价：源文件就地改写；先提交快照以便回滚。不改 CNAME、相对链接、AdSense 脚本。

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

**事实（seen）**：`data.js` 中 creatures 数组 100 项、crafting 44 项、tips 76 项、biomes 22 项；`index.html` 与 `.v_index.html` 的 stat 块分别写死 `19`、`25`、`22`、`4`。creatures 差 81、crafting 差 19。提交 `8f14740` 的标题含「reconcile with live content (creatures=100, crafting=44, tips=76)」，说明数据规模曾被有意识更新，但两页 stat 未同步。

**伤害（inferred）**：访客看到的站点自述数字与实际内容量不符；后续每次 data.js 扩充都可能重复产生同类偏差。

### 修复方案（针对推断伤害）

复用痛点的体检逻辑，把「读数组长度」从审计脚本提升为构建步骤：

1. 新增 `build/sync_stats.py`：用 Node `vm` 加载 `assets/js/data.js`（`audit_sn2.js` 已有可复用实现），取 creatures / crafting / tips / biomes 的 `.length`。
2. 在 `index.html` 与 `.v_index.html` 的 stat 块给数字加标记（如 `data-stat="creatures"`），构建期由脚本写入真实值。保留 DOM 结构与视觉样式。
3. 在 `deploy.py` 上传前调用 `sync_stats.py`，确保每次发布数字与 data.js 同步。
4. 验收：脚本比对数组长度 vs 页面 stat 差异项 = 0；stat 区写死数字字面量 = 0；两页均通过。

不改 data.js 任何条目；不编造数字；测不到写「未知」。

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

**事实（seen）**：仓库共 18 个 HTML；sitemap 15 条 loc，未包含 `easter-eggs.html` 与 `updates.html`（`.v_index.html` 为隐藏预览页，不在统计范围）。15 条 loc 全部指向 github.io 路径，与 CNAME 不一致。15 条 lastmod 同为 `2026-08-29`，而 main 最新提交日期为 `2026-09-01`（`f723b7b`），相差 3 天。成因未在仓库中记录。

**伤害（inferred）**：新增页面若不同步登记就会漏收；lastmod 与实际提交时间不符会误导抓取优先级。未将成因断言为「手抄」。

### 修复方案（针对推断伤害）

与痛点 1 共用 `SITE_ORIGIN`，避免二次漂移：

1. 新增 `build/gen_sitemap.py`：扫描仓库根目录 `*.html`，排除 `.v_index.html`（隐藏预览页），生成 sitemap 条目。
2. loc 由 `SITE_ORIGIN + "/" + 文件名` 生成，与 canonical 同源。
3. lastmod 取该页面文件的 `git log -1 --format=%cs -- <file>`；无提交记录则留空并标注「未知」，禁止写死。
4. changefreq / priority 规则沿用现有 15 条，不做主观调整。
5. 在 `deploy.py` 上传前调用，覆盖生成 `sitemap.xml`。
6. 验收：`NOT IN SITEMAP: 0`、`GHOST LOCS: 0`、loc 数 = 17、`loc≠canonical` = 0、`lastmod≠git提交日期` = 0。

不引入新重型依赖（Python 标准库 + 现有 Node 即可）。

### 狠愿目标

sitemap 在构建期由页面文件集 + git 提交时间自动生成：新增或删除页面后人工维护步骤归零；漏收归零、幽灵归零、loc 与对应页 canonical 不一致归零、lastmod 与真实提交时间不符归零。可索引 17 页全部收录（`.v_index.html` 隐藏预览页排除）。

### 死红线

- 不收录 `.v_index.html`；不改页面内容。
- lastmod 必须来自真实 git 提交时间，禁止写死或编造。
- 不引入新重型依赖。

### 硬裁判尺

脚本输出 `NOT IN SITEMAP: 0`、`GHOST LOCS: 0`、loc 数 = 17、`loc≠canonical` 数 = 0、`lastmod≠git提交日期` 数 = 0。

---

## 实施顺序建议

1. **痛点 1（优先级最高）**：Search Console 已确认现网索引受损，先修 URL 信号。
2. 痛点 3：sitemap 与痛点 1 共用 `SITE_ORIGIN`，同批实施可避免两次改同一文件。
3. 痛点 2：数字同步独立，可随后单独做。

三项共用同一构建入口：`deploy.py` 收集文件前调用 `build/` 脚本。

## 当前状态

痛点已改为「事实 + 伤害」分层，三处均附针对推断伤害的修复方案。Search Console 反馈已作为痛点 1 的 seen 级证据写入。等待用户挑一个（或微调指标）后进入阶段二：worktree 隔离 → 独立盲审 → 裁判防死循环 → 停在分支等放行。本文档只写方案，未改站点代码。
