#!/usr/bin/env python3
"""检查或备份后同步全局规则，保留管理区块外的本机约定。"""

import argparse
import hashlib
import os
import shutil
import stat
import sys
import tempfile
from datetime import datetime
from pathlib import Path


BEGIN = "<!-- BEGIN gpt-configuration: https://github.com/yushengsheng/gpt-configuration -->"
END = "<!-- END gpt-configuration -->"


def updated_document(original, template):
    text = original.decode("utf-8-sig")
    newline = "\r\n" if b"\r\n" in original else "\n"
    body = template.decode("utf-8-sig").replace("\r\n", "\n").strip()
    digest = hashlib.sha256(body.encode("utf-8")).hexdigest()
    block = newline.join((BEGIN, f"<!-- Template SHA256: {digest} -->", "",
                          body.replace("\n", newline), "", END))
    if not text.strip():
        text = block + newline
    else:
        if text.count(BEGIN) != 1 or text.count(END) != 1:
            raise ValueError("全局文件缺少唯一管理区块，请先人工合并；未覆盖现有文件。")
        start = text.index(BEGIN)
        finish = text.index(END)
        if finish < start:
            raise ValueError("管理区块标记顺序错误；未覆盖现有文件。")
        text = text[:start] + block + text[finish + len(END):]
    bom = b"\xef\xbb\xbf" if original.startswith(b"\xef\xbb\xbf") else b""
    return bom + text.encode("utf-8")


def reject_links(path):
    for item in (path, *path.parents):
        if not item.exists() and not item.is_symlink():
            continue
        attributes = getattr(item.lstat(), "st_file_attributes", 0)
        if item.is_symlink() or attributes & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0):
            raise ValueError("目标路径含链接或 Junction，请先明确实际位置；未写入。")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--codex-home", type=Path,
                        default=Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")))
    parser.add_argument("--template", type=Path,
                        default=Path(__file__).resolve().parent / "templates/codex-global-agents.md")
    parser.add_argument("--apply", action="store_true", help="备份后写入；默认只检查")
    args = parser.parse_args()
    target = args.codex_home.expanduser().absolute() / "AGENTS.md"
    reject_links(target)
    override = target.with_name("AGENTS.override.md")
    if override.exists() and override.read_bytes().strip():
        raise ValueError("存在优先生效的 AGENTS.override.md，请先核对覆盖内容；未写入。")
    original = target.read_bytes() if target.exists() else b""
    updated = updated_document(original, args.template.read_bytes())
    if updated == original:
        print("全局规则与模板一致，本机区块已保留。")
        return 0
    if not args.apply:
        print("全局规则与模板存在差异；使用 --apply 备份后同步。")
        return 1

    backup = target.parent / "backups/global-rules" / (
        datetime.now().strftime("%Y%m%d-%H%M%S-%f") + "-AGENTS.md")
    reject_links(backup)
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        backup.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(target, backup)
        if backup.read_bytes() != original:
            raise OSError("备份校验失败；未写入。")
    if (target.read_bytes() if target.exists() else b"") != original:
        raise OSError("全局规则在检查后发生变化；未覆盖。")

    descriptor, staging = tempfile.mkstemp(prefix=".AGENTS-", suffix=".new", dir=target.parent)
    with os.fdopen(descriptor, "wb") as handle:
        handle.write(updated)
        handle.flush()
        os.fsync(handle.fileno())
    if target.exists():
        os.chmod(staging, stat.S_IMODE(target.stat().st_mode))
    os.replace(staging, target)
    print("已同步全局规则并保留本机区块；原文件已备份。")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError) as error:
        print(f"同步失败：{error}", file=sys.stderr)
        sys.exit(2)
