from gdo.downloads.GDO_Download import GDO_Download
from gdo.downloads.GDO_DownloadVote import GDO_DownloadVote
from gdo.vote.MethodVote import MethodVote


class vote(MethodVote):
    def gdo_connectors(self) -> str:
        return 'web'

    def gdo_needs_authentication(self) -> bool:
        return True

    def gdo_votes_table(self):
        return GDO_DownloadVote.table()

    def gdo_vote_object_table(self):
        return GDO_Download.table()

    def gdo_web_vote_return(self, obj):
        return self.gdo_module().href('all')
