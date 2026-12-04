/* lifeline_client — QNX Lifeline Lab (client side).
 *
 * Opens the server by name (name_open("lifeline")) and sends one
 * heartbeat every HEARTBEAT_MS via MsgSend. Every beat carries a
 * sequence number; a beat is NEVER skipped: if MsgSend fails because
 * the server is dead, the same seq is retried after reconnect, so
 * "lost" stays 0 by design and the delayed beat is counted instead.
 *
 * Machine-parseable log lines (prefix LIFELINE) for the host tool:
 *   LIFELINE READY t_ms=...
 *   LIFELINE BEAT seq=N rtt_ms=M t_ms=...
 *   LIFELINE DEAD last_seq=N t_ms=...
 *   LIFELINE RECONNECTED seq=N reconnect_ms=M delayed=D lost=0 t_ms=...
 *
 * All t_ms values are CLOCK_MONOTONIC milliseconds, so the host tool can
 * compute detection / restart / reconnect times from one clock.
 */
#define _QNX_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>
#include <unistd.h>
#include <time.h>
#include <sys/dispatch.h>
#include <sys/msg.h>

#include "common.h"

static uint64_t now_ns(void)
{
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (uint64_t)ts.tv_sec * 1000000000ull + (uint64_t)ts.tv_nsec;
}

static uint64_t now_ms(void) { return now_ns() / 1000000ull; }

static void sleep_ms(int ms)
{
    struct timespec ts;
    ts.tv_sec = ms / 1000;
    ts.tv_nsec = (long)(ms % 1000) * 1000000L;
    nanosleep(&ts, NULL);
}

int main(int argc, char *argv[])
{
    int interval_ms = HEARTBEAT_MS;
    if (argc > 1)
        interval_ms = atoi(argv[1]);
    if (interval_ms < 50)
        interval_ms = 50;

    int coid = -1;
    int ready = 0;              /* 1 after the first beat was ever acked */
    uint32_t next_seq = 1;
    uint32_t delayed = 0;       /* distinct beats delivered late */
    uint64_t dead_since_ms = 0; /* 0 = not currently dead */
    uint64_t seq_scheduled_ms = 0;

    for (;;) {
        if (coid == -1) {
            coid = name_open(LIFELINE_NAME, 0);
            if (coid == -1) {
                /* Server not there (yet / again). Retry quietly. */
                sleep_ms(RECONNECT_RETRY_MS);
                continue;
            }
        }

        if (seq_scheduled_ms == 0)
            seq_scheduled_ms = now_ms();

        hb_req_t req;
        req.seq = next_seq;
        req.t_ns = now_ns();
        hb_reply_t rep;
        int rc = MsgSend(coid, &req, sizeof(req), &rep, sizeof(rep));
        if (rc == -1) {
            /* Server died (or never answered). The beat is NOT lost:
               next_seq stays, it is retried after reconnect. */
            if (ready && dead_since_ms == 0) {
                dead_since_ms = now_ms();
                printf("LIFELINE DEAD last_seq=%u t_ms=%llu\n",
                       next_seq - 1,
                       (unsigned long long)dead_since_ms);
                fflush(stdout);
            }
            if (coid != -1) {
                ConnectDetach(coid);
                coid = -1;
            }
            sleep_ms(RECONNECT_RETRY_MS);
            continue;
        }

        uint64_t rtt_ms = (now_ns() - req.t_ns) / 1000000ull;
        uint64_t t = now_ms();
        if (dead_since_ms != 0) {
            /* This beat was scheduled before the death: it arrived late. */
            if (t - seq_scheduled_ms > (uint64_t)interval_ms)
                delayed++;
            printf("LIFELINE RECONNECTED seq=%u reconnect_ms=%llu "
                   "delayed=%u lost=0 t_ms=%llu\n",
                   next_seq,
                   (unsigned long long)(t - dead_since_ms),
                   delayed, (unsigned long long)t);
            fflush(stdout);
            dead_since_ms = 0;
        } else if (!ready) {
            ready = 1;
            printf("LIFELINE READY t_ms=%llu\n",
                   (unsigned long long)t);
            fflush(stdout);
        }
        printf("LIFELINE BEAT seq=%u rtt_ms=%llu t_ms=%llu\n",
               next_seq, (unsigned long long)rtt_ms,
               (unsigned long long)t);
        fflush(stdout);
        next_seq++;
        seq_scheduled_ms = 0;

        /* Wait until the next tick, measured from this beat's send time. */
        uint64_t elapsed_ms = (now_ns() - req.t_ns) / 1000000ull;
        if (elapsed_ms < (uint64_t)interval_ms)
            sleep_ms((int)((uint64_t)interval_ms - elapsed_ms));
    }
    return 0; /* never reached */
}
