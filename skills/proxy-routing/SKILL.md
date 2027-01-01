---
name: proxy-routing
description: 在本仓库维护 Mihomo 分流规则，生成公开 INI、检查私人配置隔离，指导用户生成并验证本地配置。
---

# 更新规则和恢复配置

从仓库根目录操作。需要 Python 3、Bash，生成本地 YAML 另需 PyYAML。使用项目隔离环境。遇到不支持的内核先说明缺失能力。

1. 从连接记录核实进程、目标、命中和期望出口。用同一目标的其他进程复验。首次发现的问题留在本机，确认稳定后才改公开片段。专属进程放在 01-ai-process.ini，域名放在 30-ai.ini，二者引用同一个AI 服务组。不要匹配所有浏览器或解释器。
统一模板保留国内出口、代理出口与漏网之鱼。国内出口允许直连，代理出口和代理服务排除直连与国内出口，Cursor 可手选直连。苹果、滴滴办公和期望直连默认直连，腾讯跟随国内出口。谷歌和 TikTok 优先美国节点。国家聚合按订阅清单生成，静态模板保留美国和其它国家作为筛选入口。

2. 运行 bash verge/derive/scripts/compose-ini.sh -o verge/template/config-template.ini，再执行 python3 tools/public.py test 和 python3 tools/public.py index。隔离构建只用 python3 tools/public.py build。history 命令只读扫描本地已有历史，发现线索不要打印原文、改写历史或把秘密写进测试。
3. 在没有私人文件的干净副本运行 bash verge/derive/scripts/render-local.sh。用自己控制的转换服务选取已发布的公开模板，输入节点订阅，选择 Clash，生成链接。链接本身可包含凭据。切勿用公开短链或上传功能处理私有数据。
4. 在 Subweb 选择详尽版或精简版。SubConverter 用同一份模板生成配置。精简版增加国内 · 南方中转节点，两个出口默认选择国内 · 南方中转。详尽版 国内出口默认直连，代理出口默认最优节点。先用 mihomo -t -f 文件校验，再以规则模式导入，保留上版。
5. QUIC 组仅控制未列入 cn 的 UDP 443。REJECT 可促使支持回退的应用重试 TCP，PASS 继续匹配。先核对客户端额外阻断和家庭端第二次判断。测试包含 AI 进程、普通浏览器、局域网、空组及家庭故障。对照新连接，失败恢复上版。

家庭日用版和出门在外强化版共用 parts/icons.json 和 20-routing.ini 的展示顺序。运行 python3 tools/group_icons.py 生成转换器的 group_icons.inc。保留已有组标识与手选值。家庭版按首次命中排列，出口组置后。强化版将 QUIC 和最优节点提到系统其余流量之前，其他公共组按原顺序排列。不得为每个客户端复制图标表。两版共同发布和验收，逐组比较图标、依赖顺序和规则引用。
