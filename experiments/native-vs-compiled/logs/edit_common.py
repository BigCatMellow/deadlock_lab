# Shared edit fragments applied identically to all variants (CSS, filter markup, fixture flag). Copied from /tmp for the record.
CSS_OLD="[hidden]{display:none!important}\n</style>"
CSS_NEW="[hidden]{display:none!important}.badge{margin-left:8px;font-size:.85rem;color:var(--accent);border:1px solid var(--accent);border-radius:4px;padding:0 6px}.filter{display:flex;align-items:center;gap:8px;margin:12px 0;min-height:44px}.filter input{width:auto;min-height:0;margin:0}\n</style>"
FILTER='<label class="filter"><input id="hidePatch" type="checkbox">Hide patch-dependent</label>'
def sub(s,old,new):
    assert s.count(old)==1,(old,s.count(old)); return s.replace(old,new)
def fixtures(s):
    s=sub(s,'"detail":"Illustrative effect: reduces enemy recovery."}','"detail":"Illustrative effect: reduces enemy recovery.","patchDependent":true}')
    return sub(s,'"detail":"Illustrative effect: helps reposition."}','"detail":"Illustrative effect: helps reposition.","patchDependent":true}')
