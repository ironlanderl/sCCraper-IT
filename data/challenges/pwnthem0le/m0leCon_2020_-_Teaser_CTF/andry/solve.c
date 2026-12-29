#include <stdio.h>
typedef int undefined8;
int c1(int param_3) { return (param_3 + 7) * 0x50 + 6; }
int c2(int param_3) { return param_3 * 0xc + 0xf; }
int c3(int param_3) { return param_3 * 4 + 0xf; }
int c4(int param_3) { return ((param_3 + 0x10) * 2 + 8) * 6; }
int c5(int param_3) { return (param_3 + 5) * 0x1518; }
int c6(int param_3) { return (param_3 + 6) * 8 + 0x19; }
int c7(int param_3) { return (param_3 + 2) * 7 + 6; }
int c8(int param_3) { return (param_3 + 10) * 6 + 0xe; }
int c9(int param_3) { return ((param_3 + 6) * 9 + 10) * 9; }
int c10(int param_3) { return (param_3 + 9) * 8 + 8; }
int c11(int param_3) { return param_3 * 0x310; }
int c12(int param_3) { return ((param_3 + 1) * 9 + 3) * 5 + 6; }
int c13(int param_3) { return param_3 * 0x240 + 0xd; }
int c14(int param_3) { return (param_3 * 0xfc + 6) * 4; }
int c15(int param_3) { return param_3 * 0xb64; }
int c16(int param_3) { return (param_3 + 7) * 0x1b0; }
int c17(int param_3) { return (param_3 + 4) * 0x32 + 3; }
int c18(int param_3) { return param_3 * 8 + 0x13; }
int c19(int param_3) { return (param_3 * 0x32 + 10) * 9 + 9; }
int c20(int param_3) { return (param_3 + 4) * 0x50 + 2; }
int c21(int param_3) { return (param_3 + 10) * 6 + 0x10; }
int c22(int param_3) { return (param_3 + 8) * 0xb4; }
int c23(int param_3) { return (param_3 + 2) * 0x14 + 9; }
int c24(int param_3) { return (param_3 + 0x14) * 10; }
int c25(int param_3) { return ((param_3 + 5) * 6 + 7) * 4; }
int c26(int param_3) { return (param_3 + 5) * 0xb4 + 2; }
int c27(int param_3) { return (param_3 * 9 + 7) * 0x15 + 9; }
int c28(int param_3) { return (param_3 + 0x24) * 8; }
int c29(int param_3) { return param_3 * 2 + 9; }
int c30(int param_3) { return ((param_3 + 2) * 0x10 + 7) * 5; }
int c31(int param_3) { return (param_3 * 5 + 6) * 7 + 9; }
int c32(int param_3) { return param_3 + 0x13; }

void early_breaker(int index) {
  for (int d = 0; d < 0xFF + 1; ++d) {
    switch (index) {
    case 1:
      if (c1(d) == 6326) {
        printf("%02x", d);
        return;
      }
      break;
    case 2:
      if (c2(d) == 2259) {
        printf("%02x", d);
        return;
      }
      break;
    case 3:
      if (c3(d) == 455) {
        printf("%02x", d);
        return;
      }
      break;
    case 4:
      if (c4(d) == 1848) {
        printf("%02x", d);
        return;
      }
      break;
    case 5:
      if (c5(d) == 275400) {
        printf("%02x", d);
        return;
      }
      break;
    case 6:
      if (c6(d) == 745) {
        printf("%02x", d);
        return;
      }
      break;
    case 7:
      if (c7(d) == 1714) {
        printf("%02x", d);
        return;
      }
      break;
    case 8:
      if (c8(d) == 1076) {
        printf("%02x", d);
        return;
      }
      break;
    case 9:
      if (c9(d) == 12645) {
        printf("%02x", d);
        return;
      }
      break;
    case 10:
      if (c10(d) == 2120) {
        printf("%02x", d);
        return;
      }
      break;
    case 11:
      if (c11(d) == 153664) {
        printf("%02x", d);
        return;
      }
      break;
    case 12:
      if (c12(d) == 10371) {
        printf("%02x", d);
        return;
      }
      break;
    case 13:
      if (c13(d) == 37453) {
        printf("%02x", d);
        return;
      }
      break;
    case 14:
      if (c14(d) == 203640) {
        printf("%02x", d);
        return;
      }
      break;
    case 15:
      if (c15(d) == 691092) {
        printf("%02x", d);
        return;
      }
      break;
    case 16:
      if (c16(d) == 36288) {
        printf("%02x", d);
        return;
      }
      break;
    case 17:
      if (c17(d) == 753) {
        printf("%02x", d);
        return;
      }
      break;
    case 18:
      if (c18(d) == 2011) {
        printf("%02x", d);
        return;
      }
      break;
    case 19:
      if (c19(d) == 59949) {
        printf("%02x", d);
        return;
      }
      break;
    case 20:
      if (c20(d) == 18082) {
        printf("%02x", d);
        return;
      }
      break;
    case 21:
      if (c21(d) == 538) {
        printf("%02x", d);
        return;
      }
      break;
    case 22:
      if (c22(d) == 12420) {
        printf("%02x", d);
        return;
      }
      break;
    case 23:
      if (c23(d) == 2529) {
        printf("%02x", d);
        return;
      }
      break;
    case 24:
      if (c24(d) == 1130) {
        printf("%02x", d);
        return;
      }
      break;
    case 25:
      if (c25(d) == 6076) {
        printf("%02x", d);
        return;
      }
      break;
    case 26:
      if (c26(d) == 11702) {
        printf("%02x", d);
        return;
      }
      break;
    case 27:
      if (c27(d) == 47217) {
        printf("%02x", d);
        return;
      }
      break;
    case 28:
      if (c28(d) == 1056) {
        printf("%02x", d);
        return;
      }
      break;
    case 29:
      if (c29(d) == 207) {
        printf("%02x", d);
        return;
      }
      break;
    case 30:
      if (c30(d) == 11315) {
        printf("%02x", d);
        return;
      }
      break;
    case 31:
      if (c31(d) == 2676) {
        printf("%02x", d);
        return;
      }
      break;
    case 32:
      if (c32(d) == 261) {
        printf("%02x", d);
        return;
      }
      break;
    }
  }
}

int main(int argc, char *argv[]) {
  for (int index = 1; index < 33; ++index) {
    early_breaker(index);
  }
  printf("\n");
}
