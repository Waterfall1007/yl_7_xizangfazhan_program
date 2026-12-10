# -*- coding: utf-8 -*-
import json, os
idx = json.load(open(os.path.join('tools','uivision','out','guid_index.json'), encoding='utf-8'))
for g in ['6525e6051e0d03049abf02d662e1f79b','b224bf99237969c45b8b6b56f681d100','f5e75f0227dccff4687f1a486f026a69','52b23e7ebb7d5dd4386919719489f4b4','ddaff6700ae12e04c88696c75928c0fd']:
    print(g, '->', idx.get(g, 'NOT FOUND'))
