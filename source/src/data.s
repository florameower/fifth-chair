.section .rodata
.balign 4
.global d_sin
d_sin: .incbin "data/sin.bin"
.balign 4
.global d_font
d_font: .incbin "data/font.bin"
.balign 4
.global d_fontw
d_fontw: .incbin "data/fontw.bin"
.balign 4
.global d_obj
d_obj: .incbin "data/obj.bin"
.balign 4
.global d_sfx
d_sfx: .incbin "data/sfx.bin"
.balign 4
.global d_adt
d_adt: .incbin "data/adt.bin"
.balign 4
.global d_adn
d_adn: .incbin "data/adn.bin"
.balign 4
.global d_things
d_things: .incbin "data/things.bin"
.balign 4
.global d_faces
d_faces: .incbin "data/faces.bin"
.balign 4
.global d_stills
d_stills: .incbin "data/stills.bin"
.balign 4
.global d_stillpal
d_stillpal: .incbin "data/stillpal.bin"
.balign 4
.global mus0
mus0: .incbin "data/mus0.bin"
.balign 4
.global mus1
mus1: .incbin "data/mus1.bin"
.balign 4
.global mus2
mus2: .incbin "data/mus2.bin"
.balign 4
.global mus3
mus3: .incbin "data/mus3.bin"
.balign 4
.global mus4
mus4: .incbin "data/mus4.bin"
.balign 4
.global mus5
mus5: .incbin "data/mus5.bin"
.balign 4
.global mus6
mus6: .incbin "data/mus6.bin"
.balign 4
.global mus7
mus7: .incbin "data/mus7.bin"
.balign 4
.global mus8
mus8: .incbin "data/mus8.bin"
.balign 4
.global lv0
lv0: .incbin "data/lv0.bin"
.balign 4
.global lv1
lv1: .incbin "data/lv1.bin"
.balign 4
.global lv2
lv2: .incbin "data/lv2.bin"
.balign 4
.global lv3
lv3: .incbin "data/lv3.bin"
.balign 4
.global lv4
lv4: .incbin "data/lv4.bin"
.balign 4
.global d_mus
d_mus: .word mus0,mus1,mus2,mus3,mus4,mus5,mus6,mus7,mus8
.global d_lv
d_lv: .word lv0,lv1,lv2,lv3,lv4
