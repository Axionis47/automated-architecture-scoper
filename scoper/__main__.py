import argparse
from pathlib import Path
import sys

from .adapters.extract import RuleBasedBriefExtractor
from .adapters.render import JsonPlanRenderer, MarkdownPlanRenderer
from .application import ScopeArchitecture


def main() -> int:
    parser = argparse.ArgumentParser(description="Turn an executive brief into a four-week AI pilot scope")
    parser.add_argument("brief", help="path to a UTF-8 text brief, or - for standard input")
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown")
    args = parser.parse_args()
    renderer = JsonPlanRenderer() if args.format == "json" else MarkdownPlanRenderer()
    scoper = ScopeArchitecture(RuleBasedBriefExtractor(), renderer)
    try:
        text = sys.stdin.read() if args.brief == "-" else Path(args.brief).read_text(encoding="utf-8")
        result = scoper.run(text)
    except (OSError, ValueError) as error:
        print(f"scoper: {error}", file=sys.stderr)
        return 2
    sys.stdout.write(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
