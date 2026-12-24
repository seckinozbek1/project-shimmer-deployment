"""Offline byte verification and fail-closed receipt check, no weights/tokenizer."""
from local_utils import *
# Files changed after the freeze, with the reason, are recorded in amendment.json.
AMENDED={'tuning/auditor_external_relation_v2/'+n for n in ('README.md','build.py','verify.py')}
def main():
    f=read(HERE/'freeze.json')
    changed=read(HERE/'amendment.json')['changed_after_freeze'];assert set(changed)==AMENDED
    for path,h in f['files'].items():
        if path in changed:
            assert changed[path]['frozen_sha256']==h,path
            h=changed[path]['current_sha256']
        assert sha(ROOT/path)==h,path
    for path,h in f['input_bindings'].items():assert sha(ROOT/path)==h,path
    assert not read(HERE/'holdout_receipt.json')['consumed']
    e=read(HERE/'experiment.json');assert not e['execution_authorized'] and not e['training_authorized'] and not e['cloud_authorized']
    from access import load_split
    for s in ['train','dev','holdout']:
        try:load_split(s,{'approved':True})
        except PermissionError:pass
        else:raise AssertionError('Unauthorized data access')
    print(json.dumps(dict(files_verified=len(f['files']),inputs_verified=len(f['input_bindings']),holdout_unconsumed=True,verdict=f['verdict'])))
if __name__=='__main__':main()
