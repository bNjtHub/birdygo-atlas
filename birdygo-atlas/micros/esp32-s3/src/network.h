#include "esp_event.h"
#include "esp_netif.h"
#include "esp_wifi.h"
#include "esp_random.h"
#include "esp_log.h"
#include "nvs_flash.h"
#include "lwip/sockets.h"
#include "mbedtls/md.h"
#include "mbedtls/constant_time.h"
#include "wifi_local.h"
#ifdef ATLAS_RTSP_CLIENT
static bool send_all(int fd, const void *data, size_t size);
#include "rtsp.h"
#endif

static esp_netif_t *station;

static volatile bool report_ip;

static void network_event(void *arg, esp_event_base_t base, int32_t id, void *event) {
    if (base == IP_EVENT) {
        report_ip = true;
    } else {
        esp_wifi_connect();
    }
}

static void provision(void) {
    uint8_t input[96];
    puts("WIFI_CONFIG");
    int n = uart_read_bytes(UART_NUM_0, input, sizeof(input), pdMS_TO_TICKS(3500));
    if (n != sizeof(input) || !input[0] || !input[32])
        return;
    wifi_config_t cfg = {0};
    memcpy(cfg.sta.ssid, input, 32);
    memcpy(cfg.sta.password, input + 32, 64);
    cfg.sta.threshold.authmode = WIFI_AUTH_WPA2_PSK;
    esp_wifi_disconnect();
    if (esp_wifi_set_config(WIFI_IF_STA, &cfg) == ESP_OK)
        esp_wifi_connect();
    else
        puts("CONFIG_FAILED");
}

static int start_network(void) {
    ESP_ERROR_CHECK(nvs_flash_init());
    esp_log_level_set("wifi", ESP_LOG_ERROR);
    ESP_ERROR_CHECK(esp_netif_init());
    ESP_ERROR_CHECK(esp_event_loop_create_default());
    station = esp_netif_create_default_wifi_sta();
    wifi_init_config_t init = WIFI_INIT_CONFIG_DEFAULT();
    ESP_ERROR_CHECK(esp_wifi_init(&init));
    ESP_ERROR_CHECK(esp_event_handler_register(WIFI_EVENT, WIFI_EVENT_STA_DISCONNECTED, network_event, NULL));
    ESP_ERROR_CHECK(esp_event_handler_register(IP_EVENT, IP_EVENT_STA_GOT_IP, network_event, NULL));
    ESP_ERROR_CHECK(esp_wifi_set_mode(WIFI_MODE_STA));
    ESP_ERROR_CHECK(esp_wifi_start());
#ifdef ATLAS_RTSP_CLIENT
    ESP_ERROR_CHECK(esp_wifi_set_ps(WIFI_PS_NONE));
    if (xTaskCreate(rtsp_task, "rtsp", 8192, NULL, 5, NULL) != pdPASS)
        puts("RTSP task unavailable");
#endif
    wifi_config_t saved = {0};
    if (esp_wifi_get_config(WIFI_IF_STA, &saved) == ESP_OK && saved.sta.ssid[0])
        esp_wifi_connect();
    int fd = socket(AF_INET, SOCK_STREAM, IPPROTO_TCP);
    struct sockaddr_in addr = {.sin_family = AF_INET, .sin_port = htons(48150),
                               .sin_addr.s_addr = htonl(INADDR_ANY)};
    if (fd < 0 || bind(fd, (struct sockaddr *)&addr, sizeof(addr)) ||
        listen(fd, 1) || fcntl(fd, F_SETFL, O_NONBLOCK)) {
        if (fd >= 0)
            close(fd);
        puts("Network listener unavailable");
        return -1;
    }
    return fd;
}

static bool send_all(int fd, const void *data, size_t size) {
    const uint8_t *p = data;
    while (size) {
        int n = send(fd, p, size > 4096 ? 4096 : size, 0);
        if (n <= 0)
            return false;
        size -= n;
        p += n;
    }
    return true;
}

// Serial and Wi-Fi commands share one task and one recording buffer.
static void network_poll(int listener) {
    if (report_ip) {
        report_ip = false;
        esp_netif_ip_info_t ip;
        if (esp_netif_get_ip_info(station, &ip) == ESP_OK)
            printf("ATLAS_IP " IPSTR "\n", IP2STR(&ip.ip));
    }
    if (listener < 0)
        return;
    int fd = accept(listener, NULL, NULL);
    if (fd < 0)
        return;
    fcntl(fd, F_SETFL, 0);
    struct timeval timeout = {.tv_sec = 4};
    setsockopt(fd, SOL_SOCKET, SO_RCVTIMEO, &timeout, sizeof(timeout));
    setsockopt(fd, SOL_SOCKET, SO_SNDTIMEO, &timeout, sizeof(timeout));
    uint8_t challenge[17], request[33], expected[32];
    esp_fill_random(challenge, 16);
    if (!send_all(fd, challenge, 16) ||
        recv(fd, request, sizeof(request), MSG_WAITALL) != sizeof(request)) {
        close(fd);
        return;
    }
    char cmd = challenge[16] = request[0];
    if (!mbedtls_md_hmac(mbedtls_md_info_from_type(MBEDTLS_MD_SHA256),
                         (const uint8_t *)ATLAS_KEY, strlen(ATLAS_KEY),
                         challenge, sizeof(challenge), expected) &&
        !mbedtls_ct_memcmp(expected, request + 1, 32)) {
        if (cmd == '?') {
            bool ok = pcm && status() && (rx1 || rx2);
            send_all(fd, ok ? "READY\n" : "NO_MIC\n", ok ? 6 : 7);
        } else if (cmd == '+' || cmd == '-') {
            atomic_store(&live_filter, cmd == '+');
            send_all(fd, "OK\n", 3);
        } else if (cmd == 'r' || cmd == 'f') {
            record(cmd == 'f');
            if (count == SAMPLES && !errors) {
                char header[64];
                int n = snprintf(header, sizeof(header), "PCM %u %08x\n", (unsigned)count * 2,
                                 (unsigned)esp_crc32_le(0, (uint8_t *)pcm, count * 2));
                if (send_all(fd, header, n))
                    send_all(fd, pcm, count * 2);
            } else {
                send_all(fd, "CAPTURE_FAILED\n", 15);
            }
        }
    }
    close(fd);
}
