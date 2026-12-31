#!/usr/bin/env python3
"""AI 永恒记忆库小工具：初始化、检查、搜索、打包你的 AI 记忆文件夹。

只用 Python 自带功能，不用装任何包。
用法见 README.md，或运行：python memory_kit.py --help
"""
import argparse
import hashlib
import json
import re
import shutil
import sys
import zipfile
from pathlib import Path

REQUIRED_FILES = ["唤醒指令.md", "人格.md", "思维方式.md", "记忆.md"]
TEMPLATE_DIR = Path(__file__).parent / "templates"

# 常见密钥长相：只提醒，不打印原文，避免把秘密抄进日志
SECRET_PATTERNS = [
    (re.compile(r"sk-[A-Za-z0-9_-]{16,}"), "疑似 API 密钥（sk- 开头）"),
    (re.compile(r"ghp_[A-Za-z0-9]{20,}"), "疑似 GitHub 令牌（ghp_ 开头）"),
    (re.compile(r"AKIA[0-9A-Z]{16}"), "疑似 AWS 密钥"),
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "私钥文件内容"),
    (re.compile(r"(?i)(password|passwd|密码)\s*[:：=]\s*\S+"), "疑似写了明文密码"),
]
WIKI_LINK = re.compile(r"\[\[([^\]|#]+)")


def cmd_init(args):
    target = Path(args.folder)
    target.mkdir(parents=True, exist_ok=True)
    created, skipped = [], []
    for name in REQUIRED_FILES:
        dest = target / name
        if dest.exists() and not args.force:
            skipped.append(name)
            continue
        shutil.copyfile(TEMPLATE_DIR / name, dest)
        created.append(name)
    for name in created:
        print(f"已创建 {target / name}")
    for name in skipped:
        print(f"已存在，跳过 {target / name}（想覆盖加 --force）")
    print("\n下一步：把四篇里的【待填写】换成你自己的内容，再运行 check 检查。")
    return 0


def iter_markdown(folder):
    return sorted(p for p in Path(folder).rglob("*.md") if ".git" not in p.parts)


def check_vault(folder):
    """返回 (问题列表, 提醒列表)。问题=必须修，提醒=建议看。"""
    folder = Path(folder)
    problems, warnings = [], []
    if not folder.is_dir():
        return [f"文件夹不存在：{folder}"], []
    for name in REQUIRED_FILES:
        if not (folder / name).is_file():
            problems.append(f"缺了必需文件：{name}")
    names = {p.stem for p in iter_markdown(folder)}
    for path in iter_markdown(folder):
        text = path.read_text(encoding="utf-8", errors="replace")
        rel = path.relative_to(folder)
        if not text.strip():
            problems.append(f"{rel} 是空的")
        todo = text.count("【待填写】")
        if todo:
            warnings.append(f"{rel} 还有 {todo} 处【待填写】没填")
        for pattern, label in SECRET_PATTERNS:
            if pattern.search(text):
                problems.append(f"{rel} 里{label}，请删掉，密钥不要放进记忆库")
        for link in WIKI_LINK.findall(text):
            if link.strip() not in names:
                warnings.append(f"{rel} 链接了不存在的笔记：[[{link.strip()}]]")
    return problems, warnings


def cmd_check(args):
    problems, warnings = check_vault(args.folder)
    for item in problems:
        print(f"✗ {item}")
    for item in warnings:
        print(f"! {item}")
    if problems:
        print(f"\n检查没通过：{len(problems)} 个问题，{len(warnings)} 个提醒。")
        return 1
    print(f"✓ 检查通过（{len(warnings)} 个提醒）。这个记忆库可以打包带走了。")
    return 0


def cmd_search(args):
    folder = Path(args.folder)
    hits = 0
    for path in iter_markdown(folder):
        for lineno, line in enumerate(
            path.read_text(encoding="utf-8", errors="replace").splitlines(), 1
        ):
            if args.keyword in line:
                print(f"{path.relative_to(folder)}:{lineno}: {line.strip()}")
                hits += 1
    print(f"\n共找到 {hits} 处。")
    return 0 if hits else 1


