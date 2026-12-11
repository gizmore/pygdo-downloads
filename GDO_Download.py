from gdo.base.Cache import Cache
from gdo.base.GDO import GDO
from gdo.base.GDT import GDT
from gdo.base.Util import module_enabled
from gdo.core.GDO_File import GDO_File
from gdo.core.GDT_AutoInc import GDT_AutoInc
from gdo.core.GDT_Creator import GDT_Creator
from gdo.core.GDT_Decimal import GDT_Decimal
from gdo.core.GDT_Permission import GDT_Permission
from gdo.core.GDT_String import GDT_String
from gdo.core.GDT_UInt import GDT_UInt
from gdo.date.GDT_Created import GDT_Created
from gdo.file.GDT_File import GDT_File
from gdo.ui.GDT_Title import GDT_Title
from gdo.user.GDT_Level import GDT_Level
from gdo.vote.GDT_VoteCount import GDT_VoteCount
from gdo.vote.GDT_VoteOutcome import GDT_VoteOutcome
from gdo.vote.WithVotes import WithVotes


class GDO_Download(WithVotes, GDO):
    """A downloadable file with public metadata and a download counter."""

    @staticmethod
    def gdt_price() -> GDT:
        """Use Payment's money field only while the optional friendency is active."""
        if module_enabled('payment'):
            from gdo.payment.GDT_Money import GDT_Money
            return GDT_Money('dl_price').not_null().initial('0.00')
        return GDT_Decimal('dl_price').digits(13, 4).precision(2).fill_zeroes(True).label('price').icon('money').not_null().initial('0.00').hidden()

    def gdo_columns(self) -> list[GDT]:
        return [
            GDT_AutoInc('dl_id'),
            GDT_Title('dl_title').not_null(),
            GDT_String('dl_description').maxlen(2048),
            GDT_File('dl_file'),
            GDT_UInt('dl_shop_product').min(1).not_null(False).unique().hidden(),
            GDT_String('dl_private_file').ascii().maxlen(128).hidden(),
            GDT_Level('dl_level').not_null().initial('0'),
            GDT_Permission('dl_permission').label('dl_permission'),
            self.gdt_price(),
            GDT_UInt('dl_count').not_null().initial('0'),
            GDT_Created('dl_created'),
            GDT_Creator('dl_creator'),
            GDT_VoteCount('dl_vote_count').hidden(),
            GDT_VoteOutcome('dl_vote_score').hidden(),
        ]

    def gdo_votes_table(self):
        from gdo.downloads.GDO_DownloadVote import GDO_DownloadVote
        return GDO_DownloadVote.table()

    def gdo_vote_object_table(self):
        return self.table()

    def get_file(self) -> GDO_File:
        return self.gdo_value('dl_file')[0]

    @staticmethod
    def private_path(filename):
        if not isinstance(filename, str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,127}', filename):
            raise ValueError('Invalid shop download filename')
        protected = Path(Application.file_path('protected')).resolve()
        root = protected / 'shop-downloads'
        path = (root / filename).resolve()
        if path != root / filename or not path.is_file():
            raise ValueError('Shop download file is unavailable')
        return path

    @classmethod
    def catalogue_filter(cls):
        if not module_enabled('shop'):
            return 'dl_shop_product IS NULL'
        return ('dl_shop_product IS NULL OR EXISTS (SELECT 1 FROM gdo_shopproduct '
                'WHERE product_id=dl_shop_product AND product_published=1 AND product_catalogue=1 '
                'AND product_needs_shipping=0)')

    def shop_product(self):
        if not (product_id := self.gdo_val('dl_shop_product')) or not module_enabled('shop'):
            return None
        from gdo.shop.GDO_ShopProduct import GDO_ShopProduct
        return (GDO_ShopProduct.table().select().where(
            f'product_id={int(product_id)} AND product_published=1 AND product_catalogue=1 '
            'AND product_needs_shipping=0').first().nocache().exec().fetch_object())

    def render_name(self) -> str:
        return self.gdo_val('dl_title')

    def can_download(self, user) -> bool:
        """Check authentication, level, required permission and payment."""
        if not user or not user.is_user() or user.get_level() < int(self.gdo_val('dl_level') or 0):
            return False
        if self.gdo_val('dl_permission') is not None:
            permission = self.gdo_value('dl_permission')
            if not permission or not user.is_authenticated() or not user.has_permission(permission.get_name()):
                return False
        if self.gdo_val('dl_shop_product') is not None:
            return bool(user.is_authenticated() and module_enabled('payment') and self.has_download_token(user))
        if not self.gdo_value('dl_price'):
            return True
        if not module_enabled('payment'):
            return False
        return self.has_download_token(user)

    def has_download_token(self, user) -> bool:
        from gdo.downloads.GDO_DownloadToken import GDO_DownloadToken
        return GDO_DownloadToken.table().select().where(
            f'dlt_download={self.get_id()} AND dlt_user={user.get_id()} AND dlt_paid'
        ).first().nocache().exec().fetch_object() is not None

    @classmethod
    def num_downloads(cls) -> int:
        if (num := Cache.get('downloads', 'total', None)) is None:
            num = cls.query_num_downloads()
            Cache.set('downloads', 'total', num)
        return int(num)

    @classmethod
    def query_num_downloads(cls) -> int:
        return int(cls.table().select('COUNT(*)').where(cls.catalogue_filter()).exec().fetch_val() or 0)

    def gdo_after_create(self, gdo):
        Cache.remove('downloads', 'total')

    def gdo_after_delete(self, gdo):
        Cache.remove('downloads', 'total')
from pathlib import Path
import re

from gdo.base.Application import Application
