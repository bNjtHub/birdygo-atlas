#include "driver/uart.h"
#include "notch.h"
#include "soc/usb_dwc_struct.h"
#include "esp_crc.h"
#include "esp_heap_caps.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "freertos/semphr.h"
#include <stdatomic.h>
#include "usb/uac2_host.h"
#include "usb/uac_host.h"
#include "usb/usb_host.h"
#include <stdio.h>
#include <string.h>

#define RATE 48000
#define SAMPLES (15 * RATE)
static int16_t *pcm;
static size_t count;
static volatile uint32_t rx1, rx2;
static volatile unsigned errors;
static uint8_t block[3072];

static void daemon_task(void *arg) {
    for (;;) {
        uint32_t flags;
        ESP_ERROR_CHECK(usb_host_lib_handle_events(portMAX_DELAY, &flags));
    }
}

static void probe1(uint8_t addr, uint8_t iface, uac_host_driver_event_t event, void *arg) {
    if (event == UAC_HOST_DRIVER_EVENT_RX_CONNECTED)
        rx1 = (addr << 8) | iface;
}

static void probe2(uint8_t addr, uint8_t iface, uac2_host_driver_event_t event, void *arg) {
    if (event == UAC2_HOST_DRIVER_EVENT_RX_CONNECTED)
        rx2 = (addr << 8) | iface;
}

static void event1(uac_host_device_handle_t dev, uac_host_device_event_t event, void *arg) {
    if (event != UAC_HOST_DEVICE_EVENT_RX_DONE)
        errors++;
}

static void event2(uac2_host_device_handle_t dev, uac2_host_device_event_t event, void *arg) {
    if (event != UAC2_HOST_DEVICE_EVENT_RX_DONE)
        errors++;
}

static void usb_event(const usb_host_client_event_msg_t *msg, void *arg) {
    if (msg->event == USB_HOST_CLIENT_EVENT_DEV_GONE) {
        rx1 = rx2 = 0;
    }
}

static usb_host_client_handle_t inspector;

static bool status(void) {
    uint8_t address = 0;
    int n = 0;
    usb_host_device_addr_list_fill(1, &address, &n);
    printf("ATLAS S3 PSRAM=%u USB=%d UAC1=%lu UAC2=%lu\n",
           (unsigned)heap_caps_get_total_size(MALLOC_CAP_SPIRAM), n, (unsigned long)rx1,
           (unsigned long)rx2);
    // The host power request does not measure voltage on the USB-C connector.
    const usb_dwc_hprt_reg_t port = USB_DWC.hprt_reg;
    printf("PORT attach=%u enabled=%u lines=%u power_request=%u overcurrent=%u\n",
           (unsigned)port.prtconnsts, (unsigned)port.prtena, (unsigned)port.prtlnsts,
           (unsigned)port.prtpwr, (unsigned)port.prtovrcurract);
    if (!n)
        return false;
    usb_device_handle_t device;
    if (usb_host_device_open(inspector, address, &device) != ESP_OK)
        return false;
    const usb_device_desc_t *d;
    bool ok = false;
    if (usb_host_get_device_descriptor(device, &d) == ESP_OK) {
        printf("DEVICE %04x:%04x\n", d->idVendor, d->idProduct);
        ok = d->idVendor == 0x3302 && d->idProduct == 0x336a;
    }
    const usb_config_desc_t *cfg;
    if (usb_host_get_active_config_descriptor(device, &cfg) == ESP_OK) {
        const uint8_t *p = (const uint8_t *)cfg;
        for (int i = 0; i + 2 <= cfg->wTotalLength && p[i] >= 2 && i + p[i] <= cfg->wTotalLength;
             i += p[i]) {
            if (p[i + 1] == 4 && p[i] >= 9)
                printf("IF %d alt=%d class=%d/%d protocol=%02x\n", p[i + 2], p[i + 3], p[i + 5],
                       p[i + 6], p[i + 7]);
        }
    }
    usb_host_device_close(inspector, device);
    return ok;
}

