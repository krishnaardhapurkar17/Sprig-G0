// STM32G030F6, reset clock HSI16. No runtime or initialized RAM.
#include <stdint.h>
#define REG(a) (*(volatile uint32_t *)(a))
#define MODE REG(0x50000000)
#define IDR REG(0x50000010)
#define BSRR REG(0x50000018)
#define TICK REG(0xe000e010)
enum { LED=0, EN=1, BUSY=4, RST=5, DC=6, CS=7, DI=11, CK=12 };
static void put(unsigned pin, int high) {
    BSRR = 1u << (pin + (high ? 0 : 16));
}
static void mode(unsigned pin, unsigned m) {
    MODE = (MODE & ~(3u << (2*pin))) | (m << (2*pin));
}
static void delay(unsigned ms) {
    (void)TICK;
    while (ms) if (TICK & (1u<<16)) --ms;
}
static int wait_ready(void) {
    delay(10);
    for (unsigned i=0; i<10000; i++) {
        if (IDR & (1u<<BUSY)) return 1;
        delay(1);
    }
    return 0;
}
static void shift(uint8_t v) {
    for (int b=7; b>=0; --b) {
        put(DI,v & (1u<<b));
        put(CK,1);
        __asm volatile("nop; nop; nop; nop");
        put(CK,0);
    }
}
static void send(int data, uint8_t v) {
    put(DC,data);
    put(CS,0);
    shift(v);
    put(CS,1);
}
static void cmd(uint8_t v) { send(0,v); }
static void data(uint8_t v) { send(1,v); }
#include "art.h"
static int display(void) {
    put(EN,1);
    delay(30);
    put(CS,1);
    mode(CS,1); mode(DC,1); mode(CK,1); mode(DI,1); mode(RST,1);
    mode(BUSY,0);
    delay(10);
    put(RST,1);
    delay(20);
    if (!wait_ready()) return 0;
    cmd(0); data(0x1f); data(0x0d);
    for (int image=0; image<2; image++) {
        cmd(image ? 0x13 : 0x10);
        put(DC,1); put(CS,0);
        for (unsigned y=0; y<320; y++)
            for (unsigned x=0; x<240; x+=8)
                shift(image ? pixels(x,y) : 255);
        put(CS,1);
    }
    cmd(0x50); data(0x97);
    cmd(4);
    if (!wait_ready()) return 0;
    cmd(0x12);
    // Require BUSY assertion so an absent panel cannot pass on a stuck high.
    unsigned i=0;
    while (IDR & (1u<<BUSY)) {
        if (++i>250) return 0;
        delay(1);
    }
    if (!wait_ready()) return 0;
    cmd(2);
    if (!wait_ready()) return 0;
    cmd(7); data(0xa5);
    delay(10);
    return 1;
}
void _start(void) {
    REG(0x40021034) |= 1;
    (void)REG(0x40021034);
    REG(0xe000e014)=15999;
    REG(0xe000e018)=0;
    TICK=5;
    mode(LED,1); mode(EN,1);
    put(LED,1);
    delay(250);
    int ok=display();
    mode(CS,3); mode(DC,3); mode(DI,3); mode(CK,3);
    mode(RST,3); mode(BUSY,3);
    put(EN,0);
    for (;;) {
        put(LED,0); delay(ok?500:125);
        put(LED,1); delay(ok?500:125);
    }
}
static void fault(void) { for (;;) {} }
__attribute__((section(".vectors"),used))
const uintptr_t vectors[48] = {0x20002000,(uintptr_t)_start,[2 ... 47]=(uintptr_t)fault};
