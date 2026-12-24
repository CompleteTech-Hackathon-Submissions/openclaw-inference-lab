"""One static PTX module. One thread per digit; only the inner score differs."""

PTX = b""".version 7.0
.target sm_80
.address_size 64

.visible .entry dense(.param .u64 x, .param .u64 w, .param .u64 y,
                      .param .u32 rows, .param .u32 stamp) {
    .reg .u64 %in, %wt, %out, %bits, %center, %a, %b;
    .reg .u32 %i, %n, %k, %j, %label, %tag;
    .reg .s32 %score, %best, %term;
    .reg .pred %p;
    mov.u32 %i, %ctaid.x;
    mov.u32 %n, %ntid.x;
    mov.u32 %j, %tid.x;
    mad.lo.u32 %i, %i, %n, %j;
    ld.param.u32 %n, [rows];
    setp.ge.u32 %p, %i, %n;
    @%p ret;
    ld.param.u64 %in, [x];
    ld.param.u64 %wt, [w];
    ld.param.u64 %out, [y];
    mad.wide.u32 %in, %i, 8, %in;
    mad.wide.u32 %out, %i, 48, %out;
    ld.global.u64 %bits, [%in];
    mov.u32 %label, 0;
    mov.s32 %best, -36;
    mov.u32 %k, 0;
D_class:
    ld.global.u64 %center, [%wt];
    mov.s32 %score, 0;
    mov.u32 %j, 0;
D_cell:
    shr.u64 %a, %bits, %j;
    shr.u64 %b, %center, %j;
    and.b64 %a, %a, 1;
    and.b64 %b, %b, 1;
    setp.eq.u64 %p, %a, %b;
    selp.s32 %term, 1, -1, %p;
    add.s32 %score, %score, %term;
    add.u32 %j, %j, 1;
    setp.lt.u32 %p, %j, 35;
    @%p bra D_cell;
    st.global.s32 [%out], %score;
    setp.gt.s32 %p, %score, %best;
    selp.u32 %label, %k, %label, %p;
    max.s32 %best, %best, %score;
    add.u64 %out, %out, 4;
    add.u64 %wt, %wt, 8;
    add.u32 %k, %k, 1;
    setp.lt.u32 %p, %k, 10;
    @%p bra D_class;
    ld.param.u32 %tag, [stamp];
    add.u32 %tag, %tag, %i;
    st.global.u32 [%out], %label;
    st.global.u32 [%out+4], %tag;
    ret;
}

.visible .entry packed(.param .u64 x, .param .u64 w, .param .u64 y,
                       .param .u32 rows, .param .u32 stamp) {
    .reg .u64 %in, %wt, %out, %bits, %center, %diff;
    .reg .u32 %i, %n, %k, %j, %label, %tag;
    .reg .s32 %score, %best;
    .reg .pred %p;
    mov.u32 %i, %ctaid.x;
    mov.u32 %n, %ntid.x;
    mov.u32 %j, %tid.x;
    mad.lo.u32 %i, %i, %n, %j;
    ld.param.u32 %n, [rows];
    setp.ge.u32 %p, %i, %n;
    @%p ret;
    ld.param.u64 %in, [x];
    ld.param.u64 %wt, [w];
    ld.param.u64 %out, [y];
    mad.wide.u32 %in, %i, 8, %in;
    mad.wide.u32 %out, %i, 48, %out;
    ld.global.u64 %bits, [%in];
    mov.u32 %label, 0;
    mov.s32 %best, -36;
    mov.u32 %k, 0;
P_class:
    ld.global.u64 %center, [%wt];
    xor.b64 %diff, %bits, %center;
    popc.b64 %j, %diff;
    mad.lo.s32 %score, %j, -2, 35;
    st.global.s32 [%out], %score;
    setp.gt.s32 %p, %score, %best;
    selp.u32 %label, %k, %label, %p;
    max.s32 %best, %best, %score;
    add.u64 %out, %out, 4;
    add.u64 %wt, %wt, 8;
    add.u32 %k, %k, 1;
    setp.lt.u32 %p, %k, 10;
    @%p bra P_class;
    ld.param.u32 %tag, [stamp];
    add.u32 %tag, %tag, %i;
    st.global.u32 [%out], %label;
    st.global.u32 [%out+4], %tag;
    ret;
}
"""
