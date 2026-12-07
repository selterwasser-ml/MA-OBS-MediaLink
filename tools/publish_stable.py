"""Publish the user-authorized stable release from one pinned successful build.

Reuses the existing artifact/package verifier. Never replaces existing assets
or a published release. All files and metadata are checked before publication.
"""
from pathlib import Path
import io,json,os,urllib.parse,zipfile
import release_draft as shared

ROOT=Path(__file__).resolve().parent.parent

def artifact_spec(spec):
    if spec['tag']!='v'+spec['obsPluginVersion']:
        raise ValueError('Stable tag must match the OBS version exactly')
    # The shared verifier validates filenames via its beta-tag parser. Only
    # that internal filename validation uses this compatibility value.
    compatible={**spec,'tag':spec['tag']+'-beta.0'}
    shared.package_names(compatible)
    return compatible

def require_identity(release,spec,notes,draft):
    expected={'draft':draft,'prerelease':False,'tag_name':spec['tag'],
              'target_commitish':spec['sourceCommit'],'name':spec['title'],'body':notes}
    if any(release.get(key)!=value for key,value in expected.items()):
        raise ValueError('Release identity/state differs; refusing changes')

def require_assets(release,expected):
    assets=release.get('assets',[])
    if len(assets)!=len(expected) or {a['name'] for a in assets}!=set(expected):
        raise ValueError('Release assets are incomplete or unexpected')
    for asset in assets:
        if asset.get('state')!='uploaded' or asset.get('digest')!='sha256:'+expected[asset['name']]:
            raise ValueError('Release asset digest/state differs: '+asset['name'])

def main():
    spec=json.loads((ROOT/'releases/stable.json').read_text(encoding='utf-8'))
    compatible=artifact_spec(spec)
    names,source_name=shared.package_names(compatible)
    repo=spec['repository'];prefix='repos/'+repo
    if os.environ.get('GITHUB_REPOSITORY')!=repo or not os.environ.get('GH_TOKEN'):
        raise RuntimeError('Run only in the intended repository workflow')
    notes=(ROOT/'releases'/f'{spec["tag"]}.md').read_text(encoding='utf-8')
    releases=shared.api_json(prefix+'/releases?per_page=100')
    if len(releases)==100:raise ValueError('Release listing needs pagination')
    matching=[r for r in releases if r['tag_name']==spec['tag']]
    if len(matching)>1:raise ValueError('Multiple releases use the selected tag')
    release=matching[0] if matching else None
    if release:require_identity(release,spec,notes,release['draft'])
    run=shared.api_json(prefix+f'/actions/runs/{spec["buildRunId"]}')
    if (run['head_sha']!=spec['sourceCommit'] or run['status']!='completed' or
            run['conclusion']!='success' or run['repository']['full_name']!=repo):
        raise ValueError('Pinned build has not succeeded for the selected source')
    artifact=shared.api_json(prefix+f'/actions/artifacts/{spec["artifactId"]}')
    if (artifact['expired'] or artifact['workflow_run']['id']!=spec['buildRunId'] or
            artifact['workflow_run']['head_sha']!=spec['sourceCommit'] or
            artifact['digest']!='sha256:'+spec['artifactSha256']):
        raise ValueError('Pinned artifact metadata differs')
    destination=ROOT/'dist/stable-release';destination.mkdir(parents=True,exist_ok=True)
    data=shared.gh_api(prefix+f'/actions/artifacts/{spec["artifactId"]}/zip')
    shared.unpack_verified_artifact(data,destination,compatible)
    source=shared.gh_api(prefix+'/zipball/'+spec['sourceCommit'])
    with zipfile.ZipFile(io.BytesIO(source)) as archive:
        if archive.testzip() is not None:raise ValueError('Damaged source archive')
        paths={name.split('/',1)[1] for name in archive.namelist() if '/' in name}
        required={'LICENSE','THIRD_PARTY.md','OBS/src/plugin.cpp','OBS/src/video_control.h',
                  'grandMA3/source/medialink_core.lua','grandMA3/MA3/MA_OBS_MediaLink.lua',
                  'grandMA3/MA3/MA_OBS_MediaLink.xml','installer/MediaLink.iss',
                  'fixtures/MA_OBS_MediaLink_Fade.gdtf','fixtures/MA_OBS_MediaLink_Steuerung.gdtf'}
        if not required<=paths:raise ValueError('Incomplete source archive')
    (destination/source_name).write_bytes(source)
    assets=[destination/name for name in (*names,source_name)]
    sums=destination/'SHA256SUMS.txt'
    sums.write_text(''.join(f'{shared.sha256(p.read_bytes())}  {p.name}\n' for p in assets),encoding='utf-8')
    assets.append(sums)
    expected={p.name:shared.sha256(p.read_bytes()) for p in assets}
    if release and not release['draft']:
        require_assets(release,expected)
    else:
        if release is None:
            release=shared.api_json(prefix+'/releases',method='POST',data={
                'tag_name':spec['tag'],'target_commitish':spec['sourceCommit'],
                'name':spec['title'],'body':notes,'draft':True,'prerelease':False,'make_latest':'false'})
        require_identity(release,spec,notes,True)
        existing={a['name']:a for a in release.get('assets',[])}
        if set(existing)-set(expected):raise ValueError('Draft contains unrelated assets')
        for path in assets:
            if path.name in existing:
                if existing[path.name].get('digest')!='sha256:'+expected[path.name]:
                    raise ValueError('Existing asset differs; refusing to replace it')
                continue
            upload=f'https://uploads.github.com/repos/{repo}/releases/{release["id"]}/assets?name='
            shared.api_json(upload+urllib.parse.quote(path.name,safe=''),method='POST',
                            input_file=path,content_type='application/octet-stream')
        release=shared.api_json(prefix+f'/releases/{release["id"]}')
        require_identity(release,spec,notes,True);require_assets(release,expected)
        release=shared.api_json(prefix+f'/releases/{release["id"]}',method='PATCH',data={
            'tag_name':spec['tag'],'target_commitish':spec['sourceCommit'],'name':spec['title'],
            'body':notes,'draft':False,'prerelease':False,'make_latest':'true'})
    release=shared.api_json(prefix+f'/releases/{release["id"]}')
    require_identity(release,spec,notes,False);require_assets(release,expected)
    if shared.api_json(prefix+'/releases/latest')['id']!=release['id']:
        raise ValueError('Published version is not marked Latest')
    report={'url':release['html_url'],'tag':spec['tag'],'sourceCommit':spec['sourceCommit'],
            'buildRunId':spec['buildRunId'],'assets':expected,'draft':False,'prerelease':False}
    (destination/'RELEASE-INFO.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
