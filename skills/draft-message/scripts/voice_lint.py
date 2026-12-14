#!/usr/bin/env python3
"""Check a draft against the voice in ../references/voice.md.

  voice_lint.py [FILE]
      Read FILE, or standard input, and print one line per problem:
      ERROR for what the voice never allows, WARNING for wording that
      usually reads as generated but can be right in context.
      Exits 1 when there is an error.

Code spans and fenced blocks are skipped. pr-feedback imports `check` and
adds the rules that are specific to review comments. Standard library only.
"""

from __future__ import annotations

import re
import sys

CODE = re.compile(r"```.*?```|`[^`\n]*`", re.S)
EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B50\u2B55\u2705\u274C\u2753\u2757]")

ERRORS = [
    (re.compile("\u2014"), "em dash; use a period, a comma, a colon or parentheses"),
    (re.compile(r"\s\u2013\s"), "en dash used as a dash; use a period, a comma, a colon or parentheses"),
    (
        re.compile(
            r"\bas an ai\b|\bai[- ](generated|assisted|written)\b|"
            r"\b(generated|written|drafted|created) (by|with) (an? )?"
            r"(ai|llms?|model|claude|chatgpt|copilot|gemini|gpt[-\w.]*|agent)\b",
            re.I,
        ),
        "says the text came from AI or a model",
    ),
]

