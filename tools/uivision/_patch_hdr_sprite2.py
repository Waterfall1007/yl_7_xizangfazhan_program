# -*- coding: utf-8 -*-
"""Header band: use the built-in UISprite (sharp rectangle) instead of the pill row sprite."""
import io
import re

P = r'Assets\UIPerfabs\环境panel.prefab'
IMG = 8600000000000000002
OLD = '  m_Sprite: {fileID: 21300000, guid: d6f12863a132c9db6cff50dc350a932d, type: 3}\n'
NEW = '  m_Sprite: {fileID: 10905, guid: 0000000000000000f000000000000000, type: 0}\n'

raw = io.open(P, encoding='utf-8', newline='').read()
assert raw.count(OLD) == 1, raw.count(OLD)
raw = raw.replace(OLD, NEW)
io.open(P, 'w', encoding='utf-8', newline='').write(raw)
print('header sprite -> builtin UISprite')
