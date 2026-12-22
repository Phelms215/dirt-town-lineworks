"""Finds bodies the game would draw as white blocks for want of a part: python3 test/bare.py item.toml item.mesh"""
import sys, os, tomllib
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src'))
from preview import load
parts = {p[0] for p in load(sys.argv[2])[0]}; bad = [b['name'] for b in tomllib.load(open(sys.argv[1], 'rb'))['body'] if b.get('part') not in parts]
print('FAIL  bodies with no part: ' + ', '.join(bad) if bad else 'ok    every body has a part'); sys.exit(bool(bad))
