"""Build the local course from README.md or run its C# examples."""

import argparse
from html import escape
from pathlib import Path
import re
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parent
SECTION = re.compile(r'^## (.+)\n<a id="([\w-]+)"></a>\n', re.M)
FENCE = re.compile(r'^~~~(\w+)\n(.*?)^~~~$', re.M | re.S)
LINK = re.compile(r'\[([^\]]+)\]\(([^)]+)\)')
TECH = re.compile(r'[A-Za-z][A-Za-z0-9_]*(?:<[A-Za-z0-9_, ?<>.]+>)?(?:\(\))?')


def inline(text):
    parts = []
    cursor = 0
    for match in LINK.finditer(text):
        parts.append(technical_text(text[cursor:match.start()]))
        label, url = match.groups()
        parts.append(f'<a href="{escape(url, quote=True)}">{escape(label)}</a>')
        cursor = match.end()
    parts.append(technical_text(text[cursor:]))
    return ''.join(parts)


def technical_text(text):
    parts = []
    cursor = 0
    for match in TECH.finditer(text):
        parts.append(escape(text[cursor:match.start()]))
        parts.append(f'<bdi dir="ltr">{escape(match[0])}</bdi>')
        cursor = match.end()
    parts.append(escape(text[cursor:]))
    return ''.join(parts)


def render_prose(text):
    blocks = []
    for paragraph in re.split(r'\n\s*\n', text.strip()):
        if not paragraph:
            continue
        if paragraph.startswith('<details>'):
            title = re.fullmatch(r'<details>\n<summary>(.+)</summary>', paragraph)[1]
            blocks.append(f'<details><summary>{inline(title)}</summary>')
        elif paragraph == '</details>':
            blocks.append(paragraph)
        elif all(line.startswith('- ') for line in paragraph.splitlines()):
            items = ''.join(f'<li>{inline(line[2:])}</li>' for line in paragraph.splitlines())
            blocks.append(f'<ul>{items}</ul>')
        else:
            blocks.append(f'<p>{inline(paragraph)}</p>')
    return '\n'.join(blocks)


def render_body(body):
    parts = []
    cursor = 0
    for match in FENCE.finditer(body):
        language, code = match.groups()
        parts.append(render_prose(body[cursor:match.start()]))
        label = 'C#' if language == 'csharp' else 'Terminal'
        parts.append(
            f'<div class="snippet"><div class="snippet-bar"><span>{label}</span>'
            '<button type="button" class="copy">کپی کد</button></div>'
            f'<pre dir="ltr" tabindex="0"><code>{escape(code.rstrip())}</code></pre></div>'
        )
        cursor = match.end()
    parts.append(render_prose(body[cursor:]))
    return '\n'.join(parts)


def build(lessons):
    nav = []
    articles = []
    groups = {'setup': 'شروع', 'filter': 'کار با لیست‌ها', 'group': 'داده و گزارش', 'practice': 'تمرین و مرور'}
    for title, identifier, body in lessons:
        if identifier in groups:
            nav.append(f'<p class="nav-group">{groups[identifier]}</p>')
        nav.append(f'<a href="#{identifier}">{inline(title)}</a>')
        articles.append(
            f'<article class="lesson" id="{identifier}" data-title="{escape(title, quote=True)}">'
            f'<h2>{inline(title)}</h2>{render_body(body)}</article>'
        )

    template = (ROOT / 'page.html').read_text(encoding='utf-8-sig')
    output = template.replace('<!-- lessons -->', '\n'.join(articles))
    output = output.replace('<!-- navigation -->', '\n'.join(nav))
    output = output.replace('<!-- count -->', str(len(lessons)))
    (ROOT / 'index.html').write_text(output, encoding='utf-8')


def run_examples(lessons):
    by_id = {identifier: body for _, identifier, body in lessons}
    dataset, models = [code for language, code in FENCE.findall(by_id['models']) if language == 'csharp']
    examples = [
        (identifier, code)
        for _, identifier, body in lessons if identifier != 'models'
        for language, code in FENCE.findall(body) if language == 'csharp'
    ]
    methods = []
    calls = []
    for index, (identifier, code) in enumerate(examples, 1):
        calls.append(fr'Console.WriteLine("\n[{index}] {identifier}");')
        calls.append(f'Example{index}();')
        uses_dataset = re.search(r'\b(products|orders|categories)\b', code)
        statements = (dataset if uses_dataset else '') + code
        methods.append(f'static void Example{index}()\n{{\n{statements}\n}}')

    sdk_major = subprocess.check_output(['dotnet', '--version'], text=True).split('.')[0]
    project = (
        '<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup>'
        '<OutputType>Exe</OutputType><ImplicitUsings>enable</ImplicitUsings>'
        f'<Nullable>enable</Nullable><TargetFramework>net{sdk_major}.0</TargetFramework>'
        '</PropertyGroup></Project>'
    )
    with tempfile.TemporaryDirectory(prefix='linq-course-') as directory:
        work = Path(directory)
        (work / 'Course.csproj').write_text(project, encoding='utf-8')
        program = '\n'.join(calls + methods + [models])
        (work / 'Program.cs').write_text(program, encoding='utf-8')
        subprocess.run(['dotnet', 'run', '--project', str(work / 'Course.csproj')], check=True)
    print(f'{len(examples)} examples executed.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', action='store_true', help='compile and run C# examples with the installed .NET SDK')
    args = parser.parse_args()
    parts = SECTION.split((ROOT / 'README.md').read_text(encoding='utf-8-sig'))
    lessons = list(zip(parts[1::3], parts[2::3], parts[3::3]))
    if args.run:
        run_examples(lessons)
    else:
        build(lessons)


if __name__ == '__main__':
    main()
