"""发布回归。仅用合成样本，永不连接外部服务。"""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import publish_pair as pair


class PublishTests(unittest.TestCase):
    def test_pair_excludes_private_override(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            for src in (pair.ROOT / 'verge').rglob('*'):
                if src.is_file() and (src.name in ('icons.json','render-local.sh','test_config.py','compose-ini.sh','20-routing.ini') or
                                      src.parent.name == 'rulesets' and src.suffix == '.ini'):
                    dst = root / src.relative_to(pair.ROOT)
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    dst.write_bytes(src.read_bytes())
            override = root / 'verge/generated/local/override.local.ini'
            override.parent.mkdir(parents=True)
            override.write_text('[rules]\nruleset=DIRECT,[]DOMAIN,private-canary.example.org\n')
            with patch.object(pair, 'ROOT', root), patch('public.ROOT', root):
                data = pair.render()
        self.assertEqual(set(data), {'houjia.local-template.ini','houjia.local-template.yaml'})
        self.assertIn('https://www.apple.com/apple-touch-icon.png',data['houjia.local-template.yaml']['content'])
        self.assertNotIn('private-canary' , str(data))
        with patch.dict(pair.os.environ, CONFIG_PAIR_GIST_ID='0'*32), patch.object(pair.subprocess,'run') as mock:
            mock.return_value.returncode = 0
            mock.return_value.stdout = json.dumps({'files':data})
            pair.publish(data)
            self.assertEqual(mock.call_count,2)
            self.assertEqual(json.loads(mock.call_args_list[0].kwargs['input'])['files'],data)
            mock.return_value.stdout = '{"files":{}}'
            with self.assertRaises(SystemExit):
                pair.publish(data)


if __name__ == '__main__':
    unittest.main()
