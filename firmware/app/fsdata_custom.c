/* Aucun fichier statique : toutes les pages sont servies par web.c
 * (fs_open_custom). Fichier requis par httpd quand HTTPD_USE_CUSTOM_FSDATA=1. */
#define FS_ROOT     NULL
#define FS_NUMFILES 0