static SemaphoreHandle_t microphone;
enum tap_mode { IDLE, RAW, FILTERED, COMPLETE };
static atomic_int tap;
static atomic_bool live_filter = true;
typedef bool (*audio_sink)(int16_t sample);

static void capture_audio(bool filtered, audio_sink live) {
    notch_state notch = {0};
    errors = 0;
    if (!pcm || !status() || (!rx1 && !rx2)) {
        puts("NO_MIC");
        return;
    }
    bool v2 = rx2 != 0;
    uint32_t port = v2 ? rx2 : rx1;
    uac_host_device_handle_t a = NULL;
    uac2_host_device_handle_t b = NULL;
    uac_host_device_config_t c1 = {.addr = port >> 8,
                                   .iface_num = port & 255,
                                   .buffer_size = 24576,
                                   .buffer_threshold = 4096,
                                   .callback = event1};
    uac2_host_device_config_t c2 = {.addr = port >> 8,
                                    .iface_num = port & 255,
                                    .buffer_size = 24576,
                                    .buffer_threshold = 4096,
                                    .callback = event2};
    esp_err_t err = v2 ? uac2_host_device_open(&c2, &b) : uac_host_device_open(&c1, &a);
    if (err) {
        printf("OPEN %s\n", esp_err_to_name(err));
        return;
    }
    int stride = 0, slot = 0;
    for (int i = 1; i <= 8 && !stride; i++) {
        uac_host_dev_alt_param_t f1 = {0};
        uac2_host_dev_alt_param_t f2 = {0};
        err = v2 ? uac2_host_get_device_alt_param(b, i, &f2)
                 : uac_host_get_device_alt_param(a, i, &f1);
        if (err)
            continue;
        int ch = v2 ? f2.channels : f1.channels, bits = v2 ? f2.bit_resolution : f1.bit_resolution;
        slot = v2 ? f2.sub_slot_size : f1.subframe_size;
        printf("ALT %d channels=%d bits=%d slot=%d\n", i, ch, bits, slot);
        if (ch < 1 || ch > 2 || slot < 2 || slot > 4 || bits < 16)
            continue;
        uac_host_stream_config_t s1 = {.channels = ch, .bit_resolution = bits, .sample_freq = RATE};
        uac2_host_stream_config_t s2 = {
            .channels = ch, .bit_resolution = bits, .sample_freq = RATE};
        err = v2 ? uac2_host_device_start(b, &s2) : uac_host_device_start(a, &s1);
        if (!err)
            stride = slot * ch;
        else
            printf("START %s\n", esp_err_to_name(err));
    }
    if (stride) {
        puts(live ? "RTSP streaming" : "RECORDING 15s");
        int64_t deadline = esp_timer_get_time() + 18000000;
        bool connected = true;
        while (connected && !errors && (live || (count < SAMPLES && esp_timer_get_time() < deadline))) {
            uint32_t got = 0;
            err = v2 ? uac2_host_device_read(b, block, sizeof(block), &got, 500)
                     : uac_host_device_read(a, block, sizeof(block), &got, 500);
            if (err || !got || got % stride) {
                printf("READ %s bytes=%u\n", esp_err_to_name(err), (unsigned)got);
                break;
            }
            // USB PCM is little-endian. Keep the high 16 bits of channel one.
            for (int i = slot - 2; i + 1 < got && (live || count < SAMPLES); i += stride) {
                int16_t sample = (int16_t)(block[i] | (block[i + 1] << 8));
                if (!live) {
                    pcm[count++] = filtered ? notch50(&notch, sample) : sample;
                    continue;
                }
                int16_t clean = notch50(&notch, sample);
                int mode = atomic_load(&tap);
                if (mode == RAW || mode == FILTERED) {
                    pcm[count++] = mode == RAW ? sample : clean;
                    if (count == SAMPLES)
                        atomic_store(&tap, COMPLETE);
                }
                if (!live(atomic_load(&live_filter) ? clean : sample)) {
                    connected = false;
                    break;
                }
            }
        }
        if (v2)
            uac2_host_device_stop(b);
        else
            uac_host_device_stop(a);
    }
    if (v2)
        uac2_host_device_close(b);
    else
        uac_host_device_close(a);
}

