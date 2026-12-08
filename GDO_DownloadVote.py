from gdo.vote.GDO_VoteTable import GDO_VoteTable


class GDO_DownloadVote(GDO_VoteTable):
    def gdo_min_vote_score(self) -> int:
        return 1

    def gdo_max_vote_score(self) -> int:
        return 4

    def gdo_votes_table(self):
        return self.table()

    def gdo_vote_object_table(self):
        from gdo.downloads.GDO_Download import GDO_Download
        return GDO_Download.table()
