# -*- coding: utf-8 -*-
import sys, runpy, shutil, os, datetime
DST = r'Assets\UIPerfabs\环境panel.prefab'
bk = r'_backups\uivision'
os.makedirs(bk, exist_ok=True)
stamp = datetime.datetime.now().strftime('%H%M%S')
shutil.copy2(DST, os.path.join(bk, '环境panel.prefab.importRYItem.%s' % stamp))
print('backup ->', os.path.join(bk, '环境panel.prefab.importRYItem.%s' % stamp))
for parent in ['1781322279334312131', '7891718448008471108']:
    print('=== import RYItem into', parent)
    sys.argv = ['_import_sub.py', r'Assets\UIPerfabs\视频panel.prefab', 'RYItem', DST, parent, '--replace']
    runpy.run_path(r'tools\uivision\_import_sub.py', run_name='__main__')
