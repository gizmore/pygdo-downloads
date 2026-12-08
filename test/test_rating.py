import unittest
from unittest.mock import Mock, patch

from gdo.base.Application import Application
from gdo.base.Cache import Cache
from gdo.base.Render import Mode
from gdo.downloads.GDO_Download import GDO_Download
from gdo.downloads.GDO_DownloadVote import GDO_DownloadVote
from gdo.downloads.method.all import all as downloads_all
from gdo.downloads.method.vote import vote
from gdo.downloads.module_downloads import module_downloads


class DownloadRatingTest(unittest.TestCase):
    def setUp(self):
        Application.mode(Mode.render_html)
        Cache.init()
        self.enterContext(patch('gdo.downloads.GDO_Download.module_enabled', return_value=False))
        self.listing = downloads_all()
        module = Mock()
        module.href.return_value = '/downloads.vote.html'
        self.listing.gdo_module = Mock(return_value=module)
        self.listing.t = Mock(side_effect=lambda key, args: {
            'downloads_times': '%d times', 'downloads_not_rated': 'Not rated yet',
        }[key] % args)

    def test_vote_dependency_and_server_side_scale(self):
        module = module_downloads()
        self.assertIn('vote', module.gdo_dependencies())
        with patch('gdo.downloads.module_downloads.module_enabled', return_value=False):
            self.assertIn(GDO_DownloadVote, module.gdo_classes())
        method = vote()
        score = next(field for field in method.gdo_parameters() if field.get_name() == 'score')
        for value, valid in (('1', True), ('4', True), ('0', False), ('5', False)):
            with self.subTest(value=value):
                self.assertEqual(valid, score.validate(value))
        self.assertEqual('web', method.gdo_connectors())
        self.assertTrue(method.gdo_needs_authentication())

    def test_download_count_cell_has_stars_average_and_separate_download_count(self):
        item = GDO_Download.blank({'dl_id': '42', 'dl_count': '17', 'dl_vote_count': '5', 'dl_vote_score': '3.6'}, False)
        with patch.object(Application, 'IS_HTTP', True), \
                patch.object(Application, 'get_current_user', return_value=Mock()), \
                patch.object(Application, 'storage', return_value={}), \
                patch('gdo.vote.GDT_VoteButtons.GDT_CSRF.generate_token', return_value='token'), \
                patch('gdo.vote.GDT_VoteButtons.t', side_effect=lambda key, args=None: (
                    'Vote %d out of %d' % args if args else 'Vote')):
            output = self.listing.render_dl_count(item.column('dl_count'), item)
        self.assertIn('action="/downloads.vote.html"', output)
        self.assertIn('name="csrf" value="token"', output)
        self.assertEqual(4, output.count('★'))
        self.assertIn('name="score" value="4" aria-label="Vote 4 out of 4"', output)
        self.assertIn('<span data-vote-outcome>3.6/4.0</span>', output)
        self.assertIn('<span>(17 times)</span>', output)

    def test_guest_sees_unrated_count_without_vote_buttons(self):
        item = GDO_Download.blank({'dl_id': '42', 'dl_count': '0', 'dl_vote_count': '0'}, False)
        user = Mock()
        user.is_authenticated.return_value = False
        with patch.object(Application, 'IS_HTTP', True), patch.object(Application, 'get_current_user', return_value=user):
            output = self.listing.render_dl_count(item.column('dl_count'), item)
        self.assertNotIn('<form', output)
        self.assertIn('<span data-vote-outcome>Not rated yet</span>', output)
        self.assertIn('<span>(0 times)</span>', output)
