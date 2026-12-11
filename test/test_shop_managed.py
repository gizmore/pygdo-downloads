from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from gdo.base.Application import Application
from gdo.base.Render import Mode
from gdo.downloads.GDO_Download import GDO_Download
from gdo.downloads.method.download import download
from gdo.file.GDT_FileOut import GDT_FileOut


class ManagedDownloadTest(unittest.TestCase):
    def test_existing_unmanaged_rows_keep_nullable_shop_fields(self):
        with (patch.object(Application, 'get_mode', return_value=Mode.render_html),
              patch('gdo.downloads.GDO_Download.module_enabled', return_value=False)):
            fields = {field.get_name(): field for field in GDO_Download().gdo_columns()}
        self.assertFalse(fields['dl_shop_product'].is_not_null())
        self.assertFalse(fields['dl_file'].is_not_null())

    def test_downloader_cannot_use_unpaid_managed_file_even_with_zero_legacy_price(self):
        item = GDO_Download()
        item.gdo_val = Mock(side_effect={'dl_shop_product': '4'}.get)
        item.gdo_value = Mock(return_value=0)
        user = Mock(get_level=Mock(return_value=0))
        with (patch('gdo.downloads.GDO_Download.module_enabled', return_value=True),
              patch.object(item, 'has_download_token', return_value=False) as token):
            user.is_authenticated.return_value = True
            self.assertFalse(item.can_download(user))
            token.assert_called_once_with(user)
            token.return_value = True
            self.assertTrue(item.can_download(user))
            user.is_authenticated.return_value = False
            self.assertFalse(item.can_download(user))

    def test_nonbuyer_sees_buy_link_and_buyer_gets_protected_file(self):
        method = download.__new__(download)
        method._env_user = Mock(is_authenticated=Mock(side_effect=[False, True]))
        product = Mock(gdo_val=Mock(side_effect={
            'product_price': '1.0000', 'product_slug': 'mira-inside-sticker'}.get))
        item = Mock(gdo_val=Mock(side_effect={'dl_shop_product': '4', 'dl_title': 'Mira Inside — 6er Vorteilspack',
                                             'dl_private_file': 'mira-inside.svg'}.get),
                    shop_product=Mock(return_value=product),
                    can_download=Mock(return_value=True))
        method.get_download = Mock(return_value=item)
        with (tempfile.TemporaryDirectory() as output,
              patch.object(Application, 'get_mode', return_value=Mode.render_html),
              patch.object(Application, 'header') as header,
              patch('gdo.downloads.method.download.href', return_value='/shop-product') as href,
              patch.object(Application, 'file_path', return_value=f'{output}/protected')):
            private = Path(output) / 'protected/shop-downloads'
            private.mkdir(parents=True)
            asset = private / 'mira-inside.svg'
            asset.write_text('<svg/>', encoding='ascii')
            offer = method.gdo_execute()
            self.assertEqual('/shop-product', offer.get_fields()[-1].get_href())
            href.assert_called_once_with('shop', 'product', positional=('mira-inside-sticker',))
            item.get_file.assert_not_called()
            response = method.gdo_execute()
            self.assertIsInstance(response, GDT_FileOut)
            self.assertEqual(str(asset), response._path)
            header.assert_any_call('Content-Disposition', 'attachment; filename="mira-inside.svg"')
            for name in ('../outside.svg', '/tmp/outside.svg', 'file\n.svg'):
                with self.assertRaises(ValueError):
                    GDO_Download.private_path(name)
