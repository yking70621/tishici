# WorkBuddy 运营工具箱

本仓库存放杨杨的 WorkBuddy 运营交付验收资产，以及 `cursor/plugins` 开源项目的完整镜像。

## 目录

- `workbuddy/ops-delivery-verification/`：本地 Skill「运营交付验收」的完整文件
  - `SKILL.md`：六条纪律、四步工作流、验收块格式、护栏
  - `references/verification-playbook.md`：Excel / HTML / 报告 / 数据 / 脚本 / 取数 / 多批次任务的验收清单
  - `scripts/verify_delivery.py`：不依赖第三方库的交付物基础体检脚本
- `workbuddy/MEMORY-snippet.md`：可直接复制到用户级 `MEMORY.md` 的轻量版长期记忆规则
- `.github/workflows/mirror-cursor-plugins.yml`：GitHub Actions 镜像工作流

## cursor/plugins 镜像

由于 `cursor/plugins` 文件量很大，不通过 API 逐文件复制，而是用 GitHub Actions 做完整镜像：

- 每天自动同步一次，也可在 Actions 页面手动触发
- 源仓库：`https://github.com/cursor/plugins`（MIT）
- 镜像分支：`mirror/cursor-plugins/*`，保留源仓库全部分支与标签
- 不会覆盖本仓库的 `main` 分支

## 使用方式

1. 复制 `workbuddy/ops-delivery-verification/` 到本机 `C:/Users/<用户名>/.workbuddy/skills/`
2. 把 `workbuddy/MEMORY-snippet.md` 的内容追加到本机用户级 `MEMORY.md`
3. 在 Actions 页面手动运行 `Mirror cursor/plugins` 可立即刷新镜像
