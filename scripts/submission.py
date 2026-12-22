"""Produce a reviewer-facing ZIP without changing repository paths or Office files."""
from pathlib import Path, PurePosixPath
import hashlib
import os
import re
import subprocess
import sys
import tempfile
import zipfile
from uuid import uuid4

# Keep recognizable names at the end for references in the presentation and report.
OUTPUTS = {
    'Final.pptx': '01_期末簡報_Final.pptx',
    'Report.pdf': '02_技術白皮書_Report.pdf',
    'Final.mp4': '03_完整影片_Final.mp4',
    'Proposal.docx': '04_提案編輯版_Proposal.docx',
    'Proposal.pdf': '04_提案閱讀版_Proposal.pdf',
}
PROJECT = '專案程式與文件'
MANIFEST = f'{PROJECT}/docs/SHA256SUMS.txt'
RUNTIME = (
    'README.md', 'DESIGN.md', 'demo/Demo.html', 'data/README.md',
    'src/__init__.py', 'src/agent.py', 'src/analysis_energy.py', 'src/app.py',
    'src/download.py', 'src/evaluate.py', 'src/robustness.py',
    'tests/__init__.py', 'tests/test_project.py', 'tests/test_handover.py',
    'results/provenance/agent.py.txt', 'results/provenance/analysis_energy.py.txt',
    'results/provenance/evaluate.py.txt',
    'assets/architecture.png', 'assets/flowchart.png', 'assets/dashboard.html',
    'results/REPORT.md', 'results/sample.json', 'results/metrics.json', 'results/LICENSE',
    'results/cpu_runs.json', 'results/replication.json', 'results/checks.json', 'results/robustness.json',
    'docs/A2Z.md', 'docs/research/proposed_scheme.md', 'docs/research/evaluation_protocol.md',
    'openspec/README.md', 'openspec/validation.txt', 'openspec/config.yaml',
    'openspec/changes/energy-investigation-workflow/design.md',
    'openspec/changes/energy-investigation-workflow/proposal.md',
    'openspec/changes/energy-investigation-workflow/tasks.md',
    'openspec/changes/energy-investigation-workflow/specs/energy-investigation/spec.md',
)


def checked(valid, detail):
    if not valid:
        raise ValueError(detail)


def reader_guide(text):
    """Reuse the actual project instructions, without editorial tooling or links."""
    intro = text[:text.index('## 期末成果')]
    start = text.index('## Demo')
    end = text.index('## 重建文件和影音')
    titles = {
        'Final.pptx': '期末簡報，23 頁', 'Report.pdf': '技術白皮書，25 頁',
        'Final.mp4': '完整影片，12 分鐘', 'Proposal.docx': '提案編輯版，Word', 'Proposal.pdf': '提案閱讀版，PDF',
    }
    links = ' · '.join(f'[{titles[key]}](../{name})' for key, name in OUTPUTS.items())
    return intro + f"""## 評閱指南

{links}

- 放映簡報時點擊第 12 頁，可觀看 90 秒操作示範。完整影片的同一段落位於 05:15–06:45。
- 白皮書第 23–24 頁是 DIC3 解析，第 25 頁是 A4 橫式資訊圖。[研究架構索引](docs/A2Z.md)列出各項要求對應的頁碼。
- 直接開啟 [Demo.html](demo/Demo.html) 即可操作六個離線案例。系統模組見 [DESIGN.md](DESIGN.md)，需求與驗收情境見 [OpenSpec](openspec/README.md)，數據和限制見 [實驗紀錄](results/REPORT.md)。
- 要執行 Python 測試，請先完整解壓縮，再於本說明所在的「{PROJECT}」資料夾開啟終端機。程式與樣本均可離線測試。

""" + text[start:end].strip() + '\n'


def package_bytes(path):
    """Only Markdown has paths that differ between the repository and the ZIP."""
    if path.suffix != '.md':
        return path.read_bytes()
    text = path.read_text(encoding='utf8')
    if path.name == 'README.md' and path.parent == Path('.'):
        text = reader_guide(text)
    elif path.as_posix() == 'docs/A2Z.md':
        text = text.replace('，提案階段口頭說明見校稿區提案簡報第 10–12 頁', '')
        for key in ('Proposal.pdf', 'Report.pdf', 'Final.pptx'):
            text = text.replace(key, f'[{OUTPUTS[key]}](../../{OUTPUTS[key]})')
    for key, name in OUTPUTS.items():
        text = text.replace('deliverables/' + key, '../' + name)
    return text.encode('utf8')


