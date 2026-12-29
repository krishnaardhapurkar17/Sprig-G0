// SPRIG, a pair of leaves and a checker bar. Black pixels are zero.
static int ink(int x,int y) {
    static const unsigned char letters[5][7]={
        {15,16,16,14,1,1,30},{30,17,17,30,16,16,16},
        {30,17,17,30,20,18,17},{31,4,4,4,4,4,31},{15,16,16,19,17,17,15}
    };
    if(x<8 || x>=232 || y<8 || y>=312) return 0;
    if(x<11 || x>=229 || y<11 || y>=309) return 1;
    if(y>=182 && y<224 && x>=33 && x<207) {
        for(int i=0;i<5;i++) {
            int u=x-33-36*i;
            if(u>=0 && u<30) return letters[i][(y-182)/6] & (16>>(u/6));
        }
    }
    if(y>=258 && y<282 && x>=40 && x<200) return ((x>>3)^(y>>3))&1;
    int u=x-120,v=y-112;
    if(u>=-3 && u<=3 && v>=-12 && v<36) return 1;
    if(u<0) { u=-u; v-=20; }
    return u>0 && u<58 && v<0 && (u+v)*(u+v)<u*(58-u) && (u+v>2 || u+v< -2);
}
static unsigned char pixels(unsigned x,unsigned y) {
    unsigned char out=0;
    for(int b=0;b<8;b++) out=(out<<1) | !ink(x+b,y);
    return out;
}
