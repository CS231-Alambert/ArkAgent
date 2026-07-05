"""Rule checker engine — loads rules from config.rules_path and applies them.

Rules are YAML/JSON files with check definitions. Each rule has:
  name, pattern (regex), severity (ERROR/WARN/INFO), message, category
"""
import json
import re
import yaml
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Rule:
    name: str
    pattern: str
    severity: str = "WARN"
    message: str = ""
    category: str = "general"
    enabled: bool = True

    def check_line(self, line: str) -> bool:
        """Return True if line matches this rule."""
        if not self.enabled:
            return False
        return bool(re.search(self.pattern, line))


@dataclass
class RuleViolation:
    file: str
    line: int
    rule_name: str
    severity: str
    message: str
    code: str


@dataclass
class CheckerRegistry:
    rules: list[Rule] = field(default_factory=list)

    def load_from_dir(self, rules_dir: Path) -> int:
        """Load all .json and .yaml rule files from a directory."""
        loaded = 0
        if not rules_dir.exists():
            return 0

        for fpath in sorted(rules_dir.glob("*.json")) + sorted(rules_dir.glob("*.yaml")) + sorted(rules_dir.glob("*.yml")):
            try:
                if fpath.suffix == '.json':
                    data = json.loads(fpath.read_text(encoding='utf-8'))
                else:
                    data = yaml.safe_load(fpath.read_text(encoding='utf-8'))

                rules_data = data if isinstance(data, list) else data.get('rules', [])
                for r in rules_data:
                    if isinstance(r, dict) and 'pattern' in r:
                        self.rules.append(Rule(
                            name=r.get('name', fpath.stem),
                            pattern=r['pattern'],
                            severity=r.get('severity', 'WARN'),
                            message=r.get('message', ''),
                            category=r.get('category', 'general'),
                            enabled=r.get('enabled', True),
                        ))
                        loaded += 1
            except Exception:
                continue

        return loaded

    def check_file(self, file_path: Path, project_root: Path) -> list[RuleViolation]:
        """Run all rules against a single file."""
        violations: list[RuleViolation] = []
        try:
            content = file_path.read_text(encoding='utf-8')
        except Exception:
            return violations

        rel = str(file_path.relative_to(project_root))
        for lineno, line in enumerate(content.splitlines(), 1):
            stripped = line.strip()
            if stripped.startswith('//') or stripped.startswith('*'):
                continue
            for rule in self.rules:
                if rule.check_line(stripped):
                    violations.append(RuleViolation(
                        file=rel,
                        line=lineno,
                        rule_name=rule.name,
                        severity=rule.severity,
                        message=rule.message or f"Rule '{rule.name}' matched",
                        code=stripped[:80],
                    ))

        return violations


# Built-in rules (always available, even without rule files)
BUILTIN_RULES = [
    Rule("var-declaration", r"\bvar\s+", "ERROR", "Use let/const instead of var", "syntax"),
    Rule("any-type", r":\s*(any|unknown)\b", "ERROR", "Avoid any/unknown types in ArkTS", "syntax"),
    Rule("delete-operator", r"\bdelete\s+", "ERROR", "delete operator forbidden in ArkTS", "syntax"),
    Rule("eval-call", r"\beval\s*\(", "ERROR", "eval() forbidden in ArkTS", "syntax"),
    Rule("obj-bracket-access", r'\w+\s*\["[^"]*"\]', "WARN", "Use dot notation instead of obj['key']", "style"),
    Rule("for-in-loop", r"\bfor\s*\(.*\s+in\s+", "ERROR", "for...in forbidden, use for...of or forEach", "syntax"),
    Rule("hardcoded-secret", r'(api[_-]?key|token|secret|password)\s*[:=]\s*["\'][\w-]{8,}', "ERROR",
         "Possible hardcoded secret", "security"),
    Rule("font-size-on-layout", r'(Column|Row|Stack|Flex|List|Grid)\s*\([^)]*\)\s*\{[^}]*\.(fontSize|fontColor)\(',
         "WARN", "fontSize/fontColor on layout component", "component"),
    Rule("shape-no-stroke", r'(Circle|Ellipse|Line|Polyline|Polygon)\s*\(', "INFO",
         "Shape components need .stroke() to be visible", "component"),
    Rule("deprecated-ohos-import", r'from\s+["\']@ohos\.', "ERROR",
         "Use @kit.* imports instead of @ohos.* (API 12+)", "imports"),
]
