import unittest
from unittest.mock import Mock, patch

from gdo.base.Application import Application
from gdo.base.Cache import Cache
from gdo.base.Render import Mode
from gdo.core.GDT_Permission import GDT_Permission
from gdo.date.Time import Time
from gdo.downloads.GDO_Download import GDO_Download
from gdo.downloads.method.all import all as downloads_all
from gdo.downloads.method.crud import crud
from gdo.downloads.method.download import download
from gdo.downloads.module_downloads import module_downloads
from gdo.file.GDT_FileSize import GDT_FileSize


class DownloadPermissionTest(unittest.TestCase):
    def setUp(self):
        Application.mode(Mode.render_html)
        Cache.init()
        self.item = GDO_Download()
        self.item.gdo_val = lambda key: {'dl_level': '2', 'dl_permission': '7'}.get(key)
        self.permission = Mock()
        self.permission.get_name.return_value = 'voice'
        self.price = 0
        self.item.gdo_value = lambda key: self.permission if key == 'dl_permission' else self.price
        self.user = Mock()
        self.user.is_user.return_value = True
        self.user.get_level.return_value = 2
        self.user.is_authenticated.return_value = True
        self.user.has_permission.return_value = False

    def test_public_table_hides_internal_fields_and_formats_creation_as_day(self):
        with patch('gdo.downloads.GDO_Download.module_enabled', return_value=False):
            listing = downloads_all()
            fields = {field.get_name(): field for field in listing.gdo_table_headers()}
            source = listing.gdo_table().columns()
        self.assertEqual({'dl_id', 'dl_title', 'dl_description', 'dl_count', 'dl_created'}, set(fields))
        self.assertEqual(Time.FMT_DAY, fields['dl_created']._date_format)
        self.assertEqual(Time.FMT_AGO, source['dl_created']._date_format)
        self.assertTrue(fields['dl_count'].is_shrink())
        self.assertTrue(fields['dl_created'].is_shrink())
        self.assertFalse(source['dl_count'].is_shrink())

    def test_public_table_shrinks_price_when_payment_is_enabled(self):
        with patch('gdo.downloads.GDO_Download.module_enabled', return_value=True):
            listing = downloads_all()
            fields = {field.get_name(): field for field in listing.gdo_table_headers()}
            self.assertTrue(fields['dl_price'].is_shrink())
            self.assertFalse(listing.gdo_table().columns()['dl_price'].is_shrink())

    def test_staff_form_uses_optional_permission(self):
        editor = crud()
        module = module_downloads()
        with patch('gdo.downloads.GDO_Download.module_enabled', return_value=False), \
                patch('gdo.downloads.method.crud.module_enabled', return_value=False), \
                patch.object(editor, 'gdo_module', return_value=module):
            fields = {field.get_name(): field for field in editor.gdo_form_fields(self.item)}
            self.assertEqual(256_000_000, fields['dl_file']._max_len)
        self.assertIsInstance(fields['dl_permission'], GDT_Permission)
        self.assertFalse(fields['dl_permission'].is_not_null())

    def test_staff_form_uses_configured_upload_limit(self):
        editor = crud()
        module = module_downloads()
        config = module.config_column('dl_max_upload_size')
        self.assertIsInstance(config, GDT_FileSize)
        config.val('25 MB')
        with patch('gdo.downloads.GDO_Download.module_enabled', return_value=False), \
                patch('gdo.downloads.method.crud.module_enabled', return_value=False), \
                patch.object(editor, 'gdo_module', return_value=module):
            fields = {field.get_name(): field for field in editor.gdo_form_fields(self.item)}
            self.assertEqual(25_000_000, fields['dl_file']._max_len)

    def test_permission_requires_authentication_and_matching_role(self):
        self.assertFalse(self.item.can_download(self.user))
        self.user.has_permission.assert_called_once_with('voice')
        self.user.has_permission.return_value = True
        self.user.is_authenticated.return_value = False
        self.assertFalse(self.item.can_download(self.user))
        self.user.is_authenticated.return_value = True
        self.assertTrue(self.item.can_download(self.user))
        self.permission = None
        self.assertFalse(self.item.can_download(self.user))

    def test_permission_does_not_replace_level_or_payment(self):
        self.user.has_permission.return_value = True
        self.user.get_level.return_value = 1
        self.assertFalse(self.item.can_download(self.user))
        self.user.get_level.return_value = 2
        self.price = 5
        with patch('gdo.downloads.GDO_Download.module_enabled', return_value=True), \
                patch.object(self.item, 'has_download_token', return_value=False) as token:
            self.assertFalse(self.item.can_download(self.user))
            token.return_value = True
            self.assertTrue(self.item.can_download(self.user))

    def test_blank_permission_keeps_existing_access(self):
        self.item.gdo_val = lambda key: '2' if key == 'dl_level' else None
        self.assertTrue(self.item.can_download(self.user))
        self.user.has_permission.assert_not_called()

    def test_download_denial_does_not_read_file(self):
        method = download()
        method._env_user = self.user
        method.get_download = Mock(return_value=self.item)
        with patch.object(Application, 'status') as status, \
                patch.object(method, 'err', return_value='denied'), \
                patch.object(self.item, 'get_file') as get_file:
            self.assertEqual('denied', method.gdo_execute())
            status.assert_called_once_with('403 Forbidden')
            get_file.assert_not_called()

    def test_download_module_checks_restricted_files_on_preview(self):
        file = Mock()
        file.get_id.return_value = '42'
        with patch.object(GDO_Download, 'table') as table:
            query = table.return_value.select.return_value
            query.where.return_value.nocache.return_value.exec.return_value.fetch_all.return_value = [self.item]
            self.assertFalse(module_downloads().gdo_file_preview_allowed(file, self.user))
            query.where.assert_called_once_with('dl_file=42')
            self.user.has_permission.return_value = True
            self.assertTrue(module_downloads().gdo_file_preview_allowed(file, self.user))
