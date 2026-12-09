#include "ac5mod.h"
#include <stddef.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#define SIF_CALL_RPC 0x00331C88u
#define NUSOUND_SID 0x000695DDu
#define CD_COMMAND_OFFSET 16
#define MAX_TABLE_ENTRIES 65536u
#define MAX_LOGS 100

#define RADIO_EE "cd:\\BIN\\RADIOEE.PAC"
#define RADIO_JE "cd:\\BIN\\RADIOJE.PAC"
#define TABLE_EE "cd:\\BIN\\RADIOEE.TBL"
#define TABLE_JE "cd:\\BIN\\RADIOJE.TBL"

static const ac5_api *g_api;
static uint32_t *g_ee;
static uint32_t *g_je;
static uint32_t g_count;
static int g_ready;
static unsigned g_logs;
static char g_filename[253];

static int load_tables(void)
{
    int64_t es = g_api->file_size(TABLE_EE);
    int64_t js = g_api->file_size(TABLE_JE);
    int64_t pac = g_api->file_size(RADIO_JE);
    uint32_t ec = 0, jc = 0;

    if (es < 4 || js != es || pac < 4 ||
        g_api->file_read(TABLE_EE, 0, &ec, 4) != 4 ||
        g_api->file_read(TABLE_JE, 0, &jc, 4) != 4 ||
        !ec || ec != jc || ec > MAX_TABLE_ENTRIES ||
        es != 4 + (int64_t)ec * 4) {
        g_api->log("Alternate English Dub: required assets unavailable");
        return 0;
    }

    size_t bytes = (size_t)ec * 4;
    g_ee = malloc(bytes);
    g_je = malloc(bytes);

    if (!g_ee || !g_je ||
        g_api->file_read(TABLE_EE, 4, g_ee, (uint32_t)bytes) != (int64_t)bytes ||
        g_api->file_read(TABLE_JE, 4, g_je, (uint32_t)bytes) != (int64_t)bytes) {
        free(g_ee);
        free(g_je);
        g_ee = g_je = NULL;
        return 0;
    }

    g_count = ec;
    g_ready = 1;
    g_api->log("Alternate English Dub: loaded %u offset pairs", ec);
    return 1;
}

static int translate(uint32_t ee, uint32_t *je)
{
    for (uint32_t i = 0; i < g_count; i++) {
        if (g_ee[i] == ee) {
            *je = g_je[i];
            return 1;
        }
    }
    return 0;
}

static int valid_je_header(uint32_t offset)
{
    char header[4];
    int64_t size = g_api->file_size(RADIO_JE);

    if (size < 4 || (uint64_t)offset > (uint64_t)size - 4)
        return 0;

    return g_api->file_read(RADIO_JE, offset, header, 4) == 4 &&
           memcmp(header, "NPSF", 4) == 0;
}

static int on_rpc(ac5_ctx *ctx, void *user)
{
    (void)user;

    uint32_t cd = g_api->arg(ctx, 0);
    uint32_t fno = g_api->arg(ctx, 1);
    uint32_t send = g_api->arg(ctx, 3);
    uint32_t ssize = g_api->arg(ctx, 4);

    if (!g_ready || !cd || !send || fno != 1 ||
        ssize > 4096 || ssize < 64)
        return 0;

    if (g_api->read32(cd + CD_COMMAND_OFFSET) != NUSOUND_SID)
        return 0;

    for (uint32_t off = 0; off + 64 <= ssize; off += 64) {
        uint32_t cmd = g_api->read32(send + off);

        if (!cmd && off)
            break;

        if (cmd == 9) {
            if (off + 256 > ssize)
                break;

            memset(g_filename, 0, sizeof(g_filename));
            g_api->read_bytes(g_filename, send + off + 4, 252);
            g_filename[252] = 0;

            if (strcmp(g_filename, RADIO_EE) == 0) {
                g_api->write_bytes(
                    send + off + 4,
                    RADIO_JE,
                    (uint32_t)sizeof(RADIO_JE)
                );

                if (g_logs < MAX_LOGS)
                    g_api->log(
                        "Alternate English Dub: redirected RADIOEE.PAC to RADIOJE.PAC"
                    );
            }

            off += 192;
            continue;
        }

        if (cmd == 7 && strcmp(g_filename, RADIO_EE) == 0) {
            uint32_t ee = g_api->read32(send + off + 28);
            uint32_t je;

            if (!translate(ee, &je) || !valid_je_header(je)) {
                if (g_logs++ < MAX_LOGS)
                    g_api->log(
                        "Alternate English Dub: ERROR unmatched or invalid JE offset for EE=%08X",
                        ee
                    );
                g_api->write32(send + off, 0);
                continue;
            }

            /*
             * Change the archive filename and offset together.
             * The command 9 packet is normally separate, so the
             * filename must be redirected when it is submitted.
             */
            g_api->write32(send + off + 28, je);

            if (g_logs++ < MAX_LOGS)
                g_api->log(
                    "Alternate English Dub: translated EE=%08X JE=%08X",
                    ee, je
                );
        }
    }

    return 0;
}

int ac5_mod_main(const ac5_api *api)
{
    if (!api || api->abi_version < AC5_ABI_VERSION)
        return 1;

    g_api = api;

    api->log("Alternate English Dub Restoration v0.3.0 initializing");

    if (!load_tables())
        return 1;

    int handle = api->hook_before(
        SIF_CALL_RPC, on_rpc, NULL, api->priority
    );

    if (handle < 0)
        return 1;

    api->log("Alternate English Dub: RPC hook registered");
    return 0;
}
