from gdo.base.Application import Application
from gdo.base.GDT import GDT
from gdo.base.Method import Method
from gdo.base.util.href import href
from gdo.core.GDT_Container import GDT_Container
from gdo.core.GDT_Object import GDT_Object
from gdo.downloads.GDO_Download import GDO_Download
from gdo.file.GDT_FileOut import GDT_FileOut
from gdo.message.GDT_HTML import GDT_HTML
from gdo.ui.GDT_Link import GDT_Link


class download(Method):
    """Send a download only after its access checks pass."""

    def gdo_needs_authentication(self) -> bool:
        # A shop download's purchase page is public, but its file never is.
        return False

    def gdo_parameters(self) -> list[GDT]:
        return [
            GDT_Object('download').table(GDO_Download.table()).not_null(),
        ]

    def get_download(self) -> GDO_Download:
        return self.param_value('download')

    def gdo_execute(self) -> GDT:
        download = self.get_download()
        user = self._env_user
        managed = download.gdo_val('dl_shop_product') is not None
        if managed or download.gdo_val('dl_permission') is not None or download.gdo_value('dl_price'):
            Application.header('Cache-Control', 'private, no-store')
        if not user or not user.is_authenticated() or not download.can_download(user):
            if managed and (product := download.shop_product()):
                from gdo.shop.GDO_ShopProduct import display_price
                price = f"{display_price(product.gdo_val('product_price'))} EUR"
                return GDT_Container().vertical().add_fields(
                    GDT_HTML().text(download.gdo_val('dl_title')),
                    GDT_HTML().text(download.gdo_val('dl_description') or ''),
                    GDT_Link().href(href('shop', 'product', positional=(product.gdo_val('product_slug'),)))
                    .text('downloads_buy_for', (price,)).icon('shopping'))
            Application.status('403 Forbidden')
            return self.err('err_download_access')

        if managed:
            try:
                path = GDO_Download.private_path(download.gdo_val('dl_private_file'))
                size = path.stat().st_size
            except (OSError, ValueError):
                Application.status('404 Not Found')
                return self.err('err_download_unavailable')
            Application.header('Content-Type', 'application/octet-stream')
            Application.header('Content-Length', str(size))
            Application.header('Content-Disposition', f'attachment; filename="{path.name}"')
            Application.header('X-Content-Type-Options', 'nosniff')
            return GDT_FileOut().path(str(path), length=size)
        file = download.get_file()
        Application.header('Content-Type', file.get_mime())
        Application.header('Content-Length', str(file.get_size()))
        Application.header('Content-Disposition', f'attachment; filename="{file.get_name()}"')
        return GDT_FileOut().path(file.get_path())
