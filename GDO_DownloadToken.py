from gdo.base.GDO import GDO
from gdo.base.GDT import GDT
from gdo.core.GDT_AutoInc import GDT_AutoInc
from gdo.core.GDT_Bool import GDT_Bool
from gdo.core.GDT_Object import GDT_Object
from gdo.core.GDT_Token import GDT_Token
from gdo.core.GDT_User import GDT_User
from gdo.date.GDT_Created import GDT_Created
from gdo.downloads.GDO_Download import GDO_Download
from gdo.payment.WithPayment import WithPayment


class GDO_DownloadToken(GDO, WithPayment):
    """A purchaser-bound token granting access to one downloadable file."""

    def gdo_columns(self) -> list[GDT]:
        return [
            GDT_AutoInc('dlt_id'),
            GDT_Object('dlt_download').table(GDO_Download.table()).not_null().cascade_delete(),
            GDT_User('dlt_user').not_null().cascade_delete(),
            GDT_Token('dlt_token').not_null().unique(),
            GDT_Bool('dlt_paid').not_null().initial('0'),
            GDT_Created('dlt_created'),
        ]

    def gdo_before_create(self, gdo):
        if not gdo.gdo_val('dlt_token'):
            gdo.set_val('dlt_token', GDT_Token.random())

    def get_download(self) -> GDO_Download:
        return self.gdo_value('dlt_download')

    def gdo_price(self, user) -> float:
        return float(self.get_download().gdo_value('dl_price') or 0)

    async def gdo_purchased(self, user) -> bool:
        if user.get_id() != self.gdo_val('dlt_user'):
            return False
        if self.gdo_val('dlt_paid') != '1':
            self.set_val('dlt_paid', '1').save()
        return True

    def is_paid(self) -> bool:
        return self.gdo_val('dlt_paid') == '1'