WARNINGS = [
    (
        re.compile(
            r"\bi noticed\b|\bit seems\b|\bit looks like\b|\bgreat (job|work)\b|"
            r"\bnice work\b|\blet me know\b|\bhope this helps\b|\bfeel free\b|"
            r"\bjust a suggestion\b|\byou might want to\b|\bconsider refactoring\b|"
            r"\boverall,|\bit'?s (worth|important to) not(e|ing)\b|\bkeep in mind\b|"
            r"\bin (summary|conclusion)\b|(^|[.!?]\s+)(additionally|furthermore|moreover),",
            re.I | re.M,
        ),
        "filler phrase",
    ),
    (
        re.compile(
            r"\bensure[sd]?\b|\brobust(ly)?\b|\bseamless(ly)?\b|\bleverag(e|es|ing)\b|"
            r"\bdelve\b|\bcrucial\b|\bcomprehensive\b|\butiliz(e|es|ing)\b|"
            r"\benhanc(e|es|ed|ing)\b|\bstreamlin(e|es|ed|ing)\b|\bfoster(s|ed|ing)?\b|"
            r"\bshowcas(e|es|ed|ing)\b|\bunderscor(es|ed|ing) (the|that|how|why|its|this)\b|"
            r"\bpivotal\b|\bfacilitat(e|es|ed|ing)\b|\btestament\b|\bmeticulous(ly)?\b",
            re.I,
        ),
        "buzzword",
    ),
    (
        re.compile(
            r"\bnot (just|only|merely|simply)\b|\bisn'?t (just|only|merely|simply)\b|"
            r"\b(isn'?t|is not|it'?s not|that'?s not) [^.?!\n]{1,60}, (it'?s|it is|but)\b|"
            r"\brather than\b",
            re.I,
        ),
        "contrast; keep it only when the other side is the real old behavior or a real option",
    ),
    (
        re.compile(
            r",\s+(ensuring|highlighting|underscoring|emphasizing|reflecting|symbolizing|"
            r"showcasing|fostering|enhancing|improving|making|allowing|enabling|providing|"
            r"contributing to|paving)\b|, which (improves|ensures|enhances|helps|allows|enables)\b",
            re.I,
        ),
        "'-ing' tail that grades the change; say what it changes for whom, or cut it",
    ),
    (
        re.compile(r"\b(serves?|served|serving|acts?|acting|stands?|standing) as (a|an|the|our|its|their)\b", re.I),
        "say 'is' or 'has'",
    ),
    (
        re.compile(
            r"\b(key|crucial|pivotal|vital|significant|major) (step|role|moment|milestone|shift)\b|"
            r"\blays? the (groundwork|foundation)\b|\bpav(e|es|ed|ing) the way\b|\bsets? the stage\b|"
            r"\b(this|that) matters\b|\bmatters because\b|\bmarks? a (shift|turning point|milestone)\b",
            re.I,
        ),
        "importance claim; say what it does instead",
    ),
    (
        re.compile(
            r"\bwhile (preserving|retaining|keeping|maintaining)\b|"
            r"\b(preserv|retain|maintain)(e|es|ed|ing|s)? (the )?(existing|current|original) "
            r"(behaviou?r|functionality)\b|\bno (functional|behaviou?ral) changes?\b|"
            r"\baddress(ed|es|ing)? (the |all )?(review(er)?'?s? )?(feedback|comments)\b",
            re.I,
        ),
        "process talk; say what you changed and how you checked it",
    ),
    (
        re.compile(
            r"\bpotentially\b|\bin (some|certain) (edge )?cases\b|"
            r"\b(cause|lead to|introduce) (some |potential |unexpected )?(issues|problems)\b|"
            r"\bbased on (the )?available information\b",
            re.I,
        ),
        "hedge; name the case, or ask it as a question",
    ),
    (
        re.compile(
            r"\bbest practices?\b|\b(generally|widely|commonly) (considered|recommended|accepted|regarded)\b|"
            r"\bindustry[- ]standard\b|\bexperts? (say|agree|recommend)\b",
            re.I,
        ),
        "unnamed authority; point to the rule (file and line, or a doc) or cut it",
    ),
    (
        re.compile(
            r"\byou'?re (absolutely|totally|completely) right\b|\bgreat (question|point|catch|suggestion)\b|"
            r"\b(carefully|thoroughly) (reviewed|checked|considered)\b|"
            r"\b(sorry|apologi[sz]e) for (any|the) (confusion|inconvenience)\b|"
            r"\bhappy to (make|change|adjust|update|help)\b|\b(certainly|of course|absolutely)!",
            re.I,
        ),
        "service-desk tone; answer, or say what you changed",
    ),
    (
        re.compile(
            r"\b(improv(e|es|ed|ing)|better|increas(e|es|ed|ing)) (the )?(code )?"
            r"(readability|maintainability|clarity|consistency|code quality)\b|"
            r"\bmore (readable|maintainable)\b|\bcleaner code\b",
            re.I,
        ),
        "quality word; name the concrete consequence instead",
    ),
    (re.compile(r"\bin (connection|association) with\b", re.I), "vague link; say how the two are related"),
    (re.compile(r"\S - \S"), "spaced hyphen used as a dash; rephrase"),
    (
        re.compile(r"\bcopilot\b|\bAI\b|\bagents?\b|\bllms?\b|\bchatgpt\b|\bclaude\b|\bgemini\b|\bgpt-?\d|"
                   r"\blanguage models?\b", re.I),
        "mentions AI, a model or an agent; keep only if it is the subject",
    ),
    (
        re.compile(
            r"\bв рамках\b|\bданн(ый|ая|ое|ого|ой|ом|ую)\b|\bявля(ется|ются)\b|\bосуществ\w*|"
            r"\bна текущий момент\b|\bв целях\b|\bмною было\b",
            re.I,
        ),
        "official Russian; write it the way people write in a work chat",
    ),
    (
        re.compile(
            r"\bдобрый день\b|\bнадеюсь,? у (тебя|вас) всё хорошо\b|\bхотел(а)? уточнить\b|"
            r"\bхочу обратить внимание\b|\bзаранее спасибо\b|\bбуду рад(а)? обратной связи\b|"
            r"\bесли будут вопросы\b",
            re.I,
        ),
        "Russian padding",
    ),
    (
        re.compile(
            r"\bне просто [^.?!\n]{1,60}, а\b|\bиграет (ключевую|важную|решающую) роль\b|"
            r", (что )?позволя(ет|я)\b|, обеспечива(ет|я)\b|, подч[её]ркива(ет|я)\b",
            re.I,
        ),
        "Russian shape that reads as generated; say it directly",
    ),
]


def prose(text: str) -> str:
    """The text without code spans and fenced blocks."""
    return CODE.sub("", text)


def check(text: str) -> tuple[list[str], list[str]]:
    """Errors and warnings for one piece of text, as display strings."""
    body = prose(text)
    errors = [label for pattern, label in ERRORS if pattern.search(body)]
    if EMOJI.search(body):
        errors.append("emoji")
    warnings = []
    for pattern, label in WARNINGS:
        match = pattern.search(body)
        if match:
            warnings.append(f"{label} ({match.group(0).strip()!r})")
    return errors, warnings


def main(argv: list[str]) -> int:
    if len(argv) > 1:
        sys.exit("usage: voice_lint.py [FILE]")
    if argv:
        with open(argv[0], encoding="utf-8") as handle:
            text = handle.read()
    else:
        text = sys.stdin.read()
    errors, warnings = check(text)
    for warning in warnings:
        print(f"WARNING {warning}")
    for error in errors:
        print(f"ERROR {error}")
    print("OK" if not errors else f"{len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
