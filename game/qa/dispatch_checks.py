"""Local failure cases for the internal archive checks. No account or network dependency."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
from dispatch_stage import PRIOR, check_inputs, check_output
import verify_web_package as web


class PublicationTests(unittest.TestCase):
    def setUp(self):
        prior=json.loads(PRIOR.read_bytes())
        self.excluded=prior['excluded']
        self.source={'index.html':'lobby','client.js':'original',**self.excluded}
        self.files={'index.html':prior['lobbySha256'],'client.js':'original'}
        self.contents={name:'server' for name in web.SERVER}
        self.contents.update({'wwwroot/'+k:v for k,v in self.files.items()})
        self.contents.update({'wwwroot/client.js.gz':'gzip','wwwroot/client.js.br':'brotli'})

    def test_reviewed_lobby_only(self):
        check_inputs(self.source,self.files,self.excluded)
        check_output(self.contents,self.files,self.excluded)
        for name in self.files:
            with self.subTest(name=name), self.assertRaises(ValueError):
                check_inputs(self.source,{**self.files,name:'unknown'},self.excluded)

    def test_unreviewed_opening(self):
        unknown={**self.excluded,'assets/arda/trailer/other.mp4':'unreviewed'}
        with self.assertRaises(ValueError):
            check_inputs({**self.source,**unknown},self.files,unknown)

    def test_missing_file(self):
        for name in self.contents:
            with self.subTest(name=name), self.assertRaises(ValueError):
                check_output({k:v for k,v in self.contents.items() if k!=name},self.files,self.excluded)

    def test_unexpected_server_and_sidecars(self):
        for name in ['Start-ARDA.cmd','Start-ARDA.py','profile.sqlite3','wwwroot/test.js.gz',
                     'wwwroot/client.js.gz.br','wwwroot/assets/arda/trailer.css.br']:
            with self.subTest(name=name), self.assertRaises(ValueError):
                check_output({**self.contents,name:'other'},self.files,self.excluded)

    def test_renamed_excluded_bytes(self):
        for excluded in self.excluded.values():
            with self.subTest(), self.assertRaises(ValueError):
                check_output({**self.contents,'wwwroot/client.js':excluded},
                             {**self.files,'client.js':excluded},self.excluded)

    def test_bad_smtp_parameters(self):
        for port in [0,65536,True,'25',-1]:
            with self.subTest(port=port), TemporaryDirectory() as folder, self.assertRaises(ValueError):
                path=Path(folder)
                with web.local_game(path,path,{},local_smtp_port=port):
                    self.fail('Invalid local test port accepted')

    def test_damaged_compressed_copy(self):
        import gzip
        with TemporaryDirectory() as directory:
            root=Path(directory)
            site=root/'payload/wwwroot'
            site.mkdir(parents=True)
            (site/'index.html').write_bytes(b'ARDA')
            (site/'index.html.gz').write_bytes(gzip.compress(b'wrong page'))
            (site/'index.html.br').write_bytes(b'placeholder')
            archive=root/'payload.zip'
            listing=web.zip_tree(site.parent,archive)
            with self.assertRaisesRegex(ValueError,'Incorrect gzip sibling'):
                web.unpack(archive,root/'inspect',listing)

    def test_timestamp_normalization(self):
        with TemporaryDirectory() as directory:
            page=Path(directory)/'publish.json'
            def render(initial):
                row=dict(Route='stage.js',ResponseHeaders=[
                    dict(Name='Last-Modified',Value=initial),dict(Name='ETag',Value='"asset"')])
                page.write_bytes(json.dumps(dict(ManifestType='Publish',Endpoints=[row])).encode())
                web.stamp_asset_headers(page,0)
                return page.read_bytes()
            a=render('build one')
            b=render('build two')
            self.assertEqual(a,b)
            headers=json.loads(a)['Endpoints'][0]['ResponseHeaders']
            self.assertEqual(headers[0]['Value'],'Thu, 01 Jan 1970 00:00:00 GMT')
            self.assertEqual(headers[1]['Value'],'"asset"')
            web.stamp_asset_headers(page,1)
            self.assertNotEqual(page.read_bytes(),a)

    def test_unexpected_manifest_remains_unchanged(self):
        with TemporaryDirectory() as directory:
            page=Path(directory)/'publish.json'
            for count in (0,2):
                row=dict(ResponseHeaders=[dict(Name='Last-Modified',Value='time')]*count)
                raw=json.dumps(dict(ManifestType='Publish',Endpoints=[row])).encode()
                page.write_bytes(raw)
                with self.assertRaisesRegex(ValueError,'number of asset modification headers'):
                    web.stamp_asset_headers(page,0)
                self.assertEqual(page.read_bytes(),raw)

    def test_default_portable_launchers_are_opt_in(self):
        with TemporaryDirectory() as folder:
            path=Path(folder)
            build=path/'application'
            build.mkdir()
            (build/'main').write_bytes(b'ARDA')
            standalone=web.zip_tree(build,path/'standalone.zip')
            self.assertEqual(set(standalone),{'main','SHA256SUMS'})
            portable=path/'desktop'
            portable.mkdir()
            (portable/'main').write_bytes(b'ARDA')
            default=web.package_zip(portable,path/'portable.zip','a'*40)
            self.assertEqual(set(default)-set(standalone),{'Start-ARDA.cmd','Start-ARDA.py','README.txt'})
            self.assertEqual(default['main'],standalone['main'])


if __name__=='__main__':
    unittest.main()
