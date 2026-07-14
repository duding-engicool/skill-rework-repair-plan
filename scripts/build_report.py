#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""返工 / 返修处置方案生成器。

读取结构化数据（具体不符合品 + 客户要求），输出纯文字版(.txt)与 Markdown(.md)
两份处置方案，默认写入用户当前工作目录（可用 --out-dir 指定）。

内置小样本：某批次连接器引脚共面度超差（具体不符合品 + 客户要求），直接运行
`python build_report.py` 即可产出样例 txt+md。
"""
import argparse
import json
import os
import sys

# 内置小样本：具体不符合品处置（演示用，非真实数据）
SAMPLE = {
    "tag": "CONN-XY-24P_20260615",
    "date": "2026-07-14",
    "product": "连接器 CONN-XY-24P / 批次 20260615",
    "customer": "客户A（新能源车企）",
    "customer_req": "引脚共面度 ≤0.10mm（图纸 DWG-XY-024）；超差件须客户书面让步方可出货，否则按报废处理。",
    "nonconformance": ("引脚共面度实测 0.13–0.18mm（三坐标测量，5 件抽样全超差）；"
                       "批次 2000 件已隔离待定；违反图纸 DWG-XY-024 共面度≤0.10mm 要求。"),
    "disposition": "返工",
    "nature": ("返工：使不合格品达到原有规定要求（共面度≤0.10mm），可原用途放行，"
               "因恢复原判据，无需客户让步。"),
    "impact": ("共面度超差致插接不到位、接触电阻升高、整车电气连接风险；"
               "不影响绝缘与机械强度，外观无影响；违反客户图纸接受准则。"),
    "steps": [
        {"no": 1, "name": "取件与定位", "do": "从隔离区领取超差件，放入专用校正夹具定位于基准面",
         "key": "确认只取本批次隔离件，不与合格品混放", "check": "核对批次标签与隔离区记录"},
        {"no": 2, "name": "局部加热压平", "do": "引脚根部局部加热软化后，用工装将引脚压平至共面度≤0.10mm",
         "key": "控温避免镀层损伤；逐pin 压平不得跳pin", "check": "过程目检引脚无变形/开裂"},
        {"no": 3, "name": "冷却与复测", "do": "自然冷却后三坐标测量共面度",
         "key": "冷却充分后方可测量，防热胀误判", "check": "三坐标读数≤0.10mm 判合格"},
    ],
    "verification": ("三坐标测量：每批次首件 + 按客户来料 AQL 抽检；共面度 ≤0.10mm 判合格；"
                     "任一件 >0.10mm 则整批复返工；因恢复原要求，无需客户让步。"),
    "traceability": ("返工件贴绿色返工圆点标识；记录返工日期/操作员/复测数据；"
                     "批次由隔离区转返工区，ERP 录入返工工单号 RW-20260615-01。"),
    "risk": ("若压平后引脚镀层损伤或开裂 → 隔离报 MRB，转报废或客户让步；"
             "若设备能力无法稳定复现≤0.10mm → 停线报工艺/质量/客户。"),
}


def build_md(d):
    lines = []
    lines.append(f"# 返工 / 返修处置方案\n")
    lines.append(f"> 产品/批次：{d.get('product','—')}  ")
    lines.append(f"> 客户：{d.get('customer','—')}  ")
    lines.append(f"> 处置结论：**{d.get('disposition','—')}**\n")
    lines.append("## 一、不符合摘要（客观信息）\n")
    lines.append(d.get("nonconformance", "（待补充：缺陷性质、部位、数量、证据/测量、违反哪项要求）") + "\n")
    lines.append("## 二、客户要求与合规约束\n")
    lines.append(d.get("customer_req", "（待补充：客户接受准则 / 让步规则 / 是否需客户书面批准）") + "\n")
    lines.append("## 三、处置结论与性质\n")
    lines.append(f"**处置结论**：{d.get('disposition','—')}\n")
    lines.append(d.get("nature", "（待补充：返工=恢复原要求；返修=降级/让步；说明合规边界）") + "\n")
    lines.append("## 四、影响分析\n")
    lines.append(d.get("impact", "（待补充：功能/性能/寿命/安全法规/外观/客户要求 各维度影响）") + "\n")
    lines.append("## 五、返工 / 返修步骤（针对性）\n")
    for s in d.get("steps", []):
        lines.append(f"**步骤{s.get('no','')}：{s.get('name','')}**")
        lines.append(f"- 怎么做：{s.get('do','')}")
        lines.append(f"- 【关键】{s.get('key','')}")
        lines.append(f"- 检查方法：{s.get('check','')}")
        lines.append("")
    lines.append("## 六、修复后验证判定准则（锚定客户要求）\n")
    lines.append(d.get("verification", "（待补充：判定标准直接引用客户原始要求 + 抽样方案 + 复测方法）") + "\n")
    lines.append("## 七、标识与追溯\n")
    lines.append(d.get("traceability", "（待补充：返工标识 / 记录 / 批次流转 / 系统录入）") + "\n")
    lines.append("## 八、风险与升级路径\n")
    lines.append(d.get("risk", "（待补充：新损伤处理 / 能力不足停线 / 安全特性强制报废）") + "\n")
    lines.append("> 处置性质以 MRB 结论与授权批准为准；涉及客户让步须取得客户书面批准。本方案为依据客观信息与客户要求形成的处置建议。")
    return "\n".join(lines)


def build_txt(d):
    L = []
    L.append("=" * 52)
    L.append("返工 / 返修处置方案")
    L.append("=" * 52)
    L.append(f"产品/批次：{d.get('product','—')}")
    L.append(f"客户：{d.get('customer','—')}")
    L.append(f"处置结论：{d.get('disposition','—')}")
    L.append("")
    L.append("一、不符合摘要（客观信息）")
    L.append("-" * 48)
    L.append(d.get("nonconformance", "（待补充：缺陷性质、部位、数量、证据/测量、违反哪项要求）"))
    L.append("")
    L.append("二、客户要求与合规约束")
    L.append("-" * 48)
    L.append(d.get("customer_req", "（待补充：客户接受准则 / 让步规则 / 是否需客户书面批准）"))
    L.append("")
    L.append("三、处置结论与性质")
    L.append("-" * 48)
    L.append(f"处置结论：{d.get('disposition','—')}")
    L.append(d.get("nature", "（待补充：返工=恢复原要求；返修=降级/让步；说明合规边界）"))
    L.append("")
    L.append("四、影响分析")
    L.append("-" * 48)
    L.append(d.get("impact", "（待补充：功能/性能/寿命/安全法规/外观/客户要求 各维度影响）"))
    L.append("")
    L.append("五、返工 / 返修步骤（针对性）")
    L.append("-" * 48)
    for s in d.get("steps", []):
        L.append(f"步骤{s.get('no','')}：{s.get('name','')}")
        L.append(f"  怎么做：{s.get('do','')}")
        L.append(f"  【关键】{s.get('key','')}")
        L.append(f"  检查方法：{s.get('check','')}")
        L.append("")
    L.append("六、修复后验证判定准则（锚定客户要求）")
    L.append("-" * 48)
    L.append(d.get("verification", "（待补充：判定标准直接引用客户原始要求 + 抽样方案 + 复测方法）"))
    L.append("")
    L.append("七、标识与追溯")
    L.append("-" * 48)
    L.append(d.get("traceability", "（待补充：返工标识 / 记录 / 批次流转 / 系统录入）"))
    L.append("")
    L.append("八、风险与升级路径")
    L.append("-" * 48)
    L.append(d.get("risk", "（待补充：新损伤处理 / 能力不足停线 / 安全特性强制报废）"))
    L.append("")
    L.append("注：处置性质以 MRB 结论与授权批准为准；涉及客户让步须取得客户书面批准。")
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", help="JSON 输入文件路径（缺省用内置小样本）")
    ap.add_argument("--out-dir", help="输出目录（缺省为当前工作目录）")
    ap.add_argument("--format", choices=["txt", "md", "all"], default="all", help="输出格式，默认 all")
    a = ap.parse_args()

    if a.input:
        try:
            data = json.load(open(a.input, encoding="utf-8"))
        except Exception as e:
            print(json.dumps({"status": "error", "message": str(e)}, ensure_ascii=False))
            sys.exit(1)
    else:
        data = SAMPLE

    out_dir = a.out_dir or os.getcwd()
    os.makedirs(out_dir, exist_ok=True)

    date_tag = "".join(ch for ch in data.get("date", "样例").replace("-", "")) or "样例"
    tag = "".join(ch for ch in data.get("tag", data.get("product", "处置方案"))
                  if ch.isalnum() or ch in "一二三四五六七八九十-_") or "处置方案"
    base = f"返工返修处置方案_{tag}_{date_tag}"

    result = {}
    if a.format in ("md", "all"):
        md_out = os.path.join(out_dir, base + ".md")
        open(md_out, "w", encoding="utf-8").write(build_md(data))
        result["md"] = md_out
    if a.format in ("txt", "all"):
        txt_out = os.path.join(out_dir, base + ".txt")
        open(txt_out, "w", encoding="utf-8").write(build_txt(data))
        result["txt"] = txt_out

    print(json.dumps({"status": "success", **result}, ensure_ascii=False))


if __name__ == "__main__":
    main()
