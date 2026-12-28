# ---------- cadeado: IsLocked() sempre responde "livre"
.org 0x930600
 jr ra
 move v0,zero
# ---------- hash(a0=texto, v0=inicio) -> v0  (16 bits, sem maiusculas, ignora a pasta)
hash:
 lbu t0,0(a0)
 beqz t0,hash_fim
 addiu a0,a0,1
 addiu t1,t0,-0x5c
 bnez t1,hash_1
 addiu t1,t0,-0x41
 b hash
 move v0,zero
hash_1:
 sltiu t1,t1,26
 sll t1,t1,5
 addu t0,t0,t1
 li t1,24501
 multu v0,t1
 mflo v0
 addu v0,v0,t0
 b hash
 andi v0,v0,0xffff
hash_fim:
 jr ra
 nop
# ---------- extra(a0=0..7) -> v0 = endereco dos 2 bytes no perfil (sobra do campo de nome), v1 = valor
extra:
 lw v0,-0x5908(gp)
 lw v0,0(v0)
 srl t0,a0,1
 sll t1,t0,3
 addu t0,t0,t1
 sll t1,t1,1
 addu t0,t0,t1
 addu v0,v0,t0
 andi t0,a0,1
 sll t0,t0,1
 addu v0,v0,t0
 addiu v0,v0,0x4e8
 lbu v1,1(v0)
 lbu t0,0(v0)
 sll v1,v1,8
 jr ra
 or v1,v1,t0
# ---------- fase: texto do grafite numero s3 (0..9); s0 = gerente dos grafites
fase:
 slti v0,s3,4
 beqz v0,fase_x
 nop
 j str_copia
 nop
fase_x:
 addiu sp,sp,-0x70
 sd ra,0(sp)
 sd s1,8(sp)
 sw a0,0x10(sp)
 lui a1,0xae
 lw t0,-0x5908(gp)
 beqz t0,fase_fim
 addiu a1,a1,-0x44d0
 lw t0,0(t0)
 beqz t0,fase_fim
 nop
 jal extra
 addiu a0,s3,-4
 beqz v1,fase_vazio
 move s1,v1
 lw t4,0xe0(s0)
 lw t5,0xe4(s0)
fase_l:
 beqz t4,fase_vazio
 addiu t4,t4,-1
 lw a0,0x18(t5)
 beqz a0,fase_prox
 nop
 jal hash
 move v0,zero
 lui a0,0xae
 jal hash
 addiu a0,a0,-0x2fdf
 beq v0,s1,fase_achou
 move t7,zero
 move t6,v0
 li t7,0x31
fase_d:
 sw t7,0x14(sp)
 addiu a0,sp,0x14
 jal hash
 move v0,t6
 beq v0,s1,fase_achou
 slti t0,t7,0x33
 bnez t0,fase_d
 addiu t7,t7,1
fase_prox:
 b fase_l
 addiu t5,t5,100
fase_achou:
 lw t0,0x18(t5)
 addiu t1,sp,0x20
fase_c:
 lbu t2,0(t0)
 sb t2,0(t1)
 addiu t0,t0,1
 bnez t2,fase_c
 addiu t1,t1,1
 beqz t7,fase_fim
 addiu a1,sp,0x20
 li t2,0x3b
 sb t2,-1(t1)
 sb t7,0(t1)
 b fase_fim
 sb zero,1(t1)
fase_vazio:
 lui a1,0xae
 addiu a1,a1,-0x44d0
fase_fim:
 jal str_nova
 lw a0,0x10(sp)
 ld ra,0(sp)
 ld s1,8(sp)
 jr ra
 addiu sp,sp,0x70
fim1:
# ---------- menu: grava os 4 nomes da pagina atual (a2 = this+0x68)
.org 0x21d7ac
 jal 0x21de20
 move a0,s1
 b 0x21d848
 nop
gravar:
 lbu v0,0x25(a2)
 bnez v0,grav_x
 nop
 j 0x92c820
 nop
grav_x:
 addiu sp,sp,-0x30
 sd ra,0(sp)
 sd s0,8(sp)
 sd s1,0x10(sp)
 move s0,a2
 addiu s1,v0,-1
 sll s1,s1,2