static void record(bool filtered) {
    count = 0;
    if (xSemaphoreTake(microphone, 0)) {
        capture_audio(filtered, NULL);
        xSemaphoreGive(microphone);
    } else {
        // Tap the active USB session without opening the device a second time.
        atomic_store(&tap, filtered ? FILTERED : RAW);
        while (atomic_load(&tap) != COMPLETE) {
            if (xSemaphoreTake(microphone, pdMS_TO_TICKS(40))) {
                xSemaphoreGive(microphone);
                break;
            }
        }
        atomic_store(&tap, IDLE);
    }
    printf("DONE samples=%u errors=%u\n", (unsigned)count, errors);
}

#if __has_include("wifi_local.h")
#include "network.h"
#else
static int start_network(void) { return -1; }
static void network_poll(int listener) {}
#endif

void app_main(void) {
    setvbuf(stdout, NULL, _IONBF, 0);
    pcm = heap_caps_malloc(2 * SAMPLES, MALLOC_CAP_SPIRAM);
    ESP_ERROR_CHECK(uart_driver_install(UART_NUM_0, 1024, 0, 0, NULL, 0));
    ESP_ERROR_CHECK(uart_set_baudrate(UART_NUM_0, 921600));
    usb_host_config_t config = {.intr_flags = ESP_INTR_FLAG_LEVEL1,
                                .fifo_settings_custom = {.nptx_fifo_lines = 24,
                                                         .ptx_fifo_lines = 32,
                                                         .rx_fifo_lines = 144}};
    ESP_ERROR_CHECK(usb_host_install(&config));
    xTaskCreatePinnedToCore(daemon_task, "host", 4096, NULL, 21, NULL, 0);
    usb_host_client_config_t observer = {.max_num_event_msg = 8,
                                         .async = {.client_event_callback = usb_event}};
    ESP_ERROR_CHECK(usb_host_client_register(&observer, &inspector));
    uac_host_driver_config_t d1 = {.create_background_task = true,
                                   .task_priority = 18,
                                   .stack_size = 6144,
                                   .core_id = 0,
                                   .callback = probe1};
    uac2_host_driver_config_t d2 = {.create_background_task = true,
                                    .task_priority = 19,
                                    .stack_size = 6144,
                                    .core_id = 0,
                                    .callback = probe2};
    ESP_ERROR_CHECK(uac_host_install(&d1));
    ESP_ERROR_CHECK(uac2_host_install(&d2));
    microphone = xSemaphoreCreateMutex();
    ESP_ERROR_CHECK(microphone ? ESP_OK : ESP_ERR_NO_MEM);
    int listener = start_network();
    puts("ATLAS READY");
    for (;;) {
        usb_host_client_handle_events(inspector, 0);
        network_poll(listener);
        uint8_t c;
        if (uart_read_bytes(UART_NUM_0, &c, 1, pdMS_TO_TICKS(50)) != 1)
            continue;
#if __has_include("wifi_local.h")
        if (c == 'w')
            provision();
        if (c == '?') {
            esp_netif_ip_info_t ip;
            if (esp_netif_get_ip_info(station, &ip) == ESP_OK)
                printf("ATLAS_IP " IPSTR "\n", IP2STR(&ip.ip));
        }
#endif
        if (c == '?')
            status();
        if (c == 'r' || c == 'f')
            record(c == 'f');
        if (c == 'd' && count == SAMPLES) {
            printf("PCM %u %08x\n", (unsigned)count * 2,
                   (unsigned)esp_crc32_le(0, (uint8_t *)pcm, count * 2));
            uart_write_bytes(UART_NUM_0, pcm, count * 2);
        }
    }
}
