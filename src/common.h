/* lifeline common protocol — shared by server and client.
 * Heartbeat travels over QNX native message passing (name_attach /
 * name_open + MsgSend/MsgReceive/MsgReply). The resource manager
 * /dev/lifeline (served by the same server process) exposes status
 * as plain text for `cat /dev/lifeline`.
 */
#ifndef LIFELINE_COMMON_H
#define LIFELINE_COMMON_H

#include <stdint.h>

#define LIFELINE_NAME       "lifeline"
#define LIFELINE_PATH       "/dev/lifeline"

/* Heartbeat period (ms) and reconnect retry period (ms). */
#define HEARTBEAT_MS        500
#define RECONNECT_RETRY_MS 100

/* Client -> server */
typedef struct {
    uint32_t seq;   /* heartbeat sequence number (1, 2, 3, ...). A beat is
                       never skipped: if it fails, the same seq is retried
                       after reconnect, so "lost" stays 0 by design. */
    uint64_t t_ns;  /* CLOCK_MONOTONIC ns when the beat was sent */
} hb_req_t;

/* Server -> client */
typedef struct {
    uint32_t ack_seq;      /* echoes req.seq */
    uint64_t server_t_ns;  /* server CLOCK_MONOTONIC ns at reply */
    uint32_t beats_total;  /* beats served so far by this server run */
} hb_reply_t;

#endif /* LIFELINE_COMMON_H */
