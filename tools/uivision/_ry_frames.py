# -*- coding: utf-8 -*-
"""Restyle the four right-column modules (frame only: body / title bar / icon / title).

Geometry comes from the design SVG (see 本轮事实: bar_top = ink_top-15.8,
body_top = bar_top+44, body_x = ink_x-37.6). Data nodes are left untouched.

Usage:
  python _ry_frames.py            # apply
  python _ry_frames.py --dry-run  # print the plan only
"""
import argparse
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

PREFAB = r'Assets\UIPerfabs\人员panel.prefab'
PY = sys.executable
T_BODY = '6099343473099562088'   # 检卡模块的框体底（平色、无 sprite）
T_ICON = '1817308115115566843'   # 检卡模块的图标
BAR_GUID = '4b03f25e542e8084e8aafe5efc3621e9'   # barHeader.png 412x41

# tag, root tr, body guid, body rect, bar rect, icon guid, icon rect,
# title tr, title rect, title text, junk transform ids to deactivate
MODS = [
    ('定位卡', '1221056846381613211',
     '66a87e483f12cb24c99fb78321e34519', (2231, 140.4, 411, 470),
     (2234.5, 96.4, 407, 41),
     '66a39cb5bb7ed4f4ebce12adbc40ab43', (2226.8, 95.7, 37, 37),
     '2943466158950331462', (2268.6, 106.0, 160, 24), '定位卡状态统计', []),
    ('监控', '1247260492479163340',
     'ec1eb3c96d641bf4eb9ad02d7bac8f3a', (2654.9, 140.4, 411, 300),
     (2658.4, 96.4, 407, 41),
     'c299a949524aa9243b66492069b3e0e8', (2650.7, 95.7, 45, 43),
     '1247260491506923985', (2692.5, 106.0, 160, 24), '监控设备状态统计',
     ['1247260492727287118']),
    ('报警', '1247260492768694011',
     '9b2645d479849b241af22a4eba73587f', (2654.9, 485.8, 411, 660),
     (2658.4, 441.8, 407, 41),
     'f49e60ca6b0f70e44b2188615478c2cd', (2650.7, 441.1, 28, 28),
     '1247260492137054211', (2692.5, 451.4, 160, 24), '报警监测',
     ['1247260492069790338']),
    ('井下', '1067451414602656586',
     '974682dd31a406e4793cd818ecc3638d', (2231, 653, 411, 383),
     (2234.5, 609, 407, 41),
     'cdfdc3f13e60a4c4eaf1f209799ebe94', (2226.8, 608.3, 29, 29),
     '1282659878285791208', (2268.6, 618.6, 160, 24), '井下实时概况',
     ['8330370084626133069']),
]


def resolve_child(parent_fid, child_name):
    """fileID of the child of parent_fid whose name is child_name."""
    from apply_rect import layout, find
    _, _, trs, rows, _ = layout(PREFAB, 3096, 1204)
    hits = find(rows, parent_fid)
    if len(hits) != 1:
        raise SystemExit('!! parent %r: %d matches' % (parent_fid, len(hits)))
    kids = [c for c in trs[hits[0]]['children'] if rows[c]['name'] == child_name]
    if len(kids) != 1:
        raise SystemExit('!! child %r under %s: %d matches' % (child_name, parent_fid, len(kids)))
    return str(kids[0])


def call(mod, argv):
    """Run one of the sibling tools in-process (avoids Windows ANSI mangling of
    non-ASCII argv, which corrupts '人员panel.prefab' when passed to a child)."""
    old = sys.argv
    sys.argv = [mod.__name__ + '.py'] + list(argv)
    try:
        rc = mod.main()
    finally:
        sys.argv = old
    print('$ %s %s -> rc=%s' % (mod.__name__, ' '.join(argv), rc))
    if rc:
        raise SystemExit('!! failed: %s %s' % (mod.__name__, ' '.join(argv)))


def run(name, *argv, dry=False):
    import importlib
    if name.endswith('.py'):
        name = name[:-3]
    mod = importlib.import_module(name)
    if dry:
        argv = list(argv) + ['--dry-run']
    call(mod, list(argv))


def r(rect):
    return ','.join('%.1f' % v for v in rect)


def exists(spec):
    from apply_rect import layout, find
    _, _, _, rows, _ = layout(PREFAB, 3096, 1204)
    return len(find(rows, spec)) == 1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    dry = a.dry_run

    if not dry:
        bak_dir = os.path.join(os.path.dirname(HERE), '..', '_backups', 'uivision', 'UIPerfabs')
        bak_dir = os.path.abspath(bak_dir)
        os.makedirs(bak_dir, exist_ok=True)
        bak = os.path.join(bak_dir, '人员panel.prefab.ry_frames.bak')
        shutil.copy2(PREFAB, bak)
        print('~ backup -> %s' % bak)

    for tag, root, bguid, brect, bar, iguid, irect, ttr, trect, ttext, junk in MODS:
        print('\n=== %s (module %s)' % (tag, root))
        body_name = '框体底_%s' % tag
        icon_name = '图标_%s' % tag

        # 1) body clone at index 0 (behind everything)
        if exists(body_name):
            print('   (reuse existing %s)' % body_name)
        else:
            run('clone_node.py', PREFAB, '--template', T_BODY, '--parent', root,
                '--name', body_name, '--index', '0', '--raycast', '0', dry=dry)
        extra = []
        for j in junk:
            extra += ['--active', '%s=0' % j]
        run('apply_rect.py', PREFAB, '--set', body_name, '--rect', r(brect), *extra, dry=dry)
        run('swap_sprite.py', PREFAB, '--node', body_name, '--guid', bguid,
            '--color', 'FFFFFF', '--preserve-aspect', '0', dry=dry)

        # 2) title bar: reuse the existing 一级大标题 Image (1)
        bar_tr = resolve_child(root, 'Image (1)')
        run('apply_rect.py', PREFAB, '--set', bar_tr, '--rect', r(bar), dry=dry)
        run('swap_sprite.py', PREFAB, '--node', bar_tr, '--guid', BAR_GUID,
            '--preserve-aspect', '0', dry=dry)

        # 3) icon clone after the bar so it draws on top
        if exists(icon_name):
            print('   (reuse existing %s)' % icon_name)
        else:
            run('clone_node.py', PREFAB, '--template', T_ICON, '--parent', root,
                '--name', icon_name, '--index', '2', '--raycast', '0', dry=dry)
        run('apply_rect.py', PREFAB, '--set', icon_name, '--rect', r(irect), dry=dry)
        run('swap_sprite.py', PREFAB, '--node', icon_name, '--guid', iguid,
            '--preserve-aspect', '0', dry=dry)

        # 4) title text
        run('set_text.py', PREFAB, '--node', ttr, '--rect', r(trect), '--fs', '16',
            '--color', 'FFFFFF', '--align', '3', '--text', ttext, dry=dry)
    print('\ndone')
    return 0


raise SystemExit(main())
