# 返工 / 返修处置方案生成（rework-repair-plan）

依据**具体不符合品的客观信息**与**客户要求**，制定针对性的返工或返修处置方案（处置结论 + 针对性步骤 + 验证准则 + 标识追溯 + 升级路径）。

> 本技能产出"针对具体不符合品的处置方案"，不是通用返工返修作业指导书（SOP）。若需通用 SOP，见 `参考技能/SOP作业指导书`。

## 它能做什么

- 区分**返工（恢复原要求）/ 返修（让步使用）/ 报废建议**，并提示合规边界。
- 验证判定准则**锚定客户原始要求**，而非泛泛"目视合格"。
- 内置小样本（某批次连接器引脚共面度超差 + 客户要求），即时产出 txt + md。

## 产出物

- `返工返修处置方案_<产品批次>_<YYYYMMDD>.txt`：纯文字版，可直接打印流转 / 评审。
- `返工返修处置方案_<产品批次>_<YYYYMMDD>.md`：结构化 Markdown 方案。

## 快速开始

```bash
# 直接运行，使用内置小样本产出样例 txt+md
python scripts/build_report.py

# 或基于自有 JSON 数据生成（写入指定目录）
python scripts/build_report.py --input 你的数据.json --out-dir ./output
```

## 输入字段（JSON，缺项标「待补充」）

| 字段 | 说明 |
|------|------|
| `product` | 产品 / 批次 |
| `customer` | 客户 |
| `customer_req` | 客户要求：接受准则 / 让步规则 / 是否需客户书面批准 |
| `nonconformance` | 客观不符合信息：缺陷 / 部位 / 数量 / 证据 / 违反哪项要求 |
| `disposition` | 处置结论：返工 / 返修 / 报废建议 |
| `nature` | 处置性质说明（返工=恢复原要求；返修=降级/让步） |
| `impact` | 影响分析（功能/性能/寿命/安全法规/外观/客户要求） |
| `steps` | 针对性返工/返修步骤（do/key/check） |
| `verification` | 修复后验证判定准则（锚定客户要求） |
| `traceability` | 标识与追溯 |
| `risk` | 风险与升级路径 |

## 联动

根因/CAPA → `8d-report-assistant`；当班异常 → `qrqc-quick-response`；防错固化 → `poka-yoke-design`；变化点 → `change-point-management`；正式变更 → `change-management-ecn-dcn`；通用 SOP → `参考技能/SOP作业指导书`。
