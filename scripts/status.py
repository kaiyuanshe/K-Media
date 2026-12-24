import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
CHANNELS = (
    "website-zh", "website-en", "wechat", "shipinhao", "bilibili",
    "youtube", "linkedin", "x", "facebook", "github",
)
CHANNEL_STATES = {"planned", "published", "skipped"}
FIELD = re.compile(r"([a-zA-Z_][a-zA-Z0-9_-]*):(?:[ ]+(.*)|$)")
QUOTED = re.compile(r"""("(?:[^"\\]|\\.)*"|'(?:[^']|'')*')(?:[ ]+#.*)?""")


class FrontmatterError(ValueError):
    def __init__(self, line, message):
        super().__init__(message)
        self.line = line


@dataclass
class Fields:
    values: dict = field(default_factory=dict)
    lines: dict = field(default_factory=dict)

    def add(self, key, value, line):
        if key in self.values:
            raise FrontmatterError(line, f"字段重复：{key}")
        self.values[key] = value
        self.lines[key] = line


@dataclass
class Frontmatter:
    fields: Fields = field(default_factory=Fields)
    channels: list = field(default_factory=list)


def read_field(text, line):
    match = FIELD.fullmatch(text)
    if not match:
        raise FrontmatterError(line, "需要使用 key: value 格式")
    return match[1], match[2] or ""


def without_comment(raw):
    return re.split(r"(?:^|[ ]+)#", raw, maxsplit=1)[0].rstrip()


def read_scalar(raw, line):
    if raw.startswith(('"', "'")):
        match = QUOTED.fullmatch(raw)
        if not match:
            raise FrontmatterError(line, "引号未闭合或引号后有多余内容")
        quoted = match[1]
        if quoted.startswith("'"):
            return quoted[1:-1].replace("''", "'")
        try:
            return json.loads(quoted)
        except ValueError as error:
            raise FrontmatterError(line, "双引号字符串含有不支持的转义") from error

    value = without_comment(raw)
    if value and (value[0] in "[{]}|>&*!%@`" or re.search(r":[ ]|:$", value)):
        raise FrontmatterError(line, "只支持单行标量，含特殊字符的文本请加引号")
    return value


def read_authors(raw, line):
    if not raw.startswith("["):
        return read_scalar(raw, line)
    decoder = json.JSONDecoder()
    try:
        authors, end = decoder.raw_decode(raw)
    except ValueError as error:
        raise FrontmatterError(line, "作者列表中的每个值都需要用双引号括起来") from error
    remainder = raw[end:]
    if any(not isinstance(author, str) for author in authors) or without_comment(remainder):
        raise FrontmatterError(line, "作者列表只支持双引号字符串")
    return authors


def read_frontmatter(path):
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    if not lines or lines[0].rstrip() != "---":
        raise FrontmatterError(1, "文件第一行必须是 frontmatter 的 ---")

    result = Frontmatter()
    in_channels = False
    item_indent = None
    for number, raw in enumerate(lines[1:], start=2):
        if raw.rstrip() == "---":
            return result
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if "\t" in raw[:len(raw) - len(raw.lstrip())]:
            raise FrontmatterError(number, "请用空格缩进")

        text = raw.lstrip().rstrip()
        indent = len(raw) - len(raw.lstrip())
        if in_channels and text.startswith("- "):
            if item_indent is not None and indent != item_indent:
                raise FrontmatterError(number, "渠道列表项的缩进必须一致")
            item_indent = indent
            item = Fields()
            result.channels.append(item)
            key, value = read_field(text[2:], number)
            item.add(key, read_scalar(value, number), number)
        elif indent:
            if not in_channels or item_indent is None or indent != item_indent + 2:
                raise FrontmatterError(number, "渠道字段应与该列表项首行的字段对齐")
            key, value = read_field(text, number)
            result.channels[-1].add(key, read_scalar(value, number), number)
        else:
            key, value = read_field(text, number)
            in_channels = False
            if key == "channels":
                channel_value = without_comment(value)
                if channel_value not in ("", "[]"):
                    raise FrontmatterError(number, "channels 必须使用多行列表或空列表 []")
                in_channels = not channel_value
                parsed = None
            elif key == "authors":
                parsed = read_authors(value, number)
            else:
                parsed = read_scalar(value, number)
            result.fields.add(key, parsed, number)

    raise FrontmatterError(len(lines), "缺少结束 frontmatter 的 ---")


