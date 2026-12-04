from gdo.base.Application import Application
from gdo.base.GDT import GDT
from gdo.base.Method import Method
from gdo.core.GDT_Object import GDT_Object
from gdo.downloads.GDO_Download import GDO_Download
from gdo.file.GDT_FileOut import GDT_FileOut


class download(Method):
    """Send a download only after its access checks pass."""

    def gdo_needs_authentication(self) -> bool:
        return True

    def gdo_parameters(self) -> list[GDT]:
        return [
            GDT_Object('download').table(GDO_Download.table()).not_null(),
        ]

    def get_download(self) -> GDO_Download:
        return self.param_value('download')

    def gdo_execute(self) -> GDT:
        download = self.get_download()
        if not download.can_download(self._env_user):
            Application.status('403 Forbidden')
            return self.err('err_download_access')

        if download.gdo_val('dl_permission') is not None:
            Application.header('Cache-Control', 'private, no-store')
        file = download.get_file()
        Application.header('Content-Type', file.get_mime())
        Application.header('Content-Length', str(file.get_size()))
        Application.header('Content-Disposition', f'attachment; filename="{file.get_name()}"')
        return GDT_FileOut().path(file.get_path())
