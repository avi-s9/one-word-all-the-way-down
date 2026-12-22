"""Put the data into the page. usage: python3 build.py template.html data.json index.html"""
import sys
HEAD = '''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="Follow one sentence through a real language model, from words to numbers and back, until the whole machine makes sense.">
<meta name="author" content="Avi Sharma">
<link rel="canonical" href="https://www.avisharma.fyi/one-word">
<meta property="og:type" content="article">
<meta property="og:title" content="How AI writes, in one sentence">
<meta property="og:description" content="Follow one sentence through a real language model, from words to numbers and back, until the whole machine makes sense.">
<meta property="og:url" content="https://www.avisharma.fyi/one-word">
<meta property="og:image" content="https://www.avisharma.fyi/one-word/preview.png">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="627">
<meta property="og:image:alt" content="The trophy didn't fit in the suitcase because it was too, followed by a blank to fill in">
<meta name="twitter:card" content="summary_large_image">
'''
page = open(sys.argv[1]).read().replace('/*DATA*/null', open(sys.argv[2]).read().replace('<', '\\u003c'))
open(sys.argv[3], 'w').write(HEAD + page)