def load_frontmatter(path, report):
    try:
        return read_frontmatter(path)
    except FrontmatterError as error:
        report(path, error.line, str(error))
    except (OSError, UnicodeError) as error:
        report(path, 1, f"无法读取文件：{error}")
    return None


def check_channels(path, article, report):
    if article.fields.values.get("status") == "final" and not article.channels:
        report(path, article.fields.lines["status"], "定稿至少要列一个渠道")
    result = {}
    for item in article.channels:
        first_line = next(iter(item.lines.values()))
        channel = item.values.get("channel")
        if channel not in CHANNELS:
            report(path, item.lines.get("channel", first_line), f"无效的渠道：{channel or '未填写'}")
        elif channel in result:
            report(path, item.lines["channel"], f"渠道重复：{channel}")
        else:
            result[channel] = item.values

        status = item.values.get("status")
        if status not in CHANNEL_STATES:
            report(path, item.lines.get("status", first_line), "渠道状态必须为 planned、published 或 skipped")
        if status == "published":
            for name in ("url", "date"):
                if not item.values.get(name, "").strip():
                    report(path, item.lines.get(name, item.lines["status"]),
                           f"已发布的渠道必须填写 {name}")
    return result


def collect_articles(root, report):
    articles = []
    for path in sorted((root / "content").glob("*/*/index.md")):
        if any(part.startswith("_") for part in path.relative_to(root / "content").parts[:-1]):
            continue
        chinese = load_frontmatter(path, report)
        english_path = path.with_name("index.en.md")
        has_english = english_path.exists()
        if has_english:
            english = load_frontmatter(english_path, report)
            if english and english.fields.values.get("translation_of") != "index.md":
                report(english_path, english.fields.lines.get("translation_of", 1),
                       "英文版须填写 translation_of: index.md")
        if chinese:
            articles.append((chinese.fields.values, has_english, check_channels(path, chinese, report)))
    return sorted(articles, key=lambda article: article[0].get("date", ""), reverse=True)


def table_text(value):
    value = escape(" ".join(value.splitlines()), quote=False)
    return re.sub(r"([\\|`*_\[\]])", r"\\\1", value)


def channel_cell(record):
    status = record.get("status")
    if status == "published":
        url = quote(record["url"].strip(), safe=":/?#[]@!$&'()*+,;=%-._~")
        return f"[✅](<{url}>)"
    if status == "planned":
        return "⏳"
    return "—"


def render_status(articles):
    headers = ["日期", "标题", "类型", "英文版", *CHANNELS]
    generated = datetime.now(timezone.utc).isoformat(timespec="seconds")
    lines = [
        "# 发布状态表", "",
        "本文件由 scripts/status.py 生成，请勿手改。", "",
        f"生成时间（UTC）\x20{generated}", "",
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    for fields, has_english, channels in articles:
        cells = [table_text(fields.get(key, "")) for key in ("date", "title", "type")]
        cells.append("有" if has_english else "无")
        cells.extend(channel_cell(channels.get(channel, {})) for channel in CHANNELS)
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


def main(argv=None, root=ROOT):
    parser = argparse.ArgumentParser(description="检查发布记录并生成状态表")
    parser.add_argument("--check", action="store_true", help="只检查稿件，不写状态表")
    args = parser.parse_args(argv)
    errors = []

    def report(path, line, message):
        errors.append(f"{path.relative_to(root)}:{line}: {message}")

    articles = collect_articles(root, report)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        print(f"检查失败，共 {len(errors)} 处问题。", file=sys.stderr)
        return 1
    if args.check:
        print(f"检查通过，共 {len(articles)} 篇稿件。")
        return 0

    try:
        (root / "STATUS.md").write_text(render_status(articles), encoding="utf-8")
    except OSError as error:
        print(f"STATUS.md: 无法写入：{error}", file=sys.stderr)
        return 1
    print(f"已生成 STATUS.md，共 {len(articles)} 篇稿件。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
