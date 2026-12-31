---
title: 修改记录
description: 本仓定制修改与验证记录。
category: projects
created: 2026-10-27 09:29:51 CST (UTC+8)
updated: 2027-01-01 04:16:09 CST (UTC+8)
---

# 修改记录

| 项目 | 内容 |
|---|---|
| 创建时间 | 2026-10-27 |
| 最后更新 | 2027-01-01 |

## 更新记录

| 时间 | 更新内容 |
|---|---|
| 2026-10-27 09:29:51 CST (UTC+8) | 补齐规则标准发布链：节点入口 IP 硬 DIRECT 由本机私有覆写注入（公开片段不含 IP）；INI/YAML 同源包含 UDP443 拦截；验证链接由私有环境变量提供并脱敏，明确 provider 成员需实机复核。保留既有广告及国内域名未提交改动。 |
| 2026-11-08 23:00:29 CST (UTC+8) | 境外 AI 分组新增 Claude Code 遥测域名 `datadoghq.com` 与 `browser-intake-us5-datadoghq.com`，与 Claude 主域名同组；重新合成 INI、渲染 YAML，65 项回归通过。 |
| 2026-11-08 23:19:36 CST (UTC+8) | `privacy-guard.sh` 新增私有 IP 检查：以本机 `override.local.ini` 与 `private-denylist.local.txt` 里的 IP 为清单，检查已跟踪文件、暂存区和全部历史，并可安装 pre-commit 钩子；起因是节点入口 IP 曾被写进公开规则源。 |
| 2026-11-08 23:34:10 CST (UTC+8) | Gist 删除无人使用的历史文件 `config.local.ini/yaml`，只保留 `houjia.local-template.ini/yaml`；同步脚本的说明同步更新。 |

## 验证

规则生成既有65项回归通过；Gist与转换服务交叉验证通过。运行时业务与模板散列详见知识库 OpenClash 项目2026-10-27验收报告。未推送本软件仓库。

## 2027-01-01 03:09:26 CST (UTC+8)

统一 AI 进程与域名策略，前置内核保护，增加 QUIC 拒绝与继续匹配，去重兜底。隔离公开构建，增加隐私检查和跨助手入口。

公开模板发布改用独立目录，默认离线，仅显式发布后回读两份公开文件。

## 2027-01-01 03:48:08 CST (UTC+8)

增加公开发布回归，验证私有覆写隔离、文件对范围以及回读缺失时停止。运行 python3 -B tools/test_publish_pair.py。

## 2027-01-01 04:16:09 CST (UTC+8)

持续集成加入配置与隔离发布回归，限制仓库权限并避免在日志打印扫描命中原文。
