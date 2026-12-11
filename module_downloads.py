from gdo.base.GDO import GDO
from gdo.base.GDO_Module import GDO_Module
from gdo.base.Trans import t
from gdo.base.Util import module_enabled
from gdo.downloads.GDO_Download import GDO_Download
from gdo.downloads.GDO_DownloadVote import GDO_DownloadVote
from gdo.file.GDT_FileSize import GDT_FileSize
from gdo.ui.GDT_Link import GDT_Link

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from gdo.ui.GDT_Page import GDT_Page


class module_downloads(GDO_Module):

    def gdo_dependencies(self) -> list:
        return ['file', 'table', 'vote']

    def gdo_friendencies(self) -> list:
        return ['payment']

    def gdo_module_config(self) -> list[GDT]:
        return [GDT_FileSize('dl_max_upload_size').not_null().min(1).initial('256MB')
                .tooltip('tt_dl_max_upload_size')]

    def gdo_classes(self) -> list[type[GDO]]:
        classes = [GDO_Download, GDO_DownloadVote]
        if module_enabled('payment'):
            from gdo.downloads.GDO_DownloadToken import GDO_DownloadToken
            classes.append(GDO_DownloadToken)
        return classes

    def gdo_file_preview_allowed(self, file, user) -> bool:
        if not file.is_persisted():
            return True
        downloads = GDO_Download.table().select().where(
            f'dl_file={int(file.get_id())}'
        ).nocache().exec().fetch_all()
        return all((download.gdo_val('dl_shop_product') is None and
                    download.gdo_val('dl_permission') is None and not download.gdo_value('dl_price'))
                   or (user and user.is_authenticated() and download.can_download(user))
                   for download in downloads)

    def gdo_init_sidebar(self, page: 'GDT_Page'):
        count = GDO_Download.num_downloads()
        page._left_bar.add_field(
            GDT_Link().href(self.href('all')).text_raw(t('link_downloads', (count,))).icon('download')
        )
