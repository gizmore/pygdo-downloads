from gdo.base.GDO import GDO
from gdo.base.GDT import GDT
from gdo.core.GDO_User import GDO_User
from gdo.core.GDT_Container import GDT_Container
from gdo.downloads.GDO_Download import GDO_Download
from gdo.table.MethodQueryTable import MethodQueryTable
from gdo.ui.GDT_Link import GDT_Link
from gdo.ui.GDT_Menu import GDT_Menu


class all(MethodQueryTable):
    """Display every published download."""

    def gdo_needs_authentication(self) -> bool:
        return False

    def gdo_table(self) -> GDO:
        return GDO_Download.table()

    def gdo_order_default(self):
        return 'dl_created DESC'

    def render_dl_id(self, field: GDT, download: GDO_Download) -> str:
        return GDT_Link().href(
            self.gdo_module().href('crud', f'&id={download.get_id()}')
        ).text_raw(field.render_cell()).icon('edit').disabled(not self._env_user.is_staff()).render_html()

    def render_dl_title(self, field: GDT, download: GDO_Download) -> str:
        return GDT_Link().href(
            self.gdo_module().href('download', f'&download={download.get_id()}')
        ).text_raw(download.gdo_val('dl_title')).icon('download').render_html()

    def gdo_execute(self) -> GDT_Container:
        content = GDT_Container().vertical()
        content.add_field(
            GDT_Menu().horizontal().add_field(
                GDT_Link().href(self.gdo_module().href('crud')).text('link_download_new').icon('add').disabled(not self._env_user.is_staff())
            )
        )
        return content.add_field(super().gdo_execute())
