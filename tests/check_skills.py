"""Check the combined catalog without installing or running any skill."""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest import TestCase, main

DOWNLOAD = __name__ == "__main__" and "--download" in sys.argv
ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / 'skills'
EXTERNAL = ROOT / 'external'
PHANTOM_SKILLS = (
    'idea-refine',
    'constraint-driven-development',
    'context-engineering',
    'source-driven-development',
    'doubt-driven-development',
    'frontend-ui-engineering',
    'api-and-interface-design',
    'browser-testing-with-devtools',
    'debugging-and-error-recovery',
    'code-simplification',
    'performance-optimization',
    'git-workflow-and-versioning',
    'ci-cd-and-automation',
    'deprecation-and-migration',
    'documentation-and-adrs',
    'observability-and-instrumentation',
    'shipping-and-launch',
)


def skill_text(name, path='SKILL.md'):
    markdown = (SKILLS / name / path).read_text(encoding='utf-8')
    return ' '.join(markdown.replace('**', '').replace('`', '').split())


class Catalog(TestCase):
    def assert_in_order(self, text, *steps):
        previous = -1
        for step in steps:
            position = text.find(step)
            self.assertGreater(position, previous, f'{step!r} missing or out of order')
            previous = position

    def check_name(self, folder):
        text = (folder / 'SKILL.md').read_text(encoding='utf-8')
        header = text.split('---', 2)[1]
        self.assertIn(f'name: {folder.name}', header.splitlines())
        self.assertRegex(header, r'(?m)^description: .+')

    def test_catalog(self):
        bundled = {p.name for p in SKILLS.iterdir() if p.is_dir()}
        sources = json.loads((EXTERNAL / 'sources.json').read_text(encoding='utf-8'))
        self.assertEqual(len(bundled), 44)
        self.assertIn('clean-environment', bundled)
        self.assertEqual(set(sources), {'openrouter-models', 'openrouter-typescript-sdk', 'obsidian-cli'})
        self.assertFalse(bundled.intersection(sources))
        for name in bundled:
            self.check_name(SKILLS / name)
        for source in sources.values():
            self.assertRegex(source['revision'], r'^[0-9a-f]{40}$')
            self.assertIn('SKILL.md', source['files'])
            for path, spec in source['files'].items():
                self.assertGreater(spec['bytes'], 0)
                self.assertRegex(spec['sha256'], r'^[0-9a-f]{64}$')
                self.assertFalse(Path(path).is_absolute())
                self.assertNotIn('..', Path(path).parts)

    def test_using_agent_skills_maps_only_installed_skills(self):
        bundled = {p.name for p in SKILLS.iterdir() if p.is_dir()}
        external = set(json.loads((EXTERNAL / 'sources.json').read_text(encoding='utf-8')))
        router = (SKILLS / 'using-agent-skills' / 'SKILL.md').read_text(encoding='utf-8')
        mapped = []
        for cell in re.findall(r'(?m)^[ \t]*\|([^|\n]+)\|', router):
            cell = cell.strip()
            if cell in ('Skill', '---'):
                continue
            # First-column IDs are either inline code or links to the skill.
            mapped.append(re.sub(r'^\[([a-z0-9-]+)\]\(\.\./\1/SKILL\.md\)$', r'\1', cell.strip('`')))
        self.assertCountEqual(mapped, bundled | external)
        for phantom in PHANTOM_SKILLS:
            self.assertNotIn(phantom, router)
        self.assertIn('Internal Full `full-prepare` step only', router)
        spine = router.split('## Factory Spine', 1)[1].split('```')[1]
        before_prepare, branches = spine.split('\nfull-prepare\n', 1)
        self.assertNotIn('spec-driven-development', before_prepare)
        self.assertIn('no spec, no breakdown, no architects', branches)
        self.assert_in_order(branches, 'candidate spec', 'planning-and-task-breakdown',
                             'Astra xhigh + Neon xhigh', 'docs/spec/')

    def test_need_user_resumes_before_official_files(self):
        reference = skill_text('full-prepare', 'references/need-user.md')
        resume = reference.split('6. After explicit confirmation:', 1)[1].split('## First-turn', 1)[0]
        self.assert_in_order(resume, 'Resume Full prepare at the blocked phase',
                             'continue from the architect round',
                             'Only after Astra (xhigh) and Neon (xhigh) agree on the resulting spec and plan',
                             '§5 pre-write check', 'write every agreed docs/spec/', 'plan.md', 'todo.md')
        self.assertIn('Require Astra and Neon to agree on the resulting spec and plan before closure',
                      skill_text('full-prepare'))
        self.assertIn('The resulting spec and plan still require architect agreement', skill_text('interview-me'))

    def test_cleanup_requires_recorded_owner_and_real_parents(self):
        paths = skill_text('full-prepare').split('### Paths', 1)[1]
        self.assert_in_order(paths, 'Before any temporary files in Lite or Full',
                             'Generate a fresh random run ID', 'create .agents/work/<task>/.ks-kit-owner',
                             'Record the exact absolute folder path and run ID together in the thread',
                             'On resume', 'contains exactly the recorded run ID', 'stop without writing')
        scope = skill_text('clean-environment').split('## Scope', 1)[1].split('## Protected paths', 1)[0]
        self.assertIn('Skip deletion if any check fails or cannot be verified', scope)
        self.assertIn('Never infer ownership from a slug, branch, or existing directory', scope)
        self.assert_in_order(scope, 'exact absolute folder and run ID recorded together by full-prepare',
                             'either is missing or ownership is uncertain, skip deletion',
                             'git rev-parse --show-toplevel', 'recorded path to equal <root>/.agents/work/<task>',
                             '.agents, .agents/work, and .agents/work/<task> in order with lstat',
                             'reject symlinks at every level',
                             "resolved target's parent to equal <root>/.agents/work exactly",
                             'lstat on .ks-kit-owner', 'Require a regular file, reject symlinks',
                             'entire contents must equal the recorded run ID',
                             'marker is missing, unreadable, or mismatched, skip deletion',
                             'private quarantine directory under .agents/work/',
                             'Atomically rename the task directory', 'without replacing any entry',
                             'If the rename fails, leave the original in place and skip deletion',
                             'same device and inode', 'recheck .ks-kit-owner inside the moved directory',
                             'exact recorded run ID', 'If either check fails, skip deletion',
                             'restore the moved entry', 'without overwriting', 'leave it in quarantine',
                             'Delete only the verified quarantined directory without following links')
        for finish in ('full-send', 'full-stop'):
            self.assertIn('Skip deletion if no folder was recorded for this run', skill_text(finish))

    def test_no_cleanup_exception_for_bad_marker(self):
        clean = skill_text('clean-environment')
        # A second instruction must not override the fail-closed rule elsewhere.
        rule = 'If the marker is missing, unreadable, or mismatched, skip deletion.'
        self.assertIn(rule, clean)
        other = clean.replace(rule, '', 1).lower()
        self.assertNotIn('mismatch', other)
        for sentence in re.split(r'(?<=[.!?])\s+', other):
            if 'marker' in sentence or '.ks-kit-owner' in sentence:
                self.assertNotRegex(sentence, r'\b(?:no(?!-)|missing|absent|unreadable|invalid|without|wrong|'
                                    r"doesn't match|does not match|delet\w*|remov\w*)\b")
            unsafe_owner = (
                re.search(r'\b(?:owner(?:ship)?(?: id)?|run id)\b', sentence)
                and re.search(r'\b(?:differ\w*|mismatch\w*|does not match|cannot be confirmed|'
                              r'unconfirmed|wrong|invalid|missing)\b', sentence)
                and re.search(r'\b(?:proceed|continue|delet\w*|remov\w*|cleanup)\b', sentence)
                and not re.search(r'\b(?:do not|never|skip|restore|leave)\b', sentence)
            )
            if unsafe_owner:
                self.fail(f'cleanup allows deletion without confirmed ownership: {sentence}')

    def test_drop_cleanup_is_independent_of_shipping_checks(self):
        clean = skill_text('clean-environment')
        common, gates = clean.split('### Shipping', 1)
        shipping, abandoned = gates.split('### Abandoned work', 1)
        drop, scope = abandoned.split('## Scope', 1)
        send, stop = shipping.split('After full-stop PR ready', 1)
        for gate in (send, stop):
            self.assert_in_order(gate, 'sol-loop returned APPROVE', 'PR CI are green', 'babysit-pr is idle')
        self.assertIn('Require confirmed DROP, closure', drop)
        self.assertIn('shutdown of thread-owned resources and watchers', drop)
        exemption = 'Neither sol-loop approval nor green CI is required for DROP'
        self.assertIn(exemption, drop)
        self.assertNotRegex(common + drop.replace(exemption, '') + scope, r'sol-loop|APPROVE|\bCI\b')
        self.assertIn('every terminal state, including DROP', scope)
        catch_up = skill_text('catch-up')
        discard, keep = catch_up.split('## 3. If CONTINUE', 1)
        self.assertIn('under its DROP gate regardless of review or CI status', discard)
        self.assertIn('Do not run clean-environment', keep)

    def test_breakdown_uses_candidate_before_living_spec_exists(self):
        prepare = skill_text('full-prepare')
        draft = prepare.split('## 2.', 1)[1].split('## 3.', 1)[0]
        self.assertIn('Do not write docs/spec/<capability>.md yet', draft)
        self.assertIn('supplied candidate spec and dossier', draft)
        self.assertIn('Keep the candidate spec off docs/spec/ until closure', skill_text('spec-driven-development'))
        breakdown = skill_text('planning-and-task-breakdown')
        self.assertIn('candidate spec supplied by Full full-prepare as the authoritative requirements', breakdown)
        self.assertIn('Read docs/spec/<capability>.md only as prior living context when that file already exists',
                      breakdown)
        template = breakdown.split('## Draft template', 1)[1].split('## See Also', 1)[0]
        self.assertIn('Spec: <candidate from the prepare brief', template)
        self.assertNotIn('docs/spec/', template)

    def test_spec_yes_requires_separate_prepare_authorization(self):
        for name in ('spec-driven-development', 'using-agent-skills'):
            with self.subTest(skill=name):
                self.assert_in_order(skill_text(name), 'Spec yes confirms the spec only',
                                     'does not authorize full-prepare', 'offer full-prepare and wait for an',
                                     'explicit prepare command or an accepted full-cycle proposal')

    def test_later_finish_authorizes_intermediate_steps(self):
        rules = skill_text('using-agent-skills').split('## Pipeline Command Rules', 1)[1].split('6. Spec', 1)[0]
        self.assert_in_order(rules, 'Outside rule 3, rule 5', 'Lone full-prepare stops without committing',
                             'later explicit full-send or full-stop after lone prepare',
                             'Both paired and later finish commands authorize', 'Verify task branch',
                             'commit agreed specs (Full only)', 'code → sol-loop', '→ file-pr',
                             '→ babysit-pr', '→ named finish', '→ clean-environment')

    def test_finish_verifies_task_branch_before_spec_commit(self):
        steps = skill_text('full-send').split('## Steps', 1)[1].split('2. Plan verification', 1)[0]
        self.assert_in_order(steps, 'Verify that the current branch belongs to this task',
                             'unrelated or unverified feature branch', 'switch to the verified task branch',
                             'or create one from the intended base', 'confirm it is checked out',
                             'After lone or paired Full prepare', 'Commit all and only the uncommitted')
        self.assertIn("Apply step 1's task branch verification before any spec commit", skill_text('full-stop'))

    def test_no_finish_exception_for_unrelated_branches(self):
        switch = ('From the default branch, an unrelated or unverified feature branch, or detached HEAD, '
                  'switch to the verified task branch or create one from the intended base and switch to it.')
        self.assertIn(switch, skill_text('full-send'))
        for name in ('full-send', 'full-stop'):
            with self.subTest(skill=name):
                other = skill_text(name).replace(switch, '', 1)
                self.assertNotRegex(other, r'(?i)\bany (?:feature )?branch\b'
                                    r'|\b(?:unrelated|unverified|wrong)\b[^.!?]*\bbranch(?:es)?\b'
                                    r'|\bbranch\b[^.!?]*\b(?:unrelated|unverified)\b')
                for sentence in re.split(r'(?<=[.!?])\s+', other):
                    lowered = sentence.lower()
                    unverified_branch = re.search(
                        r'task branch (?:is unavailable|cannot be verified|could not be verified)|'
                        r'currently checked-out ref|active ref|current branch|current(?:ly)? checked[- ]out',
                        lowered)
                    if 'commit' in lowered and unverified_branch and not re.search(
                            r'\b(?:do not|never|stop before)\b', lowered):
                        self.fail(f'{name} allows a spec commit without the verified task branch: {sentence}')

    def test_prepare_hands_off_all_agreed_specs_through_review(self):
        rules = skill_text('full-prepare').split('### Spec commit rule', 1)[1]
        self.assert_in_order(rules, 'write every agreed docs/spec/<capability>.md',
                             'Hand off the complete path list without committing', 'Lone full-prepare stops',
                             'full-prepare + full-send or full-stop continues directly',
                             'Later full-send or full-stop', 'uses the same handoff',
                             'all agreed docs/spec/<capability>.md paths (uncommitted)')
        self.assertIn('hand over all paths without committing', skill_text('spec-driven-development'))
        steps = skill_text('full-send').split('## Steps', 1)[1]
        self.assert_in_order(steps, 'verify every agreed docs/spec/<capability>.md path',
                             'Commit all and only the uncommitted agreed spec changes',
                             'Use the sol-loop skill', 'Pass every agreed docs/spec/<capability>.md path')
        review = skill_text('sol-loop')
        self.assert_in_order(review, 'Pass every agreed docs/spec/<capability>.md path',
                             'Round 1 brief', 'each docs/spec/<capability>.md path', 'across all agreed specs')

    def test_pipeline_skill_contracts(self):
        spec = (SKILLS / 'spec-driven-development' / 'SKILL.md').read_text(encoding='utf-8')
        for token in ('docs/spec/<capability>.md', 'SHALL', 'WHEN', 'THEN', 'ADDED', 'MODIFIED', 'REMOVED',
                      'full-prepare', 'interview-me'):
            self.assertIn(token, spec)
        self.assertNotIn('tasks/plan.md', spec)
        self.assertNotIn('tasks/todo.md', spec)

        breakdown = (SKILLS / 'planning-and-task-breakdown' / 'SKILL.md').read_text(encoding='utf-8')
        self.assertIn('.agents/work/<task>/draft-breakdown.md', breakdown)
        self.assertIn('Full `full-prepare`', breakdown)
        self.assertNotRegex(breakdown, r'Save (?:the implementation )?plan to `tasks/plan\.md`')

        prepare = (SKILLS / 'full-prepare' / 'SKILL.md').read_text(encoding='utf-8')
        depth = ' '.join(prepare.split('## 0.', 1)[1].split('## Models', 1)[0].split())
        self.assertNotIn('product-behavior change', depth)
        self.assertIn('without a spec, even if visible text changes', depth)
        need_user = (SKILLS / 'full-prepare' / 'references' / 'need-user.md').read_text(encoding='utf-8')
        for text in (prepare, need_user):
            self.assertIn('docs/spec/<capability>.md', text)
            self.assertIn('.agents/work/<task>/plan.md', text)
            self.assertIn('.agents/work/<task>/todo.md', text)
        self.assertNotIn('.agents/plans/<feature>', prepare)
        self.assertNotIn('.agents/plans/<feature>', need_user)
        self.assertIn('.agents/work/<task>/draft-breakdown.md', prepare)

        sol = (SKILLS / 'sol-loop' / 'SKILL.md').read_text(encoding='utf-8')
        for phrase in ('Code vs Spec', 'Code vs Plan', 'Spec vs Plan', 'clean-environment'):
            self.assertIn(phrase, sol)

        clean = (SKILLS / 'clean-environment' / 'SKILL.md').read_text(encoding='utf-8')
        for phrase in ('.agents/work/<task>/', 'docs/spec/', '.agents/plans/', 'full-send', 'full-stop', 'catch-up'):
            self.assertIn(phrase, clean)

        for name in ('full-send', 'full-stop', 'catch-up'):
            body = (SKILLS / name / 'SKILL.md').read_text(encoding='utf-8')
            self.assertIn('clean-environment', body)
            self.assertIn('.agents/work/<task>/', body)

        interview = (SKILLS / 'interview-me' / 'SKILL.md').read_text(encoding='utf-8')
        for phantom in ('idea-refine', 'doubt-driven-development', 'source-driven-development'):
            self.assertNotIn(phantom, interview)

    def test_external(self):
        if not DOWNLOAD:
            self.skipTest('requires --download')
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / 'external'
            cmd = [sys.executable, EXTERNAL / 'prepare.py', '--download', dest]
            subprocess.run(cmd, check=True)
            sources = json.loads((EXTERNAL / 'sources.json').read_text(encoding='utf-8'))
            expected = {dest / name / file for name, src in sources.items() for file in src['files']}
            self.assertEqual({p for p in dest.rglob('*') if p.is_file()}, expected)
            for name in sources:
                self.check_name(dest / name)
            marker = dest / 'obsidian-cli' / 'SKILL.md'
            marker.write_text('local edit')
            self.assertEqual(subprocess.run(cmd, capture_output=True).returncode, 2)
            self.assertEqual(marker.read_text(), 'local edit')


if __name__ == '__main__':
    if DOWNLOAD:
        sys.argv.remove('--download')
    main()
