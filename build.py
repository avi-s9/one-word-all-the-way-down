"""Put the data into the page. usage: python build.py template.html data.json index.html [fragment.html]"""
import sys
page = open(sys.argv[1]).read().replace('/*DATA*/null', open(sys.argv[2]).read().replace('<', '\\u003c'))
open(sys.argv[3], 'w').write('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n' + page)
if len(sys.argv) > 4: open(sys.argv[4], 'w').write(page)
