import unittest
import publish_stable as release

class StableReleaseTests(unittest.TestCase):
    def setUp(self):
        self.spec={'tag':'v1.0.0','obsPluginVersion':'1.0.0','maPluginVersion':'1.0',
                   'sourceCommit':'a'*40,'title':'MediaLink 1.0'}
    def test_numeric_stable_names(self):
        names,source=release.shared.package_names(release.artifact_spec(self.spec))
        self.assertEqual(names,('MA_OBS_MediaLink_v100_Setup_x64.exe',
                               'MA_OBS_MediaLink_v100_Windows_x64.zip','MA_OBS_MediaLink_MA100.zip'))
        self.assertEqual(source,'MA_OBS_MediaLink_v100_MA100_Source.zip')
    def test_mismatched_beta_and_path_tags_rejected(self):
        for tag in ['v0.46.0','v1.0.0-beta.1','../v1.0.0']:
            with self.assertRaises(ValueError):release.artifact_spec({**self.spec,'tag':tag})
    def test_identity_state_and_manual_edits_are_preserved(self):
        data={'tag_name':'v1.0.0','name':'MediaLink 1.0','target_commitish':'a'*40,
              'body':'notes','draft':True,'prerelease':False}
        release.require_identity(data,self.spec,'notes',True)
        for change in [{'draft':False},{'prerelease':True},{'body':'edited'},{'target_commitish':'b'*40}]:
            with self.assertRaises(ValueError):release.require_identity({**data,**change},self.spec,'notes',True)
    def test_asset_set_digest_and_upload_state(self):
        data={'assets':[{'name':'one','state':'uploaded','digest':'sha256:abc'}]}
        release.require_assets(data,{'one':'abc'})
        for expected in [{'one':'changed'},{'one':'abc','missing':'abc'},{}]:
            with self.assertRaises(ValueError):release.require_assets(data,expected)

if __name__=='__main__':unittest.main()
