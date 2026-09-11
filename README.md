# pygdo-downloads

Downloads manager module for the PyGDO framework.

It provides `GDO_Download`, a public downloadable-file catalogue, and the
`Downloads.all` table view. The left navigation shows the current number of
published downloads and links to that overview. Purchases are represented by
`GDO_DownloadToken`, a purchaser-bound `WithPayment` object which becomes
redeemable after payment confirmation.
