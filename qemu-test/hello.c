#include <stdio.h>
#include <sys/utsname.h>

int main(void) {
    struct utsname u;
    printf("Hello, QNX!\n");
    if (uname(&u) == 0) {
        printf("sysname=%s release=%s version=%s machine=%s nodename=%s\n",
               u.sysname, u.release, u.version, u.machine, u.nodename);
    }
    return 0;
}
