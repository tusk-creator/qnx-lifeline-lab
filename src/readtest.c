/* readtest — probe /dev/lifeline dari sisi client (diagnostik).
 * Membuka device, read sekali, dan mencetak apa yang dikembalikan
 * read() — membedakan "resmgr tidak membalas" vs "cat yang bermasalah".
 */
#include <stdio.h>
#include <fcntl.h>
#include <unistd.h>
#include <errno.h>
#include <string.h>

int main(void)
{
    int fd = open("/dev/lifeline", O_RDONLY);
    printf("READTEST open fd=%d errno=%d (%s)\n",
           fd, errno, strerror(errno));
    if (fd < 0)
        return 1;
    char buf[256];
    ssize_t n = read(fd, buf, sizeof(buf) - 1);
    ssize_t first_n = n;
    printf("READTEST read n=%zd errno=%d (%s)\n",
           n, (int)errno, strerror(errno));
    if (n > 0) {
        buf[n] = '\0';
        /* Print 3x: serial console drops/corrupts lines under TCG load. */
        printf("READTEST data=[%s]\n", buf);
        printf("READTEST data=[%s]\n", buf);
        printf("READTEST data=[%s]\n", buf);
        printf("READTEST RESULT n=%zd OK\n", n);
    } else {
        printf("READTEST RESULT n=%zd FAIL\n", n);
    }
    /* Read kedua: harus EOF (offset sudah di ujung). */
    n = read(fd, buf, sizeof(buf) - 1);
    printf("READTEST read2 n=%zd errno=%d (%s)\n",
           n, (int)errno, strerror(errno));
    close(fd);
    /* Exit code = bukti tahan-korupsi: 0 kalau read pertama dapat data. */
    return (n >= 0 && first_n > 0) ? 0 : 1;
}
