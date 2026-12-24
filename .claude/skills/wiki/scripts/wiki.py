"""Checks, updates and publishes the wiki in wiki/.

Usage, from anywhere in the repository:

  wiki.py status       what changed on main since the wiki was last checked
  wiki.py check        look for broken links and cut-off articles
  wiki.py check --fix  the same, after correcting line numbers in links to code
  wiki.py publish      check, then commit wiki/ alone, open a pull request, merge
  wiki.py hook         what the Stop hook runs: all of it, if main has moved on

The hook does nothing unless main has changed since the last check and the
GitHub account signed in here can push, so a plain clone never starts a run.
It works in a temporary folder and leaves the person's checkout alone.
"""

from __future__ import annotations

import argparse
import contextlib
import datetime
import json
import os
import pathlib
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from typing import Iterator

MAIN = 'origin/main'
WIKI = 'wiki'
# Holds the commit on main that the wiki was last checked against.
STAMP = f'{WIKI}/.checked'
TOOL_DIR = '.claude/skills/wiki'
# Set for the Claude that writes the wiki, so its own Stop hook does nothing.
RUNNING = 'HOUSEKEEPER_WIKI_RUNNING'
WORKTREE_PREFIX = 'housekeeper-wiki-'
CLAUDE_TIMEOUT_SECONDS = 30 * 60
COMMAND_TIMEOUT_SECONDS = 120
WRITING_ATTEMPTS = 2

_LINK = re.compile(r'(?<!!)\[([^\]]*)\]\(([^)\s]+)\)')
_FENCE = re.compile(r'^(```|~~~).*?^\1[^\n]*$', re.MULTILINE | re.DOTALL)


class WikiError(Exception):
    """A reason to stop that a person should read."""


