from gdo.base.GDO import GDO
from gdo.base.GDT import GDT
from gdo.core.GDO_User import GDO_User
from gdo.core.GDT_Container import GDT_Container
from gdo.date.Time import Time
from gdo.downloads.GDO_Download import GDO_Download
from gdo.table.MethodQueryTable import MethodQueryTable
from gdo.ui.GDT_Link import GDT_Link
from gdo.ui.GDT_Menu import GDT_Menu
from gdo.vote.GDT_VoteButtons import GDT_VoteButtons


class all(MethodQueryTable):
    """Display every published download."""

    def gdo_needs_authentication(self) -> bool:
        return False

    def gdo_table(self) -> GDO:
        return GDO_Download.table()

    def gdo_table_headers(self) -> list[GDT]:
        excluded = {'dl_file', 'dl_shop_product', 'dl_private_file', 'dl_level', 'dl_permission', 'dl_creator'}
        fields = []
        for field in super().gdo_table_headers():
            name = field.get_name()
            if name in excluded:
                continue
            if name == 'dl_created':
                field = field.copy_as().date_format(Time.FMT_DAY).shrink()
            elif name in ('dl_count', 'dl_price'):
                field = field.copy_as().shrink()
            fields.append(field)
        return fields

    def gdo_order_default(self):
        return 'dl_created DESC'

    def gdo_table_query(self):
        return super().gdo_table_query().where(GDO_Download.catalogue_filter())

    def render_dl_id(self, field: GDT, download: GDO_Download) -> str:
        return GDT_Link().href(
            self.gdo_module().href('crud', f'&id={download.get_id()}')
        ).text_raw(field.render_cell()).icon('edit').disabled(not self._env_user.is_staff()).render_html()

    def render_dl_title(self, field: GDT, download: GDO_Download) -> str:
        return GDT_Link().href(
            self.gdo_module().href('download', f'&download={download.get_id()}')
        ).text_raw(download.gdo_val('dl_title')).icon('download').render_html()

    def render_dl_price(self, field: GDT, download: GDO_Download) -> str:
        if download.gdo_val('dl_shop_product') is not None:
            from gdo.shop.GDO_ShopProduct import display_price
            product = download.shop_product()
            return f"{display_price(product.gdo_val('product_price'))} EUR" if product else '---'
        return field.render_cell()

    def render_dl_count(self, field: GDT, download: GDO_Download) -> str:
        stars = GDT_VoteButtons(self.gdo_module().href('vote'), download).stars().render_html()
        maximum = download.gdo_votes_table().gdo_max_vote_score()
        outcome = (f'{download.get_votes_score():.1f}/{maximum:.1f}' if download.get_votes_total()
                   else self.t('downloads_not_rated', ()))
        count = self.t('downloads_times', (int(field.get_val() or 0),))
        return (f'<div data-vote-scope>{stars} '
                f'<span data-vote-outcome>{outcome}</span> <span>({count})</span></div>')

    def gdo_execute(self) -> GDT_Container:
        content = GDT_Container().vertical()
        content.add_field(
            GDT_Menu().horizontal().add_field(
                GDT_Link().href(self.gdo_module().href('crud')).text('link_download_new').icon('add').disabled(not self._env_user.is_staff())
            )
        )
        return content.add_field(super().gdo_execute())
