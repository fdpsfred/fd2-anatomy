/* Prints the command tail the program was started with, between brackets, and its length:
   quirks.py reads it to see how much of a long batch line reaches a program. */
#include <stdio.h>
#include <string.h>
#include <process.h>

int main(void)
{
    char tail[512];

    getcmd(tail);
    printf("%d [%s]\n", (int)strlen(tail), tail);
    return 0;
}
