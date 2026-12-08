from pathlib import Path
import re


def main() -> None:
    root = Path("output")
    if not root.exists():
        return

    # New format: {category}_{mode}_{image}_{timestamp}[_partN].(docx|txt)
    new_pattern = re.compile(
        r"^(?P<category>.+?)_(?:full|incremental)_(?:img|noimg)_(?P<ts>\d{8}_\d{6})(?:_part\d+)?\.(?:docx|txt)$"
    )
    # Legacy format: {category}_{timestamp}.docx
    old_pattern = re.compile(r"^(?P<category>.+?)_(?P<ts>\d{8}_\d{6})\.docx$")
    # 按 (分类, 时间戳) 分组，同一次运行的所有分卷视为一组
    run_groups: dict[tuple[str, str], list[Path]] = {}

    for path in root.iterdir():
        if not path.is_file():
            continue
        match = new_pattern.match(path.name)
        if not match:
            match = old_pattern.match(path.name)
        if not match:
            continue
        run_groups.setdefault((match.group("category"), match.group("ts")), []).append(path)

    # Keep latest 3 runs for each category separately.
    category_runs: dict[str, list[tuple[str, list[Path]]]] = {}
    for (category, ts), paths in run_groups.items():
        category_runs.setdefault(category, []).append((ts, paths))

    for _, runs in category_runs.items():
        runs.sort(key=lambda x: x[0], reverse=True)
        for _, paths in runs[3:]:
            for path in paths:
                path.unlink(missing_ok=True)


if __name__ == "__main__":
    main()