def run(
    *command: str,
    cwd: pathlib.Path,
    env: dict[str, str] | None = None,
    timeout: int = COMMAND_TIMEOUT_SECONDS,
) -> str:
    """Runs a command and returns what it printed.

    Raises:
        WikiError: If it fails, can't be found, or takes too long.
    """
    try:
        done = subprocess.run(
            command,
            cwd=cwd,
            env={**os.environ, **(env or {})},
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as err:
        raise WikiError(f'{command[0]} did not finish: {err}') from err
    if done.returncode != 0:
        detail = (done.stderr.strip() or done.stdout.strip())[-2000:]
        raise WikiError(f'{" ".join(command[:4])} failed: {detail}')
    return done.stdout.strip()


def succeeds(*command: str, cwd: pathlib.Path) -> bool:
    """Says whether a command exits without an error."""
    try:
        run(*command, cwd=cwd)
    except WikiError:
        return False
    return True


# Links and pages.


def find_line(lines: list[str], name: str, old: int) -> int | None:
    """Finds the line a name is on now.

    Args:
        lines: The file's lines.
        name: The text to look for.
        old: The line number the link has.

    Returns:
        The old number if it's still right, else the only line that defines the
        name, else the nearest line that has it. None if the name is gone.
    """
    if 1 <= old <= len(lines) and name in lines[old - 1]:
        return old
    bare = re.escape(name.removesuffix('()'))
    definition = re.compile(
        rf'^\s*(?:(?:async )?def |class |function )?{bare}\s*(?:\(|=|:)')
    defined = [n for n, line in enumerate(lines, 1) if definition.match(line)]
    if len(defined) == 1:
        return defined[0]
    found = [n for n, line in enumerate(lines, 1) if name in line]
    return min(found, key=lambda n: abs(n - old)) if found else None


def check_page(
    root: pathlib.Path, page: pathlib.Path, fix: bool
) -> tuple[list[str], set[pathlib.Path]]:
    """Checks one page's links to files in the repository.

    Args:
        root: The repository's folder.
        page: The page to check.
        fix: Whether to correct line numbers in the page.

    Returns:
        The problems found, and the files the page links to.
    """
    text = page.read_text(encoding='utf-8')
    where = page.relative_to(root)
    problems = []
    targets = set()

    def visit(match: re.Match[str]) -> str:
        label, href = match.groups()
        if re.match(r'[a-z][a-z0-9+.-]*:', href, re.I) or href.startswith('#'):
            return match.group(0)
        path, _, anchor = href.partition('#')
        target = (page.parent / path).resolve()
        if not target.is_relative_to(root) or not target.exists():
            problems.append(f'{where}: nothing at {href}')
            return match.group(0)
        targets.add(target)
        line = re.fullmatch(r'L(\d+)(?:-L\d+)?', anchor)
        if not line or not target.is_file():
            return match.group(0)
        name = re.search(r'`([^`]+)`', label)
        if not name:
            problems.append(f'{where}: {href} needs a name in backticks')
            return match.group(0)
        old = int(line.group(1))
        lines = target.read_text(encoding='utf-8').splitlines()
        now = find_line(lines, name.group(1), old)
        if now is None:
            problems.append(f'{where}: `{name.group(1)}` is not in {path}')
        elif now != old:
            if fix:
                return f'[{label}]({path}#L{now})'
            problems.append(
                f'{where}: `{name.group(1)}` moved from {href} to line {now}')
        return match.group(0)

    # Links inside code blocks are examples, so they are left out.
    pieces = []
    position = 0
    for fence in _FENCE.finditer(text):
        pieces.append(_LINK.sub(visit, text[position:fence.start()]))
        pieces.append(fence.group(0))
        position = fence.end()
    pieces.append(_LINK.sub(visit, text[position:]))
    new = ''.join(pieces)
    if fix and new != text:
        page.write_text(new, encoding='utf-8')
    return problems, targets


def check(root: pathlib.Path, fix: bool = False) -> list[str]:
    """Checks the whole wiki and returns the problems, one per line."""
    root = root.resolve()
    wiki = root / WIKI
    front = wiki / 'README.md'
    if not front.is_file():
        return [f'{WIKI}/README.md is missing']
    problems = []
    pages = []
    for path in sorted(wiki.rglob('*')):
        where = path.relative_to(root)
        if path.is_symlink():
            problems.append(f'{where}: links to files are not allowed')
        elif path.is_file() and path.suffix == '.md':
            pages.append(path)
        elif path.is_file() and path != root / STAMP:
            problems.append(f'{where}: only .md files belong in {WIKI}/')

    links = {}
    neutral = root / 'manual/tools/check_neutral.sh'
    for page in pages:
        found, links[page] = check_page(root, page, fix)
        problems += found
        try:
            run('bash', str(neutral), str(page), cwd=root)
        except WikiError as err:
            problems.append(f'{page.relative_to(root)}: {err}')

    # The context files lead into the wiki, so their links have to hold too.
    for page in sorted((root / 'context').glob('*.md')):
        problems += check_page(root, page, fix=False)[0]

    # The articles are a web, not a list: each has ways in and out besides the
    # main page.
    articles = set(pages) - {front}
    for page in sorted(articles):
        where = page.relative_to(root)
        others = articles - {page}
        if page.parent != wiki:
            problems.append(f'{where}: articles sit directly in {WIKI}/')
        if page not in links[front]:
            problems.append(f'{where}: the main page does not list it')
        if len(articles) > 1 and not links[page] & others:
            problems.append(f'{where}: it links to no other article')
        if len(articles) > 1 and not any(page in links[p] for p in others):
            problems.append(f'{where}: no other article links to it')
    return problems


# What has changed.


def last_checked(root: pathlib.Path, ref: str) -> str | None:
    """Returns the commit the wiki at ref was checked against, if usable."""
    try:
        commit = run('git', 'show', f'{ref}:{STAMP}', cwd=root)
    except WikiError:
        return None
    if not re.fullmatch(r'[0-9a-f]{40}', commit):
        return None
    known = ('git', 'cat-file', '-e', f'{commit}^{{commit}}')
    # A cloud session's clone may not go back far enough to have it.
    if not succeeds(*known, cwd=root):
        succeeds('git', 'fetch', '-q', 'origin', commit, cwd=root)
    return commit if succeeds(*known, cwd=root) else None


def changes(root: pathlib.Path) -> str | None:
    """Lists the files outside wiki/ that changed on main since the last check.

    Returns:
        The list, empty if nothing changed, or None if there's no wiki yet or
        no telling what it was checked against.
    """
    commit = last_checked(root, MAIN)
    if commit is None:
        return None
    return run('git', 'diff', '--name-status', commit, MAIN, '--', '.',
               f':(exclude){WIKI}', cwd=root)


# Publishing.


def github_repo(root: pathlib.Path) -> str:
    """Returns owner/name, from where origin points."""
    url = run('git', 'remote', 'get-url', 'origin', cwd=root)
    match = re.search(r'github\.com[:/]([\w.-]+/[\w.-]+?)(?:\.git)?/?$', url)
    if not match:
        raise WikiError('origin is not a GitHub repository')
    return match.group(1)


def commit_wiki(root: pathlib.Path, base: str) -> str | None:
    """Commits wiki/ from this folder on top of main.

    It uses its own index, so the current branch and anything staged stay as
    they are.

    Args:
        root: The folder with the updated wiki.
        base: The commit on main the wiki was checked against.

    Returns:
        The new commit, or None if main already has exactly this.
    """
    (root / STAMP).write_text(f'{base}\n', encoding='utf-8')
    with tempfile.TemporaryDirectory() as folder:
        env = {'GIT_INDEX_FILE': str(pathlib.Path(folder) / 'index')}
        run('git', 'read-tree', MAIN, cwd=root, env=env)
        run('git', 'add', '--all', '--force', '--', WIKI, cwd=root, env=env)
        tree = run('git', 'write-tree', cwd=root, env=env)
    if tree == run('git', 'rev-parse', f'{MAIN}^{{tree}}', cwd=root):
        return None
    message = (f'Update the wiki to {base[:12]}\n\n'
               'Co-Authored-By: Claude <noreply@anthropic.com>')
    return run('git', 'commit-tree', tree, '-p', MAIN, '-m', message, cwd=root)


def publish(root: pathlib.Path) -> str:
    """Checks the wiki here and merges it into main through a pull request.

    Returns:
        A sentence that says what happened.

    Raises:
        WikiError: If the wiki has problems, describes code that isn't on main,
            was changed on main meanwhile, or GitHub won't merge it.
    """
    problems = check(root, fix=True)
    if problems:
        raise WikiError('the wiki has problems:\n' + '\n'.join(problems))
    repo = github_repo(root)
    run('git', 'fetch', '-q', 'origin', 'main', cwd=root)
    base = run('git', 'merge-base', 'HEAD', MAIN, cwd=root)
    if run('git', 'diff', '--name-only', base, '--', '.',
           f':(exclude){WIKI}', cwd=root):
        raise WikiError('the code here is not what is on main, and the wiki '
                        'describes main. Merge the build first.')
    if run('git', 'diff', '--name-only', base, MAIN, '--', WIKI, cwd=root):
        raise WikiError('the wiki changed on main meanwhile. Start again from '
                        'the newest main.')
    commit = commit_wiki(root, base)
    if commit is None:
        return 'Nothing to publish: main already has this wiki.'

    branch = f'claude/wiki-{base[:12]}-{int(time.time())}'
    run('git', 'push', '-q', 'origin', f'{commit}:refs/heads/{branch}',
        cwd=root)
    body = ('Brings `wiki/` up to date with main at '
            f'{base}. Only `wiki/` changes. The links and pages passed '
            '`wiki.py check`; nobody has read the text.\n\n'
            '🤖 Generated with [Claude Code](https://claude.com/claude-code)')
    pull = json.loads(run(
        'gh', 'api', f'repos/{repo}/pulls',
        '-f', f'title=Update the wiki to {base[:12]}',
        '-f', f'head={branch}', '-f', 'base=main', '-f', f'body={body}',
        cwd=root))
    # GitHub works out whether it can merge a moment after the pull request
    # opens. Anything but a clean state (a failed check, say) is left open.
    state = 'unknown'
    for _ in range(12):
        time.sleep(5)
        state = json.loads(run(
            'gh', 'api', f'repos/{repo}/pulls/{pull["number"]}',
            cwd=root))['mergeable_state']
        if state == 'clean':
            break
    if state != 'clean':
        raise WikiError(f'not merged ({state}), left open: {pull["html_url"]}')
    run('gh', 'api', '-X', 'PUT',
        f'repos/{repo}/pulls/{pull["number"]}/merge',
        '-f', 'merge_method=squash', '-f', f'sha={commit}', cwd=root)
    succeeds('gh', 'api', '-X', 'DELETE',
             f'repos/{repo}/git/refs/heads/{branch}', cwd=root)
    return f'Merged {pull["html_url"]}'


# The background run.


def write_pages(root: pathlib.Path, task: str) -> None:
    """Has a separate Claude write the wiki in a folder.

    It can read and edit files there and nothing else: no shell, no network
    tools. Git and GitHub stay with this script.
    """
    prompt = (f'Read {TOOL_DIR}/SKILL.md and follow it to update the wiki in '
              'this folder, which is the newest main. You have no shell: do '
              'the reading and writing, and the script that started you runs '
              f'the check and publishes. Edit only {WIKI}/. {task}')
    run('claude', '-p', prompt,
        '--tools', 'Read,Glob,Grep,Edit,Write',
        '--permission-mode', 'acceptEdits', '--strict-mcp-config',
        cwd=root, env={RUNNING: '1'}, timeout=CLAUDE_TIMEOUT_SECONDS)


def remove_worktree(root: pathlib.Path, folder: pathlib.Path) -> None:
    """Removes a temporary checkout that this script made."""
    succeeds('git', 'worktree', 'remove', '--force', str(folder), cwd=root)
    shutil.rmtree(folder, ignore_errors=True)
    succeeds('git', 'worktree', 'prune', cwd=root)


@contextlib.contextmanager
def main_worktree(root: pathlib.Path) -> Iterator[pathlib.Path]:
    """Gives a temporary checkout of main, and removes it afterwards."""
    # A run that was cut off leaves its checkout behind. The lock is held, so
    # any that are here now are from such a run.
    listed = run('git', 'worktree', 'list', '--porcelain', cwd=root)
    for line in listed.splitlines():
        old = pathlib.Path(line.partition('worktree ')[2])
        if old.name.startswith(WORKTREE_PREFIX):
            remove_worktree(root, old)
    folder = pathlib.Path(tempfile.mkdtemp(prefix=WORKTREE_PREFIX)).resolve()
    try:
        run('git', 'worktree', 'add', '-q', '--detach', str(folder), MAIN,
            cwd=root)
        yield folder
    finally:
        remove_worktree(root, folder)


@contextlib.contextmanager
def only_one(lock: pathlib.Path) -> Iterator[bool]:
    """Gives True if no other run is going on in this clone."""
    try:
        os.kill(int(lock.read_text()), 0)
        yield False
        return
    except (OSError, ValueError):
        # No lock, or the run that made it is gone.
        lock.unlink(missing_ok=True)
    try:
        with lock.open('x') as file:
            file.write(str(os.getpid()))
    except FileExistsError:
        yield False
        return
    try:
        yield True
    finally:
        lock.unlink(missing_ok=True)


def update(root: pathlib.Path, changed: str | None) -> str:
    """Writes, checks and publishes an update from a clean copy of main."""
    if changed is None:
        task = 'There is no usable wiki yet, or no telling how old it is.'
    else:
        task = f'Files changed since the last check:\n{changed}'
    with main_worktree(root) as folder:
        for _ in range(WRITING_ATTEMPTS):
            write_pages(folder, task)
            problems = check(folder, fix=True)
            if not problems:
                return publish(folder)
            task = 'It is written, but has these problems. Fix them:\n'
            task += '\n'.join(problems)
    raise WikiError('the wiki still has problems:\n' + '\n'.join(problems))


def hook(root: pathlib.Path) -> None:
    """Updates the wiki if a build has landed on main since the last check."""
    if os.environ.get(RUNNING):
        return
    # Ending the session ends this too. Leave through the cleanup.
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(1))
    git_dir = pathlib.Path(run(
        'git', 'rev-parse', '--path-format=absolute', '--git-common-dir',
        cwd=root))
    failed = git_dir / 'wiki-update-failed'

    def log(text: str) -> None:
        now = datetime.datetime.now().isoformat(timespec='seconds')
        with (git_dir / 'wiki-update.log').open('a', encoding='utf-8') as file:
            file.write(f'{now} {text}\n')

    with only_one(git_dir / 'wiki-update.lock') as mine:
        if not mine:
            return
        try:
            repo = github_repo(root)
            run('git', 'fetch', '-q', 'origin', 'main', cwd=root)
            changed = changes(root)
            if changed == '':
                return
            # Main has to have the skill before a run there can follow it.
            run('git', 'cat-file', '-e', f'{MAIN}:{TOOL_DIR}/SKILL.md',
                cwd=root)
            if run('gh', 'api', f'repos/{repo}', '--jq', '.permissions.push',
                   cwd=root) != 'true':
                return
        except WikiError:
            # Offline, no gh, or not the owner's clone: not a problem here.
            return
        head = run('git', 'rev-parse', MAIN, cwd=root)
        # One try for each state of main, so a failure can't repeat every turn.
        if failed.is_file() and failed.read_text().strip() == head:
            return
        log(f'updating to {head[:12]}')
        try:
            log(update(root, changed))
        except WikiError as err:
            failed.write_text(head)
            log(f'stopped: {err}')
            message = f'The background wiki update stopped: {err}'
            print(json.dumps({'systemMessage': message}))


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument(
        'command', choices=('status', 'check', 'publish', 'hook'))
    parser.add_argument('--fix', action='store_true')
    args = parser.parse_args()
    here = pathlib.Path('.')
    if args.command == 'hook':
        here = pathlib.Path(os.environ.get('CLAUDE_PROJECT_DIR', '.'))
    try:
        root = pathlib.Path(run(
            'git', 'rev-parse', '--show-toplevel', cwd=here)).resolve()
        if args.command == 'hook':
            hook(root)
        elif args.command == 'publish':
            print(publish(root))
        elif args.command == 'check':
            problems = check(root, args.fix)
            print('\n'.join(problems) or 'The wiki is in order.')
            sys.exit(1 if problems else 0)
        else:
            run('git', 'fetch', '-q', 'origin', 'main', cwd=root)
            changed = changes(root)
            if changed is None:
                print('No usable wiki on main yet: this is a first pass.')
            else:
                print(changed or 'Nothing has changed since the last check.')
    except WikiError as err:
        sys.exit(f'STOP: {err}')


if __name__ == '__main__':
    main()