def verify_project(folder, hashes):
    project = folder / PROJECT
    lines = (folder / MANIFEST).read_text(encoding='utf8').splitlines()
    recorded = {key: h for h, key in (line.split('  ', 1) for line in lines)}
    checked(recorded == hashes and len(lines) == len(hashes), 'Invalid ZIP checksums')
    for name, h in recorded.items():
        path = folder / name
        checked(hashlib.sha256(path.read_bytes()).hexdigest() == h, name)
        if path.suffix == '.md':
            text = path.read_text(encoding='utf8')
            checked('](deliverables/' not in text, f'Stale path in {name}')
            for link in re.findall(r'\]\(([^)]+)\)', text):
                if not link.startswith(('http:', 'https:', 'mailto:', '#')):
                    target = (path.parent / link.partition('#')[0]).resolve()
                    checked(target.relative_to(folder.resolve()).as_posix() in recorded, (name, link))
    env = os.environ.copy()
    env.pop('PYTHONPATH', None)
    for args in (['-m', 'unittest', '-q'], ['-m', 'src.app', '--build']):
        result = subprocess.run([sys.executable, '-B', '-S', '-X', 'utf8', *args],
                                cwd=project, env=env, capture_output=True)
        checked(result.returncode == 0, result.stderr.decode('utf8', 'replace'))
    checked(hashlib.sha256((project / 'demo/Demo.html').read_bytes()).hexdigest() == hashes[f'{PROJECT}/demo/Demo.html'],
            'Offline replay differs from the submitted copy')


def write_submission(target):
    """Verify an independent extraction before replacing the previous ZIP."""
    hashes = {}
    # Stage beside the final file to inherit its directory permissions on Windows.
    staged = target.with_name(f'.{target.stem}-{uuid4().hex}.tmp')
    try:
        with zipfile.ZipFile(staged, 'x', zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
            def add(source, name):
                data = package_bytes(source)
                archive.writestr(zipfile.ZipInfo.from_file(source, name), data, compress_type=zipfile.ZIP_DEFLATED)
                hashes[name] = hashlib.sha256(data).hexdigest()
            for key, name in OUTPUTS.items():
                add(target.parent / key, name)
            for path in RUNTIME:
                add(Path(path), PROJECT + '/' + path)
            manifest = ''.join(f'{h}  {name}\n' for name, h in sorted(hashes.items()))
            archive.writestr(zipfile.ZipInfo.from_file('README.md', MANIFEST), manifest,
                             compress_type=zipfile.ZIP_DEFLATED)
        with zipfile.ZipFile(staged) as archive:
            names = archive.namelist()
            checked(archive.testzip() is None, 'ZIP CRC')
            checked(len(names) == len(hashes) + 1 == len({p.casefold() for p in names}), 'Duplicate file')
            checked([n for n in names if '/' not in n] == list(OUTPUTS.values()), 'Unexpected top-level files')
            checked(len({PurePosixPath(n).stem.casefold() for n in names if '/' not in n}) == len(OUTPUTS),
                    'Top-level names must remain distinguishable when extensions are hidden')
            checked({n.split('/')[0] for n in names if '/' in n} == {PROJECT}, 'Unexpected extra folder')
            checked(not any('deliverables' in PurePosixPath(n).parts for n in names), 'Extra output layer')
            checked({n for n in names if n.endswith(('.pptx', '.pdf', '.docx', '.mp4', '.srt', '.zip'))}
                    == set(OUTPUTS.values()), 'Unexpected document or video')
            checked({n for n in names if n.endswith('.html')} == {f'{PROJECT}/demo/Demo.html', f'{PROJECT}/assets/dashboard.html'},
                    'Unexpected HTML copy')
            with tempfile.TemporaryDirectory(prefix='submission-') as tmp:
                archive.extractall(tmp)
                verify_project(Path(tmp), hashes)
        staged.replace(target)
    finally:
        staged.unlink(missing_ok=True)
    return len(hashes) + 1
