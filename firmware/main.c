// STM32G030F6, reset clock HSI16. No runtime or initialized RAM.
#include <stdint.h>
#define REG(a) (*(volatile uint32_t *)(a))
#define MODE REG(0x50000000)
#define IDR REG(0x50000010)
#define BSRR REG(0x50000018)
#define TICK REG(0xe000e010)
enum { LED=0, EN=1, BUSY=4, CK=5, DC=6, DI=7, CS=11, RST=12 };
static void put(unsigned pin, int high) {
    BSRR = 1u << (pin + (high ? 0 : 16));
}
static void mode(unsigned pin, unsigned m) {
    MODE = (MODE & ~(3u << (2*pin))) | (m << (2*pin));
}
#define SPI_CR1 REG(0x40013000)
#define SPI_CR2 REG(0x40013004)
#define SPI_SR REG(0x40013008)
#define SPI_DR (*(volatile uint8_t*)0x4001300c)
#define IWDG_KR REG(0x40003000)
#define RCC_CSR REG(0x40021060)
#define USER_INPUT REG(0x50000810)
static void heartbeat(void) { IWDG_KR=0xaaaa; }
static void watchdog(void) {
    IWDG_KR=0xcccc;
    IWDG_KR=0x5555;
    REG(0x40003004)=4;       // LSI / 64, nominal 2 second timeout
    REG(0x40003008)=999;
    while (REG(0x4000300c)&3) {}
    heartbeat();
}
static void uart(const char *msg) {
    while (*msg) {
        while (!(REG(0x4000441c)&(1u<<7))) {}
        REG(0x40004428)=(uint8_t)*msg++;
    }
}
static void tick(unsigned period_ms, unsigned control) {
    TICK=0;
    REG(0xe000e014)=16000*period_ms-1;
    REG(0xe000e018)=0;
    TICK=control;
}
static void delay(unsigned ms) {
    (void)TICK;
    while (ms) if (TICK & (1u<<16)) {
        heartbeat();
        --ms;
    }
}
static int wait_ready(void) {
    delay(10);
    for (unsigned i=0; i<10000; i++) {
        if (IDR & (1u<<BUSY)) return 1;
        delay(1);
    }
    return 0;
}
// SPI1 master, 8-bit, MSB first, mode 0, TX-only, HSI16 / 16.
static void shift(uint8_t v) {
    while (!(SPI_SR & 2)) {}
    SPI_DR=v;
    while (!(SPI_SR & 2) || (SPI_SR & 128)) {}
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
    mode(CS,1); mode(DC,1); mode(CK,2); mode(DI,2); mode(RST,1);
    SPI_CR2=7u<<8;
    SPI_CR1=(3u<<14)|(3u<<8)|(1u<<6)|(3u<<3)|4;
    mode(BUSY,0);
    delay(10);
    put(RST,1);
    delay(20);
    if (!wait_ready()) return 0;
    cmd(0); data(0x1f); data(0x0d);
    for (int image=0; image<2; image++) {
        cmd(image ? 0x13 : 0x10);
        put(DC,1); put(CS,0);
        for (unsigned y=0; y<320; y++) {
            heartbeat();
            for (unsigned x=0; x<240; x+=8)
                shift(image ? pixels(x,y) : 255);
        }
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
static int update(void) {
    tick(1,5);
    uart("GDEY031T10 refresh\r\n");
    int ok=display();
    SPI_CR1=0;
    mode(CS,3); mode(DC,3); mode(DI,3); mode(CK,3);
    mode(RST,3); mode(BUSY,3);
    put(EN,0);
    uart(ok ? "BUSY cycle OK\r\n" : "BUSY timeout\r\n");
    return ok;
}
// SysTick is the only enabled interrupt. Wake every 25 ms in Sleep.
static void wake(void) { __asm volatile("nop"); }
void _start(void) {
    REG(0x40021034) |= 5;            // ports A and C
    REG(0x4002103c) |= 1u<<17;       // USART2
    REG(0x40021040) |= 1u<<12;       // SPI1
    (void)REG(0x40021040);
    put(EN,0); mode(EN,1);
    mode(LED,1); put(LED,1);
    int recovered=(RCC_CSR>>29)&1;
    RCC_CSR |= 1u<<23;
    watchdog();
    REG(0x5000080c)=(REG(0x5000080c)&0x3fffffff)|(1u<<30);
    REG(0x50000800)&=0x3fffffff;     // PC15 input, internal pull-up
    REG(0x50000020)=0x1100;          // PA2/3 AF1, PA5/7 AF0
    mode(2,2); mode(3,2);
    REG(0x4000440c)=139;
    REG(0x40004400)=13;              // UE, TE, RE
    tick(1,5);
    delay(250);
    int ok=0;
    if (recovered) uart("Watchdog reset, press USER\r\n");
    else ok=update();
    unsigned hold=0, elapsed=0, led=1, cooldown=120;
    tick(25,7);
    for (;;) {
        __asm volatile("wfi");
        heartbeat();
        if (++elapsed >= (ok?20u:5u)) {
            elapsed=0;
            led^=1;
            put(LED,led);
        }
        if (cooldown) --cooldown;
        if (USER_INPUT & (1u<<15)) hold=0;
        else if (hold<2 && ++hold==2 && !cooldown) {
            ok=update();
            cooldown=120;
            tick(25,7);
        }
    }
}
static void fault(void) { for (;;) {} } // let the independent watchdog reset
__attribute__((section(".vectors"),used))
const uintptr_t vectors[48] = {
    0x20002000,(uintptr_t)_start,[2 ... 14]=(uintptr_t)fault,
    (uintptr_t)wake,[16 ... 47]=(uintptr_t)fault
};
