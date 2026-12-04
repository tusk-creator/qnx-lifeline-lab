/* lifeline_server — QNX Lifeline Lab (server side).
 *
 * Two QNX-native primitives in one small process:
 *  1. Message passing: name_attach("lifeline") + MsgReceive/MsgReply
 *     answers heartbeat requests from lifeline_client.
 *  2. Resource manager: /dev/lifeline served through the dispatch /
 *     resmgr framework; `cat /dev/lifeline` prints
 *     "beats=N uptime=Ss pid=P".
 *
 * The two halves run on separate threads sharing one small state struct
 * (beats_total + start time) behind a mutex. Kill this process (slay /
 * kill <pid>) and the client keeps running and reconnects when a new
 * server is started — that is the whole demo.
 */
#define _QNX_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>
#include <unistd.h>
#include <pthread.h>
#include <time.h>
#include <sys/dispatch.h>
#include <sys/iofunc.h>
#include <sys/msg.h>
#include <sys/resmgr.h>

#include "common.h"

static uint64_t now_ns(void)
{
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (uint64_t)ts.tv_sec * 1000000000ull + (uint64_t)ts.tv_nsec;
}

static uint64_t now_ms(void) { return now_ns() / 1000000ull; }

/* ---- shared state (heartbeat thread writes, resmgr thread reads) ---- */
static pthread_mutex_t state_lock = PTHREAD_MUTEX_INITIALIZER;
static uint32_t g_beats_total = 0;
static uint64_t g_start_ms = 0;

/* ---- heartbeat thread: name_attach + MsgReceive/MsgReply ---- */
static void *heartbeat_thread(void *arg)
{
    (void)arg;
    name_attach_t *attach = name_attach(NULL, LIFELINE_NAME, 0);
    if (attach == NULL) {
        printf("LIFELINE_SERVER ERROR name_attach: %s\n", strerror(errno));
        fflush(stdout);
        return NULL;
    }
    printf("LIFELINE_SERVER READY pid=%d t_ms=%llu\n",
           (int)getpid(), (unsigned long long)now_ms());
    fflush(stdout);

    for (;;) {
        hb_req_t req;
        int rcvid = MsgReceive(attach->chid, &req, sizeof(req), NULL);
        if (rcvid == -1) {
            if (errno == EINTR)
                continue;
            printf("LIFELINE_SERVER ERROR MsgReceive: %s\n", strerror(errno));
            fflush(stdout);
            continue;
        }
        if (rcvid == 0) {
            /* Pulse, not a heartbeat: ignore. */
            continue;
        }
        pthread_mutex_lock(&state_lock);
        g_beats_total++;
        uint32_t total = g_beats_total;
        pthread_mutex_unlock(&state_lock);

        hb_reply_t rep;
        rep.ack_seq = req.seq;
        rep.server_t_ns = now_ns();
        rep.beats_total = total;
        MsgReply(rcvid, 0, &rep, sizeof(rep));
        /* Print every 10th beat only: the serial console corrupts
           (16550 FIFO overruns under TCG) when server + client print
           a BEAT line every 500 ms on the same console. */
        if (total % 10 == 0) {
            printf("LIFELINE_SERVER BEAT seq=%u total=%u t_ms=%llu\n",
                   req.seq, total, (unsigned long long)now_ms());
            fflush(stdout);
        }
    }
    return NULL;
}

/* ---- resource manager: /dev/lifeline status read ---- */
static int lifeline_read(resmgr_context_t *ctp, io_read_t *msg,
                         RESMGR_OCB_T *ocb_arg)
{
    /* RESMGR_OCB_T defaults to void in QNX 8.0: the OCB is really an
       iofunc_ocb_t (the default OCB type used by iofunc_attr_init). */
    iofunc_ocb_t *ocb = (iofunc_ocb_t *)ocb_arg;
    char buf[128];
    uint32_t beats;
    uint64_t start_ms;

    pthread_mutex_lock(&state_lock);
    beats = g_beats_total;
    start_ms = g_start_ms;
    pthread_mutex_unlock(&state_lock);

    int total = snprintf(buf, sizeof(buf), "beats=%u uptime=%llus pid=%d\n",
                         beats,
                         (unsigned long long)((now_ms() - start_ms) / 1000),
                         (int)getpid());
    if (total < 0)
        total = 0;
    if (ocb->offset >= total) {
        /* EOF: reply with zero bytes. */
        return _RESMGR_NPARTS(0);
    }
    /* Reply eksplisit dengan MsgReply (bukan _RESMGR_PTR + _RESMGR_NPARTS:
       jalur iov mengembalikan 0 byte ke client pada QNX 8.0 di setup ini —
       penyebab pastinya belum teridentifikasi; jalur MsgReply ini
       terverifikasi lewat probe readtest: n=29, data "beats=...").
       PENTING: untuk _IO_READ, status reply = JUMLAH BYTE yang dibaca,
       bukan 0. MsgReply(rcvid, 0, buf, n) membuat read() mengembalikan 0
       meski n byte sudah disalin ke buffer client. */
    int off = (int)ocb->offset;
    int nbytes = total - off;
    if (nbytes > msg->i.nbytes)
        nbytes = msg->i.nbytes;
    ocb->offset += nbytes;
    MsgReply(ctp->rcvid, nbytes, buf + off, nbytes);
    return _RESMGR_NOREPLY;
}

int main(void)
{
    g_start_ms = now_ms();

    /* Start the heartbeat thread first so the name is registered early. */
    pthread_t hb;
    if (pthread_create(&hb, NULL, heartbeat_thread, NULL) != 0) {
        perror("pthread_create");
        return 1;
    }

    /* Resource manager on the main thread (dispatch loop). */
    dispatch_t *dpp = dispatch_create();
    if (dpp == NULL) {
        perror("dispatch_create");
        return 1;
    }

    resmgr_attr_t resmgr_attr;
    memset(&resmgr_attr, 0, sizeof(resmgr_attr));
    resmgr_attr.nparts_max = 1;
    resmgr_attr.msg_max_size = 2048;

    resmgr_connect_funcs_t connect_funcs;
    resmgr_io_funcs_t io_funcs;
    iofunc_attr_t attr;
    iofunc_func_init(_RESMGR_CONNECT_NFUNCS, &connect_funcs,
                     _RESMGR_IO_NFUNCS, &io_funcs);
    io_funcs.read = lifeline_read;
    iofunc_attr_init(&attr, S_IFCHR | 0444, 0, 0);

    if (resmgr_attach(dpp, &resmgr_attr, LIFELINE_PATH, _FTYPE_ANY, 0,
                      &connect_funcs, &io_funcs, &attr) == -1) {
        perror("resmgr_attach");
        return 1;
    }

    dispatch_context_t *ctp = dispatch_context_alloc(dpp);
    while (1) {
        if ((ctp = dispatch_block(ctp)) == NULL) {
            perror("dispatch_block");
            continue;
        }
        dispatch_handler(ctp);
    }
    return 0; /* never reached */
}
