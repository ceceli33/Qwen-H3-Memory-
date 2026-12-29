/* DKA1 v2, 4 bit. Bellekte yalnız başlık, bir satır, sorgu ve en iyi eş. */
#include <float.h>
#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

#if FLT_RADIX != 2 || FLT_MANT_DIG != 24 || FLT_MAX_EXP != 128
#error "IEEE-754 binary32 required"
#endif

static uint32_t le32(const uint8_t *p) {
    return (uint32_t)p[0] | ((uint32_t)p[1]<<8) |
           ((uint32_t)p[2]<<16) | ((uint32_t)p[3]<<24);
}
static float f32(const uint8_t *p) {
    uint32_t bits=le32(p);
    float val;
    memcpy(&val,&bits,sizeof bits);
    return val;
}
/* Aynı polinom ve bit sırası ile zlib.crc32. */
static uint32_t crc_step(uint32_t state,const uint8_t *data,unsigned n) {
    while(n--) {
        state^=*data++;
        for (unsigned i=0;i<8;++i)
            state=(state>>1) ^ ((state&1u) ? UINT32_C(0xedb88320) : 0u);
    }
    return state;
}
static int nibble(char c) {
    if ('0'<=c && c<='9') return c-'0';
    if ('a'<=c && c<='f') return c-'a'+10;
    if ('A'<=c && c<='F') return c-'A'+10;
    return -1;
}
static int parse(const char *hex,uint8_t *out,unsigned n) {
    if (strlen(hex)!=n*2) return 0;
    for(unsigned i=0;i<n;++i) {
        int a=nibble(hex[i*2]),b=nibble(hex[i*2+1]);
        if (a<0 || b<0) return 0;
        out[i]=(uint8_t)((a<<4)|b);
    }
    return 1;
}
static unsigned distance2(const uint8_t *a,const uint8_t *b,unsigned n) {
    unsigned sum=0;
    for(unsigned i=0;i<n;++i) {
        int high=(a[i]>>4)-(b[i]>>4),low=(a[i]&15)-(b[i]&15);
        sum+=(unsigned)(high*high+low*low);
    }
    return sum;
}
static int valid_zeros(const uint8_t *ptr,unsigned n) {
    while (n--) if (*ptr++!=0) return 0;
    return 1;
}
static int run(FILE *f,int audio,const uint8_t *query) {
    uint8_t head[64],row[32],mate[16]={0};
    if (fread(head,1,sizeof head,f)!=sizeof head ||
        memcmp(head,"DKA1",4) || head[4]!=2 || head[5]!=4 ||
        head[6]!=32 || head[7]!=0 || le32(head+16)!=500 ||
        le32(head+28)!=400 || le32(head+32)!=320 ||
        !valid_zeros(head+36,24)) return 2;
    uint32_t cap=le32(head+8),total=le32(head+12);
    float tv=f32(head+20),ta=f32(head+24);
    if (!cap || !(tv>=0 && tv<=1 && ta>=0 && ta<=1)) return 2;
    uint32_t crc=crc_step(UINT32_MAX,head,60),tick=0;
    unsigned best=7201,second=7201;
    /* Fiziksel sıra yeterlidir. Çakışan en iyi iki aday zaten reddedilir. */
    for(uint32_t i=0;i<cap;++i) {
        if (fread(row,1,sizeof row,f)!=sizeof row) return 2;
        crc=crc_step(crc,row,sizeof row);
        if(i>=total) {
            if (!valid_zeros(row,sizeof row)) return 2;
            continue;
        }
        if (row[0]<1 || row[0]>3) return 2;
        if (row[0]!=3) continue;
        unsigned d=distance2(query,row+(audio?16:4),audio?16:12);
        if (d<best) {
            second=best;
            best=d;
            tick=le32(row)>>8;
            memcpy(mate,row+(audio?4:16),audio?12:16);
        } else if (d<second) second=d;
    }
    if (fgetc(f)!=EOF || ferror(f) || (~crc)!=le32(head+60)) return 2;
    if (second==7201 || second==best ||
        !((float)((float)best/(float)second)<(audio?ta:tv))) {
        puts("RET");
        return 0;
    }
    printf("%" PRIu32 " ",tick);
    for(unsigned j=0;j<(audio?12u:16u);++j) printf("%02x",(unsigned)mate[j]);
    putchar('\n');
    return 0;
}
int main(int argc,char **argv) {
    uint8_t query[16];
    if (argc!=4 || (strcmp(argv[2],"audio") && strcmp(argv[2],"image")) ||
        !parse(argv[3],query,strcmp(argv[2],"audio")==0?16:12)) {
        fputs("Kullanim: oku DOSYA image|audio HEX\n",stderr);
        return 1;
    }
    if (sizeof(float)!=sizeof(uint32_t)) return 2;
    FILE *f=fopen(argv[1],"rb");
    if (!f) { fputs("Dosya acilamadi.\n",stderr); return 2; }
    int status=run(f,strcmp(argv[2],"audio")==0,query);
    if (fclose(f)!=0) status=2;
    if (status) fputs("Gecersiz DKA1 v2 4 bit veya okuma hatasi.\n",stderr);
    return status;
}
