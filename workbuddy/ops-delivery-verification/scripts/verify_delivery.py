#!/usr/bin/env python3
"""交付物基础体检：存在性、非空、常见格式结构、占位符告警。

不依赖第三方库。只做基础检查，不能替代业务口径复核或真实打开预览。
"""

import argparse
import json
import re
import sys
import zipfile
from pathlib import Path

PLACEHOLDER_RE = re.compile(r"\b(?:TODO|FIXME|XXX)\b|待补充|占位符", re.IGNORECASE)

ZIP_REQUIRED = {
    ".xlsx": {"[Content_Types].xml", "xl/workbook.xml"},
    ".xlsm": {"[Content_Types].xml", "xl/workbook.xml"},
    ".docx": {"[Content_Types].xml", "word/document.xml"},
    ".pptx": {"[Content_Types].xml", "ppt/presentation.xml"},
}

IMAGE_SIGNATURES = {
    ".png": b"\x89PNG\r\n\x1a\n",
    ".jpg": b"\xff\xd8\xff",
    ".jpeg": b"\xff\xd8\xff",
    ".gif": b"GIF87a",
    ".webp": b"RIFF",
}


def read_text(path: Path) -> str:
    for enc in ("utf-8-sig", "utf-8", "gbk"):
        try:
            return path.read_text(encoding=enc)
        except UnicodeDecodeError:
            continue
    return path.read_text(encoding="utf-8", errors="ignore")


def add_check(result, ok, message, *, fatal=True):
    if ok:
        result["checks"].append(message)
    elif fatal:
        result["status"] = "FAIL"
        result["checks"].append("失败：" + message)
    else:
        result["warnings"].append(message)


def check_placeholders(result, text, strict):
    hits = sorted(set(m.group(0) for m in PLACEHOLDER_RE.finditer(text)))
    if not hits:
        result["checks"].append("未发现占位符")
        return
    msg = "发现占位符：" + ", ".join(hits)
    if strict:
        add_check(result, False, msg)
    else:
        result["warnings"].append(msg)


def check_one(path: Path, strict_placeholders: bool) -> dict:
    result = {
        "path": str(path),
        "status": "PASS",
        "size": None,
        "checks": [],
        "warnings": [],
    }

    if not path.exists():
        add_check(result, False, "文件不存在")
        return result
    if not path.is_file():
        add_check(result, False, "路径不是文件")
        return result

    size = path.stat().st_size
    result["size"] = size
    add_check(result, size > 0, "文件存在且非空")

    ext = path.suffix.lower()

    if ext in ZIP_REQUIRED:
        if not zipfile.is_zipfile(path):
            add_check(result, False, f"{ext} 不是有效压缩包结构")
            return result
        with zipfile.ZipFile(path) as zf:
            names = set(zf.namelist())
            missing = sorted(required for required in ZIP_REQUIRED[ext] if required not in names)
        add_check(result, not missing, f"{ext} 结构完整" if not missing else f"{ext} 缺少成员：{missing}")

    elif ext == ".xls":
        result["warnings"].append("旧版 .xls 无法用本脚本校验结构，请实际打开确认")

    elif ext in {".html", ".htm"}:
        text = read_text(path)
        add_check(result, bool(re.search(r"<!doctype\s+html|<html", text, re.IGNORECASE)), "包含 HTML 文档标记")
        if not re.search(r"<title[^>]*>\s*\S+", text, re.IGNORECASE):
            result["warnings"].append("未发现非空 <title>")
        else:
            result["checks"].append("存在非空 <title>")
        check_placeholders(result, text, strict_placeholders)

    elif ext == ".json":
        try:
            json.loads(read_text(path))
            result["checks"].append("JSON 可解析")
        except Exception as exc:
            add_check(result, False, f"JSON 不可解析：{exc}")

    elif ext in {".md", ".txt", ".csv", ".py", ".mjs", ".js", ".ts", ".css"}:
        text = read_text(path)
        add_check(result, bool(text.strip()), "文本非空")
        check_placeholders(result, text, strict_placeholders)

    elif ext in IMAGE_SIGNATURES:
        with path.open("rb") as fh:
            head = fh.read(16)
        sig = IMAGE_SIGNATURES[ext]
        add_check(result, head.startswith(sig), f"图片签名匹配 {ext}", fatal=False)

    else:
        result["warnings"].append("未知类型，仅检查存在且非空")

    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="交付物基础体检")
    parser.add_argument("paths", nargs="+", help="待检查的文件路径")
    parser.add_argument("--json", action="store_true", help="以 JSON 输出")
    parser.add_argument("--strict-placeholders", action="store_true", help="把占位符视为失败")
    args = parser.parse_args()

    results = [check_one(Path(p), args.strict_placeholders) for p in args.paths]

    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        for r in results:
            mark = "PASS" if r["status"] == "PASS" else "FAIL"
            size = "" if r["size"] is None else f" ({r['size']} bytes)"
            print(f"[{mark}] {r['path']}{size}")
            for item in r["checks"]:
                print(f"  - {item}")
            for item in r["warnings"]:
                print(f"  ! {item}")

    return 1 if any(r["status"] == "FAIL" for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
