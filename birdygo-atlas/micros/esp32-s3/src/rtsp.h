#pragma once

#include <stdlib.h>
#include <strings.h>

// One trusted receiver. RTP and RTCP share the RTSP TCP connection.
static struct {
    int fd;
    uint32_t timestamp, ssrc;
    uint16_t seq, used;
    uint8_t packet[16 + 480 * 2];
    char input[2048];
    size_t pending;
    bool setup, playing;
} stream;

static bool reply(int cseq, const char *status_line, const char *headers) {
    char response[768];
    int n = snprintf(response, sizeof(response), "RTSP/1.0 %s\r\nCSeq: %d\r\n%s\r\n",
                     status_line, cseq, headers);
    return n > 0 && n < sizeof(response) && send_all(stream.fd, response, n);
}

static bool request(char *line) {
    char method[24], url[256];
    if (sscanf(line, "%23s %255s RTSP/1.0", method, url) != 2)
        return false;
    int seq = -1;
    char *transport = NULL;
    char *next = strstr(line, "\r\n");
    while (next && next[2]) {
        line = next + 2;
        next = strstr(line, "\r\n");
        if (!strncasecmp(line, "CSeq:", 5))
            seq = atoi(line + 5);
        if (!strncasecmp(line, "Transport:", 10))
            transport = line + 10;
        if (!strncasecmp(line, "Content-Length:", 15) && atoi(line + 15))
            return false;
    }
    if (seq < 0)
        return false;
    if (!strcmp(method, "OPTIONS"))
        return reply(seq, "200 OK", "Public: OPTIONS, DESCRIBE, SETUP, PLAY, GET_PARAMETER, TEARDOWN\r\n");
    char headers[256];
    snprintf(headers, sizeof(headers), "Session: %08lx;timeout=60\r\n", (unsigned long)stream.ssrc);
    if (!strcmp(method, "GET_PARAMETER"))
        return reply(seq, "200 OK", headers);
    if (!strcmp(method, "TEARDOWN")) {
        reply(seq, "200 OK", headers);
        return false;
    }
    const char *path = strstr(url, "://");
    path = path ? strchr(path + 3, '/') : url;
    if (!path || (strcmp(path, "/stream") && strcmp(path, "/stream/") &&
                  strcmp(path, "/stream/trackID=0") && strcmp(path, "/trackID=0")))
        return reply(seq, "404 Not Found", "");
    if (!strcmp(method, "DESCRIBE")) {
        static const char sdp[] =
            "v=0\r\no=- 1 1 IN IP4 0.0.0.0\r\ns=BirdyGo Station Audio\r\n"
            "c=IN IP4 0.0.0.0\r\nt=0 0\r\na=control:*\r\nm=audio 0 RTP/AVP 96\r\n"
            "a=rtpmap:96 L16/48000/1\r\na=control:trackID=0\r\n";
        snprintf(headers, sizeof(headers), "Content-Type: application/sdp\r\nContent-Length: %u\r\n",
                 (unsigned)strlen(sdp));
        return reply(seq, "200 OK", headers) && send_all(stream.fd, sdp, strlen(sdp));
    }
    if (!strcmp(method, "SETUP")) {
        if (!transport || !strstr(transport, "RTP/AVP/TCP"))
            return reply(seq, "461 Unsupported Transport", "");
        strcat(headers, "Transport: RTP/AVP/TCP;unicast;interleaved=0-1\r\n");
        stream.setup = true;
        return reply(seq, "200 OK", headers);
    }
    if (!strcmp(method, "PLAY") && stream.setup) {
        stream.playing = true;
        return reply(seq, "200 OK", headers);
    }
    return reply(seq, "455 Method Not Valid in This State", "");
}

static bool control(void) {
    char *buf = stream.input;
    int n = recv(stream.fd, buf + stream.pending, sizeof(stream.input) - stream.pending - 1,
                 stream.playing ? MSG_DONTWAIT : 0);
    if (n < 0)
        return stream.playing && (errno == EAGAIN || errno == EWOULDBLOCK);
    if (!n)
        return false;
    stream.pending += n;
    buf[stream.pending] = 0;
    while (stream.pending) {
        size_t length;
        if (*buf == '$') {
            if (stream.pending < 4)
                break;
            length = 4 + ((uint8_t)buf[2] << 8) + (uint8_t)buf[3];
            if (length > stream.pending)
                break;
        } else {
            char *end = strstr(buf, "\r\n\r\n");
            if (!end)
                break;
            length = end - buf + 4;
            end[2] = 0;
            if (!request(buf))
                return false;
        }
        stream.pending -= length;
        memmove(buf, buf + length, stream.pending + 1);
    }
    return stream.pending < sizeof(stream.input) - 1;
}

static bool push_sample(int16_t sample) {
    uint8_t *p = stream.packet;
    p[16 + stream.used++] = (uint16_t)sample >> 8;
    p[16 + stream.used++] = (uint8_t)sample;
    if (stream.used < sizeof(stream.packet) - 16)
        return true;
    stream.used = 0;
    p[0] = '$';
    p[1] = 0;
    uint16_t size = htons(sizeof(stream.packet) - 4);
    memcpy(p + 2, &size, 2);
    p[4] = 0x80;
    p[5] = 96;
    uint16_t seq = htons(stream.seq++);
    uint32_t timestamp = htonl(stream.timestamp), ssrc = htonl(stream.ssrc);
    memcpy(p + 6, &seq, 2);
    memcpy(p + 8, &timestamp, 4);
    memcpy(p + 12, &ssrc, 4);
    stream.timestamp += 480;
    return send_all(stream.fd, p, sizeof(stream.packet)) && control();
}

static void rtsp_task(void *arg) {
    int server = socket(AF_INET, SOCK_STREAM, IPPROTO_TCP);
    struct sockaddr_in addr = {.sin_family = AF_INET, .sin_port = htons(8554),
                               .sin_addr.s_addr = htonl(INADDR_ANY)};
    if (server < 0 || bind(server, (struct sockaddr *)&addr, sizeof(addr)) || listen(server, 1)) {
        if (server >= 0)
            close(server);
        puts("RTSP listener unavailable");
        vTaskDelete(NULL);
        return;
    }
    for (;;) {
        struct sockaddr_in peer;
        socklen_t len = sizeof(peer);
        int fd = accept(server, (struct sockaddr *)&peer, &len);
        if (fd < 0) {
            vTaskDelay(pdMS_TO_TICKS(500));
            continue;
        }
        if (peer.sin_addr.s_addr == inet_addr(ATLAS_RTSP_CLIENT)) {
            memset(&stream, 0, sizeof(stream));
            stream.fd = fd;
            stream.ssrc = esp_random();
            stream.seq = esp_random();
            stream.timestamp = esp_random();
            struct timeval timeout = {.tv_sec = 5};
            setsockopt(fd, SOL_SOCKET, SO_RCVTIMEO, &timeout, sizeof(timeout));
            setsockopt(fd, SOL_SOCKET, SO_SNDTIMEO, &timeout, sizeof(timeout));
            while (!stream.playing && control()) {}
            if (stream.playing && xSemaphoreTake(microphone, pdMS_TO_TICKS(20000))) {
                capture_audio(true, push_sample);
                xSemaphoreGive(microphone);
            }
        }
        close(fd);
    }
}
