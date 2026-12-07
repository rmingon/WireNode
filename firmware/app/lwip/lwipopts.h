/*
 * Configuration lwIP WireNode : NO_SYS (boucle principale, API raw),
 * 64 Ko de RAM au total.
 */
#ifndef LWIPOPTS_H
#define LWIPOPTS_H

#define NO_SYS                          1
#define SYS_LIGHTWEIGHT_PROT            0
#define LWIP_SOCKET                     0
#define LWIP_NETCONN                    0
#define LWIP_TIMERS                     1

/* Mémoire */
#define MEM_ALIGNMENT                   4
#define MEM_SIZE                        (14 * 1024)
#define MEMP_NUM_PBUF                   16
#define MEMP_NUM_UDP_PCB                6
#define MEMP_NUM_TCP_PCB                8
#define MEMP_NUM_TCP_PCB_LISTEN         3
#define MEMP_NUM_TCP_SEG                24
#define MEMP_NUM_SYS_TIMEOUT            (LWIP_NUM_SYS_TIMEOUT_INTERNAL + 4)
#define PBUF_POOL_SIZE                  10
#define PBUF_POOL_BUFSIZE               1536

/* IPv4 */
#define LWIP_IPV4                       1
#define LWIP_IPV6                       0
#define LWIP_ARP                        1
#define LWIP_ETHERNET                   1
#define LWIP_ICMP                       1
#define LWIP_RAW                        0
#define LWIP_DHCP                       1
#define LWIP_DHCP_DOES_ACD_CHECK        0
#define LWIP_ACD                        0
#define LWIP_IGMP                       1   /* mDNS */
#define LWIP_DNS                        1
#define LWIP_DNS_SUPPORT_MDNS_QUERIES   1   /* résolution de homeassistant.local */
#define LWIP_UDP                        1
#define LWIP_TCP                        1
#define LWIP_NETIF_HOSTNAME             1
#define LWIP_NETIF_STATUS_CALLBACK      1
#define LWIP_NETIF_LINK_CALLBACK        1
#define LWIP_NETIF_EXT_STATUS_CALLBACK  1
#define LWIP_SINGLE_NETIF               1
#define LWIP_NUM_NETIF_CLIENT_DATA      1   /* mDNS */

/* TCP */
#define TCP_MSS                         1460
#define TCP_WND                         (4 * TCP_MSS)
#define TCP_SND_BUF                     (4 * TCP_MSS)
#define TCP_SND_QUEUELEN                ((4 * TCP_SND_BUF) / TCP_MSS)
#define LWIP_TCP_KEEPALIVE              1

/* Checksums logiciels (offload MAC désactivé dans le pilote, v1) */
#define CHECKSUM_GEN_IP                 1
#define CHECKSUM_GEN_UDP                1
#define CHECKSUM_GEN_TCP                1
#define CHECKSUM_CHECK_IP               1
#define CHECKSUM_CHECK_UDP              1
#define CHECKSUM_CHECK_TCP              1

/* mDNS */
#define LWIP_MDNS_RESPONDER             1
#define MDNS_MAX_SERVICES               2

/* SNTP : serveurs fournis par DHCP (option 42), sinon pool.ntp.org */
#define SNTP_SERVER_DNS                 1
#define SNTP_GET_SERVERS_FROM_DHCP      1
#define SNTP_MAX_SERVERS                2
#define SNTP_UPDATE_DELAY               (3600 * 1000)
void wn_time_set(unsigned long sec);
#define SNTP_SET_SYSTEM_TIME(sec)       wn_time_set(sec)
#define LWIP_DHCP_GET_NTP_SRV           1
#define LWIP_DHCP_MAX_NTP_SERVERS       2

/* MQTT */
#define MQTT_OUTPUT_RINGBUF_SIZE        1536
#define MQTT_VAR_HEADER_BUFFER_LEN      512
#define MQTT_REQ_MAX_IN_FLIGHT          8
#define MQTT_CYCLIC_TIMER_INTERVAL      5

/* HTTP (page de configuration + OTA) */
#define LWIP_HTTPD_CGI                  0
#define LWIP_HTTPD_SSI                  0
#define LWIP_HTTPD_SUPPORT_POST         1
#define LWIP_HTTPD_POST_MAX_RESPONSE_URI_LEN 32
#define LWIP_HTTPD_CUSTOM_FILES         1
#define LWIP_HTTPD_DYNAMIC_HEADERS      1
#define LWIP_HTTPD_DYNAMIC_FILE_READ    0
#define LWIP_HTTPD_FILE_STATE           0
#define HTTPD_USE_CUSTOM_FSDATA         1
#define LWIP_HTTPD_MAX_REQ_LENGTH       1024
#define LWIP_HTTPD_REQ_BUFSIZE          1024
#define HTTPD_SERVER_AGENT              "WireNode"

/* Divers */
#define LWIP_STATS                      0
#define LWIP_PROVIDE_ERRNO              1
#define LWIP_DEBUG                      0

#endif