grav_l:
 lw a0,0(s0)
 jal hash
 move v0,zero
 move t8,v0
 jal extra
 move a0,s1
 sb t8,0(v0)
 srl t8,t8,8
 sb t8,1(v0)
 addiu s1,s1,1
 andi t0,s1,3
 bnez t0,grav_l
 addiu s0,s0,4
 b sai30
 nop
fim2:
# ---------- menu: anda uma casa (a1 = +1/-1), virando a pagina quando passa da borda
.org 0x21d8c8
 jal 0x21de20
 move a0,s1
 b 0x21d964
 nop
sai30:
 ld ra,0(sp)
 ld s0,8(sp)
 ld s1,0x10(sp)
 jr ra
 addiu sp,sp,0x30
achar:
 addiu sp,sp,-0x20
 sd ra,0(sp)
 jal 0x21b790
 sw a0,8(sp)
 bnez v0,achar_f
 lw a0,8(sp)
 lw t0,0x74(a0)
 lw a1,0(t0)
 jal 0x21b5c0
 sw a1,0xc(sp)
 lw v0,0xc(sp)
achar_f:
 ld ra,0(sp)
 jr ra
 addiu sp,sp,0x20
fim3:
.org 0x21d764
 jal andar
 li a1,1
 b 0x21d784
 nop
.org 0x21d880
 jal andar
 li a1,-1
 b 0x21d8a0
 nop
.org 0x638700
andar:
 lw v0,0x88(s1)
 lw v1,0x84(s1)
 addiu v0,v0,-5
 addu v1,v1,a1
 beqz v0,andar_p
 lbu a2,0x8d(s1)
 andi v1,v1,3
 jr ra
 sw v1,0x84(s1)
andar_p:
 sll t0,a2,2
 addu v1,v1,t0
 bgez v1,andar_1
 slti t1,v1,10
 li v1,9
andar_1:
 bnez t1,andar_2
 srl t0,v1,2
 move v1,zero
 move t0,zero
andar_2:
 andi v1,v1,3
 bne t0,a2,andar_v
 sw v1,0x84(s1)
 jr ra
 nop
andar_v:
 addiu sp,sp,-0x20
 sd ra,0(sp)
 sw t0,8(sp)
 jal 0x21dde0
 move a0,s1
 lw t0,8(sp)
 sb t0,0x8d(s1)
 jal 0x21def0
 move a0,s1
 ld ra,0(sp)
 jr ra
 addiu sp,sp,0x20
carregar:
 sw zero,-0x10(a2)
 sw zero,-0xc(a2)
 sw zero,-8(a2)
 sw zero,-4(a2)
 lbu v0,0x25(a2)
 bnez v0,carr_x
 nop
 j 0x92c7a0
 nop
carr_x:
 addiu sp,sp,-0x30
 sd ra,0(sp)
 sd s0,8(sp)
 sd s1,0x10(sp)
 sd s2,0x18(sp)
 move s0,a2
 addiu s1,v0,-1
 sll s1,s1,2
 lui a1,0xa4
 addiu a1,a1,0x5c1d
 jal 0x121490
 addiu a0,sp,0x20
 lw a0,-0x44(s0)
 jal 0x93e0d0
 addiu a1,sp,0x20
 move s2,v0
carr_l:
 jal extra
 move a0,s1
 beqz v1,carr_v
 nop
 beqz s2,carr_v
 nop
 lw t4,0x70(s2)
 lw t5,0x74(s2)
carr_i:
 beqz t4,carr_v
 addiu t4,t4,-1
 lw t6,0(t5)
 lw a0,8(t6)
 jal hash
 move v0,zero
 bne v0,v1,carr_i
 addiu t5,t5,4
 b carr_3
 lw a1,8(t6)
carr_v:
 lui a1,0xae
 addiu a1,a1,-0x44d0
carr_3:
 jal 0x5fa440
 move a0,s0
 addiu s1,s1,1
 andi t0,s1,3
 bnez t0,carr_l
 addiu s0,s0,4
 ld s2,0x18(sp)
 j sai30
 nop
fimA:
# ---------- ligacoes
.org 0x21de00
 jal gravar
.org 0x21df1c
 jal carregar
.org 0x21dac4
 jal achar
.org 0x21e164
 sw zero,0x8c(s0)
.org 0x8ac5c4
 jal fase
.org 0x8ac6fc
 slti v0,s3,10
.org 0x92c4e0
 li a2,21
.org 0x92c904
 li a2,21
