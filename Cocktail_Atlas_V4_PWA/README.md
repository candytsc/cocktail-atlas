# Cocktail Atlas V4.0 — PWA Edition

32 个内置配方（12 个获奖、20 个家庭经典），独立 SVG 插画、筛选、收藏、私人酒柜、购物清单和备份。保留原版配方及来源。匹配仅覆盖 20 款家庭经典；冰、水和可选装饰不计入，糖可以制作糖浆，波本/黑麦可用于 Highball。其他替代不自动猜测。资料存储在当前浏览器，不会自动跨设备同步，可在私人酒柜导出/导入 JSON。

## 安装到 iPhone（需要先部署）
1. 登录 GitHub，建立一个名为 `cocktail-atlas` 的公开仓库，默认分支 main。
2. 将本 ZIP 解压，上传文件至仓库根目录；必须包含 `icons/` 和隐藏的 `.github/workflows/update.yml`（可以使用 Git 客户端，或在网页创建该路径并粘贴工作流内容）。
3. 在仓库 Settings → Pages → Build and deployment → Source 选择 **GitHub Actions**。在 Actions 启用工作流，运行 `Cocktail Atlas · Publish and discover`，或推送 main 分支触发发布。首次部署若需批准环境，请批准。若定时任务需要写入，检查仓库 Actions 权限是否允许。
4. 发布成功后，在 Settings → Pages 查看实际 HTTPS 网址。用 Safari 打开 → 分享 → 加入主屏幕 → 如有「作为网页 App 打开」选项，请开启 → 添加。
5. 首次联网打开，等状态显示离线缓存启用。以后可离线查阅缓存的配方和插画、使用酒柜与收藏。外部来源链接需要网络。

可使用其他 HTTPS 静态托管服务部署 index.html、catalog.json、manifest.webmanifest、sw.js 和 icons/。独立 HTML 预览不能安装 PWA。GitHub Pages 公开托管的网站和配方目录可被他人访问；酒柜、收藏仍在浏览器本地存储。换设备、清理网站数据或由 HTML 切换至新网址时不会自动迁移收藏。

## 自动发现新配方
工作流计划每周一 10:20（新加坡时间）运行，也可手动运行。扫描指定公开来源，新增候选进入「来源与更新」待核对区；人工核实配方及获奖信息后编辑 catalog.json 的 recipes，不能将候选当成冠军。工作流在同一运行中发布更新后的目录。联网打开时优先读取最新目录，离线回退缓存。免费公开仓库的定时工作流可能延迟或因长时间无活动而停用。

## 本地开发及检查
`python -m http.server 8000`，用浏览器打开 `http://localhost:8000/`。本机 localhost 或 HTTPS 才支持 service worker。更新发现脚本需要联网运行 `pip install requests beautifulsoup4` 和 `python update.py`。

## 边界
未实际发布至 GitHub，未在 iPhone 上实测安装，未联网实测采集；自动发现并非全球赛事全覆盖，受网页结构和访问限制影响。浏览器策略阻止本环境的实际页面访问，已进行 JS 语法和静态包检查；离线功能仍需部署后验收。插画是概念图。请适量饮酒。
