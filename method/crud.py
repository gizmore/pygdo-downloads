from gdo.base.GDO import GDO
from gdo.base.GDT import GDT
from gdo.base.Util import module_enabled
from gdo.downloads.GDO_Download import GDO_Download
from gdo.form.MethodCrud import MethodCrud


class crud(MethodCrud):
    """Staff editor for the public download catalogue."""

    def gdo_method_hidden(self) -> bool:
        return True

    def gdo_user_permission(self) -> str:
        return 'staff'

    def gdo_table(self) -> GDO:
        return GDO_Download.table()

    def gdo_form_fields(self, gdo: GDO) -> list[GDT]:
        fields = [
            gdo.column('dl_title'),
            gdo.column('dl_description'),
            gdo.column('dl_file'),
            gdo.column('dl_level'),
            gdo.column('dl_permission'),
        ]
        if module_enabled('payment'):
            fields.append(gdo.column('dl_price'))
        return fields
