"""Read-only checks for the regression Markdown template (Python 3.9+)."""
import argparse
import re
from pathlib import Path
from urllib.parse import unquote
from graphlib import TopologicalSorter, CycleError


def cells(line):
    return [v.strip().strip("`") for v in re.split(r"(?<!\\)\|", line.strip().removeprefix("|").removesuffix("|"))]


def rows(content, fields, label, errors):
    lines = content.splitlines()
    found = False
    for i, line in enumerate(lines[:-1]):
        header = cells(line)
        if not set(fields).issubset(header) or not re.fullmatch(r"[ |:\t-]+", lines[i + 1]):
            continue
        found = True
        for j in range(i + 2, len(lines)):
            if "|" not in lines[j]:
                break
            values = cells(lines[j])
            if len(values) != len(header):
                errors.append(f"{label}:{j+1} 表格列数错误")
                continue
            yield dict(zip(header, values))
    if not found:
        errors.append(f"{label} 缺少表格 {fields}")


def ids(value):
    return {v.strip().strip("`") for v in re.split("[,，、]", value)} - {"", "无"}


def check_case(path, index, errors):
    key = index["用例ID"]
    ready = index["就绪状态"] == "READY"
    content = path.read_text(encoding="utf-8")
    if not re.search(rf"(?m)^# +`?{re.escape(key)}`?(?:\s|$)", content):
        errors.append(f"{path} 标题与索引 ID 不一致 {key}")
    sections = re.split(r"(?m)^#{2,4} +(\d+)\. *[^\n]*", content)
    bodies = dict(zip(sections[1::2], sections[2::2]))
    for i in range(1, 12):
        if not bodies.get(str(i), "").strip():
            errors.append(f"{path} 缺少第 {i} 节内容")

    for field in ("接口组", "就绪状态", "依赖用例"):
        match = re.search(rf"(?m)^(?:- )?{field}[：:](.*)$", bodies.get("1", ""))
        value = match[1].strip().strip("`") if match else ""
        expected = index[field]
        same = ids(value) == ids(expected) if field == "依赖用例" else value == expected
        if not value or not same:
            errors.append(f"{path} {field} 缺失或与索引不一致")

    def records(section, fields):
        result = {}
        for row in rows(bodies.get(section, ""), fields, path, errors):
            key = row[fields[0]]
            if not key or key in result:
                errors.append(f"{path} {fields[0]} 为空或重复 {key}")
            if ready and any(not row[f] for f in fields):
                errors.append(f"{path} READY 行未填完整 {key}")
            result[key] = row
        if not result:
            errors.append(f"{path} 第 {section} 节缺少记录")
        return result

    checks = records("7", ["检查项ID", "数据来源", "对象及查询条件", "查询方式",
                           "预期数据/变化", "检查时机", "待留存的脱敏证据"])
    criteria = records("8", ["验收项ID", "验收内容", "关联检查项ID", "明确判定规则", "必须通过"])
    if not any(r["必须通过"] == "是" for r in criteria.values()):
        errors.append(f"{path} 没有必需验收项")
    for key, row in criteria.items():
        refs = ids(row["关联检查项ID"])
        if not refs or not refs <= checks.keys() or row["必须通过"] not in {"是", "否"}:
            errors.append(f"{path} 验收映射或必需性无效 {key}")
        elif ready and row["必须通过"] == "是":
            required = [row] + [checks[ref] for ref in refs]
            if any("TODO" in value for item in required for value in item.values()):
                errors.append(f"{path} 必需验收仍有 TODO {key}")

    results = set()
    for row in rows(bodies.get("10", ""), ["验收项ID", "预期", "实际", "脱敏证据", "状态"], path, errors):
        if any(row[f] for f in ("实际", "脱敏证据", "状态")):
            errors.append(f"{path} 结果模板预填了运行结果")
        if row["验收项ID"] in results or not row["预期"]:
            errors.append(f"{path} 结果模板重复或缺少预期")
        results.add(row["验收项ID"])
    if results != criteria.keys():
        errors.append(f"{path} 结果模板与验收项不一致")
    return criteria.keys()


def validate(root):
    errors, graph, criteria, paths = [], {}, {}, set()
    guide = root / "regression_guidance.md"
    if not guide.exists():
        guide = root / "regression_guidence.md"
    content = guide.read_text(encoding="utf-8")
    fields = ["用例ID", "接口组", "就绪状态", "相对文件链接", "依赖用例"]
    for row in rows(content, fields, guide, errors):
        key, group, status, link, deps = (row[f] for f in fields)
        if not key or key in graph:
            errors.append(f"用例ID 为空或重复 {key}")
        graph[key] = ids(deps)
        if status not in {"READY", "NOT_READY"} or not deps:
            errors.append(f"{key} 就绪状态或依赖未明确")
        match = re.fullmatch(r"\[.+?\]\((.+)\)", link)
        path = (root / unquote(match[1] if match else link)).resolve()
        base = (root / "cases").resolve()
        if (not path.is_relative_to(base) or not path.is_file() or path.suffix != ".md"
                or path.parent not in {base, base / group} or path in paths):
            errors.append(f"{key} 链接失效、分组错误或路径重复 {link}")
            continue
        paths.add(path)
        criteria[key] = check_case(path, row, errors)

    for key, deps in graph.items():
        if deps - graph.keys():
            errors.append(f"{key} 缺失依赖 {sorted(deps - graph.keys())}")
    try:
        TopologicalSorter(graph).prepare()
    except CycleError as exc:
        errors.append(f"循环依赖 {exc.args[1]}")

    covered = set()
    fields = ["用例ID", "验收项ID", "缺口或排除原因"]
    for row in rows(content, fields, guide, errors):
        key, refs, reason = (row[f] for f in fields)
        if key == "无" and refs == "无" and reason and reason != "无":
            continue
        if not ids(refs) or not ids(refs) <= criteria.get(key, set()):
            errors.append(f"覆盖映射无效 {key} {refs}")
        covered.add(key)
    if graph.keys() - covered:
        errors.append(f"缺少覆盖映射 {sorted(graph.keys() - covered)}")
    if not graph:
        errors.append("未找到活跃用例，请核实范围")
    return errors


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="docs/regression")
    try:
        issues = validate(parser.parse_args().root)
    except (OSError, UnicodeError) as exc:
        parser.error(str(exc))
    if issues:
        raise SystemExit("\n".join(issues))
    print("结构校验通过，业务语义需另行复核")
