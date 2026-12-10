# -*- coding: utf-8 -*-
import json, os
idx = json.load(open(os.path.join('tools','uivision','out','guid_index.json'), encoding='utf-8'))
print('mask sprite bb5b834f96153a54ba37916bbdb38daa ->', idx.get('bb5b834f96153a54ba37916bbdb38daa'))
