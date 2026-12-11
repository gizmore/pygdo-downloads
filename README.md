# pygdo-downloads

Downloads manager module for the PyGDO framework.

It provides `GDO_Download`, a public downloadable-file catalogue, and the
`Downloads.all` table view. The left navigation shows the current number of
published downloads and links to that overview. Purchases are represented by
`GDO_DownloadToken`, a purchaser-bound `WithPayment` object which becomes
redeemable after payment confirmation.

Shop can provision a download linked to a digital product. Published shop
downloads are listed here, and their download page offers a link to buy the
product until a verified live payment grants the user's token. These files
are served from `protected/shop-downloads/`, not from a public file record.
Migrate the `downloads` schema before enabling this feature on an existing
installation.

The staff editor can set an optional required permission (`dl_permission`) on
each download. It is checked in addition to the required level and any
payment. A blank permission leaves existing access rules unchanged. Catalogue
metadata stays public; a generic file preview link does not grant access to
a permission-protected download.

Admins can set `dl_max_upload_size` per instance (default: 256 MB). The
browser checks file size before uploading; PyGDO also enforces the limit.
The web server's request-size limit is configured separately.
