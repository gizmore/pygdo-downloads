from gdo.base.GDO import GDO
from gdo.base.GDO_Module import GDO_Module
from gdo.base.Trans import t
from gdo.base.Util import module_enabled
from gdo.downloads.GDO_Download import GDO_Download
from gdo.ui.GDT_Link import GDT_Link

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from gdo.ui.GDT_Page import GDT_Page


class module_downloads(GDO_Module):

    def gdo_dependencies(self) -> list:
        return ['file', 'table']

    def gdo_friendencies(self) -> list:
        return ['payment']

    def gdo_classes(self) -> list[type[GDO]]:
        classes = [GDO_Download]
        if module_enabled('payment'):
            from gdo.downloads.GDO_DownloadToken import GDO_DownloadToken
            classes.append(GDO_DownloadToken)
        return classes

    def gdo_init_sidebar(self, page: 'GDT_Page'):
        count = GDO_Download.num_downloads()
        page._left_bar.add_field(
            GDT_Link().href(self.href('all')).text_raw(t('link_downloads', (count,))).icon('download')
        )