def setup_vault(folder, ai_name=None, owner=None):
    """一键部署第一步：建库（不覆盖已有内容），填好名字，返回检查结果。"""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    for name in REQUIRED_FILES:
        dest = folder / name
        if not dest.exists():
            shutil.copyfile(TEMPLATE_DIR / name, dest)
    if ai_name:
        for name in ["唤醒指令.md", "人格.md"]:
            path = folder / name
            text = path.read_text(encoding="utf-8")
            text = text.replace("【待填写：AI 的名字】", ai_name)
            text = text.replace("- 名字：【待填写】", f"- 名字：{ai_name}", 1)
            path.write_text(text, encoding="utf-8")
    if owner:
        path = folder / "人格.md"
        text = path.read_text(encoding="utf-8")
        text = text.replace("- 怎么称呼我：【待填写】", f"- 怎么称呼我：{owner}", 1)
        path.write_text(text, encoding="utf-8")
        path = folder / "记忆.md"
        text = path.read_text(encoding="utf-8")
        text = text.replace("- 称呼：【待填写】", f"- 称呼：{owner}", 1)
        path.write_text(text, encoding="utf-8")
    return check_vault(folder)


def cmd_setup(args):
    problems, warnings = setup_vault(args.folder, args.ai_name, args.owner)
    print(f"记忆库已建好：{args.folder}（已有文件没有覆盖）")
    for item in problems:
        print(f"✗ {item}")
    for item in warnings:
        print(f"! {item}")
    print("\n下一步：让 agent 按 docs/内容提示词.md 自己写三篇核心内容，再运行 check。")
    return 1 if problems else 0


def cmd_pack(args):
    folder = Path(args.folder)
    problems, _ = check_vault(folder)
    if problems:
        print("打包前检查没通过，先修好这些：")
        for item in problems:
            print(f"✗ {item}")
        return 1
    out = Path(args.out) if args.out else Path(f"{folder.name}.zip")
    manifest = {}
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(folder.rglob("*")):
            if path.is_dir() or ".git" in path.parts or path == out:
                continue
            data = path.read_bytes()
            arc = str(path.relative_to(folder))
            manifest[arc] = hashlib.sha256(data).hexdigest()
            zf.writestr(arc, data)
        zf.writestr("清单.json", json.dumps(manifest, ensure_ascii=False, indent=2))
    print(f"✓ 已打包 {len(manifest)} 个文件到 {out}")
    print("把这个压缩包带到任何一个 AI 那里，解开，把四篇发给它，它就能接上。")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="AI 永恒记忆库小工具")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("init", help="新建一个记忆库文件夹（四篇模板）")
    p.add_argument("folder")
    p.add_argument("--force", action="store_true", help="覆盖已有文件")
    p.set_defaults(func=cmd_init)

    p = sub.add_parser("check", help="检查记忆库：缺文件、空文件、密钥、断链接")
    p.add_argument("folder")
    p.set_defaults(func=cmd_check)

    p = sub.add_parser("search", help="在记忆库里搜一个词")
    p.add_argument("folder")
    p.add_argument("keyword")
    p.set_defaults(func=cmd_search)

    p = sub.add_parser("setup", help="一键部署：建库并填好名字（不覆盖已有内容）")
    p.add_argument("folder")
    p.add_argument("--ai-name", help="AI 伙伴的名字")
    p.add_argument("--owner", help="怎么称呼主人")
    p.set_defaults(func=cmd_setup)

    p = sub.add_parser("pack", help="检查通过后打包成 zip，方便带走")
    p.add_argument("folder")
    p.add_argument("-o", "--out", help="输出的 zip 文件名")
    p.set_defaults(func=cmd_pack)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
