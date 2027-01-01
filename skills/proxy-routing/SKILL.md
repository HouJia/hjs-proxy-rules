---
name: proxy-routing
description: 在本仓库维护 Mihomo 分流规则，生成公开 INI、检查私人配置隔离，指导用户生成并验证本地配置。
---

# 更新规则和恢复配置

从仓库根目录操作。需要 Python 3、Bash，生成本地 YAML 另需 PyYAML。使用项目隔离环境。遇到不支持的内核先说明缺失能力。

1. 从连接记录核实进程、目标、命中和期望出口。用同一目标的其他进程复验。首次发现的问题留在本机，确认稳定后才改公开片段。专属进程放在 01-ai-process.ini，域名放在 30-ai.ini，二者引用同一个AI 服务组。不要匹配所有浏览器或解释器。
两版共享规则。精简版只显示 11 个常用组，另有 GLOBAL。国内直连及海外代理精简版默认国内金域，详尽版分别默认直连和自动最优。Apple、AI 和 Cursor 精简版直选金域。Google 和 TikTok 跟随海外代理。滴滴办公及期望直连用本机直连，期望代理两版均默认自动最优。

2. 运行 bash verge/derive/scripts/compose-ini.sh -o verge/template/config-template.ini，再执行 python3 tools/public.py test 和 python3 tools/public.py index。隔离构建只用 python3 tools/public.py build。history 命令只读扫描本地已有历史，发现线索不要打印原文、改写历史或把秘密写进测试。
3. 在没有私人文件的干净副本运行 bash verge/derive/scripts/render-local.sh。用自己控制的转换服务选取已发布的公开模板，输入节点订阅，选择 Clash，生成链接。链接本身可包含凭据。切勿用公开短链或上传功能处理私有数据。
4. 精简版可仅用家庭 SOCKS5。GLOBAL 默认自动最优，精简版均可手选国内金域。国家候选仅列已有节点。单金域时自动最优拒绝，GLOBAL 手选金域可用。核对缓存、入口直连和节点来源。
5. 非国内 UDP 443 固定拒绝。UDP 3478、5349、19302 归 WebRTC，核对家庭入口前置规则没有重复拦截。检查 AI 进程、普通浏览器、局域网、空组和家庭故障。

运行 python3 tools/group_icons.py 生成转换器的 group_icons.inc。按实际节点清单展开国家组，检测 AI 的国家限制。两版共同发布和验收，逐组比较图标、默认项、依赖和规则引用。
