"""Build-time syntax highlighting with Pygments (GitHub color convention is applied by CSS).
lines(code, lang) -> list of HTML strings, one per source line, each self-contained."""
import html
from pygments.lexers import get_lexer_by_name
from pygments.token import STANDARD_TYPES, Token
LANG={'solidity':'solidity','ts':'typescript','js':'javascript','go':'go','yml':'yaml','json':'json'}
def cls(t):
    while t not in STANDARD_TYPES and t.parent is not None: t=t.parent
    s=STANDARD_TYPES.get(t,'')
    if s=='cp': return 'k'
    if s[:1]=='c': return 'c'
    if s=='kt': return 'k'
    if s=='kc': return 'b'
    if s[:1]=='k': return 'k'
    if s in ('nf','nc','nn','nd','fm'): return 'f'
    if s in ('nb','bp','no','na','nl','se') or s[:1]=='m' or s=='il': return 'b'
    if s=='nt': return 'g'
    if s[:1]=='s': return 's'
    return ''
def lexer(lang,path=''):
    name=LANG[lang]
    if path.endswith('.tsx'): name='tsx'
    elif path.endswith('.jsx'): name='jsx'
    return get_lexer_by_name(name,stripnl=False,ensurenl=False)
def tokens(code,lang,path=''):
    return list(lexer(lang,path).get_tokens(code.replace('\r\n','\n').replace('\r','\n')))
def lines(code,lang,path=''):
    out=[[]]
    for t,v in tokens(code,lang,path):
        c=cls(t)
        for i,seg in enumerate(v.split('\n')):
            if i: out.append([])
            if seg: out[-1].append('<span class="%s">%s</span>'%(c,html.escape(seg,quote=False)) if c else html.escape(seg,quote=False))
    return [''.join(x) for x in out]
