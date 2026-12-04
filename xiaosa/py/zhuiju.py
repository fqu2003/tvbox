# coding=utf-8
# AES-256-GCM + ECDSA-P256 + CPython 3.8/3.10 混淆字节码单文件封装版
import base64 as _guard_b64
import hashlib as _guard_hash
import io as _guard_io
import sys as _guard_sys
import zipfile as _guard_zip

_SHA='87f6f758aa9b887e6474d2c5d32a34e1418be7a0caf3ec155440db5abe27253d'
_DATA=(
    '8BpmazpZY}sgkwKP`@w#5P@g*mW+mL%jZTz;_rlY#VextYcrI&(3X&}39G>|!RmBdhjE$2PSL=XkY34u)j=Ydf-I6*QJBfH1e*A4iIm#@#&meLK2*j6C)9>a'
    'tBPdnU{bq!o}9vK=CETS%4{AQG8soTB1c<=O1H&b@z)+xywdSG!SVJgEZB{t$zzknY}nJLWPe^Pe4=`5&h?j|=3RvEig}}!uq?N<N?o`Zf(2`Rk2XpKeZYuF'
    '&3$r3N?Jxkgty9QRLx>%7p)0%sgb4fJc()lTV$g+ig-O}o3q#65dLjo!xYXsJFCtd^Xwb&omtM9J2y69R3)5HfD;I1;A~vg+^dLQoy*nG2DI15@dN2J{XWWC'
    'P}w;5S$SUF@Pf<VcHbPDjvcCG@A)9LqVi_s#>-8fYm8n>n~L?<>jFE{hrI+hVwkYA>0Ms_I*s|)+hiB3@i1#eY<A7LE0SDP{Q!4*hZlMq`KPY~Ozb({DggIR'
    ';f%?+4jY<!7dqu%DTeRk^DBrx>@l;Z(I;T|m~KoW3oam#0WbA7_3*yOK+2shu@`EgaWlMm-!L_vFm8dJfcfgBakH8IRE?P%&0HXIAQ}l6^+9^ACfgYvfQNVO'
    '7*0vnOWON43f_x(sE>FKlDAyJ-y<SWnjDd^o%J*rmnPmylp+cO8%|B0Rek90PlhJmcTqzjWefl;-6PxrK<k6ZHr}L&;oIj8g9U71=T45`sG3EL%e1@B&9*_#'
    'F@Vmt1~e}7Dcg5Y_(C0b<?TY){x|6di-*%D5CAfuGMSNmJbG1QEF_yFM%)rQ8|*jtT0&f5lcX_BGyo%*?sJHIu4JF<S7g}m%Gk=oLA0a%r)P(@RX)}Fd0STI'
    'Qlayvp3!Wev36Z>$u=2WKy1X$>*!q>HXgbud))ukz)F|xuOY2H!1;e*)>%_E4q;mX3|kQRf@5$5avd?Wzinx{COi;~<t_bG9Eds5w(8A64FUqx>fSVh6q7R1'
    'QM#GpO@r5?9KhP0Ty6YaLlzK~I=m_yC1&DaoA(BOV<u`LnK_iYrlQi&=xoo1qDlFYW(POB`+IWDRJ!`;RPx?hf@xkm`Efv}w$@F6qFM;?yT)0a@;6zreftY{'
    'LqusStObOv??CHh5jlbI`u+@x>vMcWFOrV9SD-Pw;@E@ib_kCI)*8G8KKCj2D;Zoy8JfuzV$vrlurXK4QVzBa9gMpwP`Z=1@OwSXo4e9faf6zUz|T<!F-)=='
    '1p~$<P4)8bw%L`NxgC+qVGt!E4k17Tx;1T$xwpt#7gcx+^-Me-Udzc_SiLqFuWDIFstYuL-v5#t5Z=s1ZKQJVq>w1N*Hc0aif+lxjt7ra2ki{DR@+eK(4uS6'
    '7NnvEu?dB~4cD>)3PBYYAoh|;s%BX{5fNSj2%cU$(z)eESAi%9+stvpEK!XdBUI2l<l(r;C4NHd1@3rs;$eJf*^6lilvpCHL5@s?>7l&kQbschRWJPYu@X}7'
    '(qoSc$$asP1_E?5HAw(vP^rkfd2?}_PkUB2cqJ*i<9aE{ldz+WbLWsmjxdZRmc)cH<@MgajO#MOW(+W>P7?CdG=1OF@ijMb0Ms$@^2@8*-`2t2U+|(6@Li55'
    'd0F{%jy)V>jeNU?aYNv$6n3YlEbCoJvYpM|(%3AgI-hK|-|D_e0a@iC+ytXtUpEvf)btI0oueR_k=|MIeZ0ua*tp?~Y`Kcs358cEqIAet6-mZ}Sy{R>l;%)}'
    'FYgm4>Q(f@Z;u>pHy4l&Z%2?X_QqsCkN?SW-GU&ov|5)-j^7t7B$NMUVU+Jx)}BU7HK!5yHa)S0=OLLM`@Nd$igw597i+9t6uU#0Tw9gx(^<LqYjFwTu0`j-'
    '|Me@OF5Q*nQfS)d_xqGy(0NP7D6}^pR5!lj<)<>MJo$U#ohHr9#uYYGwr{@6l1)6jvuLz*(it?xsA^|Uh38z^+qOZdip6I>c(Q^lLDvtC)cNhM9hiBUK?0w|'
    'ojIJ+oNUGUUUKT6wmq|Uk`u|Wp@2c{okzpDW#`d$3&yt%sLM6L>SvC-j$hqmS`2b9o*qSOO~U@9jR+sxs>#kR+mT5a{!PJYRF?ze=LwFIC_cB6ps{|wogJ8h'
    '{F&|#1_J)Lx3gpVz5luwrHbdzmwX)*2~>|weB3D-8#I0@Zf8ho`&S*#YM^s7ubAJtM&gbh^g`?zdtHn-)MZaC!6A~wTMVdc?#{o7V9hko4NLMgGBGF-$eEvP'
    'TS576EI-2)*enm);x)vR1_-a7>8ZB>SwvxcO^%QHw9jvrOs?*N9L=g598h^I(&DKAWqs-@E!dj6Cis%HX_s9GU2B;`)sy{oAgJJ8gLp-jl+)vVfd387n6x?A'
    'M#P6aE{Wg74MXIsOCaVx@o6566}Tnmv>OFxvDJKS(Pm`oz?OaDF;F=wNT&eWV48=`O)=_3_N7frVEcmM(?=RW2qW&x7?d@)(NqLAAiiG@6ny?6{&p)0k;`=`'
    'Z(5t|sL!e2jN_8qT~-Q%21fC38W1uHw}DSs+0=qvH-gnpkaO1Yx8J+P-uV|e<rj3SDa<fpyqz~AF-h2>^j!**fC<?Bzx6=*(vgjxL<-yiO=*xr-x4<`X<1Y&'
    '-U!7q_HU4-AFwO5IKef%oJdB+sq9<!Cq%38*Pc(;<Ly>aB_83jNOu(%VCF5hN6nPWH^$~ndm~{p;gue(2FFwwdLv(n|DBo6oP`;VL%H`<G8UZ4T8a|w^}tE6'
    '&$(0vk!h$aZy^@D`&%Hd(4Qlw+tJWj%Cgq-w_TsN1fPT_&jCZpHz)_rqtUGmF<odrO#ixRGzsfpz7kEShdOB*@Bg%FKiPx-0cvuURQtYqAT9gqae;KbG`-II'
    '8gA111{z^G7^CJ!Q56%Sx6XpR*qstkUWibs>9?k24r}zt6#WaWK-rJCCfX96vp`w{Go{&m1%}Xcy80rNFyjVHDtdz>Qb&csLSPO*Htpk5AuWn0x~(6=|5A!y'
    'oe7dq6cI6!oyiF1#BZ{Y^MCK)-9B(H7Lf0f-_o3B+^<Z?RFL0x&NByo$lRWYOGMYAvGQE;YL((E5!_2#AT_p8;(W||^%c(2m34A78~)=v!rvAB9!O$e`kI1B'
    'Z&$H2ki4_qb(LPjZbg<|1O?&EjT+6JWT80<r1(@|szky-Xj(#R?optMyr+W^`iwt<LD5|h`ZP4_Y*CTl?}L(JK@^HF#D(6Zn~RzcR035wPMl;mb?(r$cK1$9'
    'EYaSWXx2kOIsxjAi1c{~VUAlo1K>yPNMNy0?@q!0^sF<R&8fY<iNBdh9N3*7>olRqKZ>yI>Z~FVNSKK-4GK32U4F_9=B9m|5~Gg!yg*a`!xKEbp_!Sj7$?H-'
    'c2T1BW-KgYpCQkP;(^HayG#lMKS{1T1j%gr5sus5;=Neqod}&NK^Qh*6GODO;+0|%xz8!Ul_-t*qInI_?v4B~Em)bXjXeme+)Z_d#DME{kC@@NOVfcuL;?`6'
    '%@DFCvUN7s&j3y88U797K085&f~hr)j?^e}L^Hqn#+{vZ%Hv@I|1sV-tcMGF+|g*0v+^c)8Fnhl6kTN*K-dqBGrnwth`+6ZfF`_N(N{6l+_Se<eB9)|-`WO#'
    't*VCKhTN{wJAAZj)-EM|qRvb(-{XC92)JzHs^MI-;|zuzzO6QQG8Bq#9C46kWVKbK#DavNkClJPy|i~blt)Pwz`X{lJ+$+c8yCOIyhiQ*W3tvnS9sMXEE)UI'
    '*oXVd>F{GkPv*u&jZ9_sC)wl%?oVNf*XR=$*nXJwi@zo(_(0-go%0HOTH|`3g&MV_Ca=Qq(+L4#i?Az@@5&upA{%SX@7D1%Z&!}NC{yeh=j*&k)0pGh0U55_'
    'GINJ)D`kuI7HjtuIP|b)#-aAW@|{A#HY>~#Ro$z|Tq>*3a={+C1W6NL(yP)jZ_mxOFzyyXxZj~wqMqCHlkGd$FT^B>-~MF+_)j0zmL?$qB>c3V6_X8%r%nDL'
    'M6-RY`|z+pumLp1BTv~doNvS8Lm}V#!SC~T#_a1_)&82S+#q5m!75v?l@#ZxvNRZvZy4794}oV5=_?O1Kl_>fU~<V;no<fm5L6Q)3=aeGj(|j^d|gS{(yLgs'
    ')re##bsh16O?CnL15Jz`TkgPbUoN1L7Ljy>%0$Vw6c3k<^Kyq98m0<|U+U7IYaSWgCOH-Lg@Kz=Xrz*88b;U?AHtOXhc6ND-viIhQsdd8b3!mg;57bqVI2UF'
    'IT>)2CI9%`V!to@U);u7GELPM9NK`lvevTFea5_LJxTHcQYa`>-_((m8!d1E572=JI5j#b6veESlyhfse797lExNm6Ujh#9nt3HXh&slTBC!dy_No9JyJE~|'
    'F{{4hlrn$X`CjR<9EfdEpShiqU?iOZa7fW9V5rbJMsC*_y!Qt0>Xsi35ksD>>V4>h(sMv-zf1hIy4DG_l;NM_3Z4{TY4o{Tk(>PBc~qdALM;A=G?mR4oC>Sb'
    'C--&>Y6!kzJBADen<U5_wSPGgjdC2s8CUc{jMm4sCxj6ex%ab<HhtD|$%1^Qi<ToFf#D;e498?r`x7K`9ydchlcCV6F=nPYyqm5Kr7dAYeIO4pPxWLDY4niK'
    'yr0xAgN3yY=M#thSxEIp?B+*63S(_K#RlH}EyQ}2!(S-6jlpLOxR{N4EN_?=rwvlWS(njJ;Rh%K+0_uDESL4I3oWpan=~I|thYo^l~*0*Jcv)kXF*9{vfrlz'
    '(dB24<va7CEYCm4Cmi31+=blFLr94?0r9uw(dXXl1lX=U%)*L$Oetqxx5D#saYv-sw3TFyo%wCIv{>9a;OT^eUMo5y<ndZ}AK;<oe%SsTb0l>2WP!^@`$O<U'
    'Y_UF{zd+9-)q^Qz+-0xJ^)ED}Xo#QmF%E!dWtg$YqQ_j8yEn#vuENj4y)Q5Z{}Z|3qwuRYMI7nvK}@*;w-3QMk{vb&c$<TBwG1$d5?%-`cQ|`ja7x2dwi&aB'
    'u`@ew3dsl3PyczI7J@p#Vp~F*69f^wvYT~#0rnbF+Y-!IoW__&mvqQuJEgj&_$djl7z{oIO|M1zqb@*lNY5=~9c3vM)Sh`bX7EPk{rzyFW@m}6(3a}iy_HA2'
    '11grC_WdxVQ0cQOVW;1r^oW&Q&<PDPkZLS#UBm6Z2v8u7iB&h_*3H>*e56TW#Y3)o789ws3p5OxfKBJ>9SA@P`Z?n>&2YiAIm{Ku>xaQ~alZh;l39&0g&a*v'
    '55rLHd%?|%<VlDK`k7i7N1l-{jfh2bR5-UtYj;6sK+M7Jr+5qymp~c%xqI-OV?AIrUXXUzP)<L&s%^BoOCJPTnY$<$LJJvb^EP}GT%e<dF#XC1W4BRN=L5rz'
    '-mU);0kjXTTvN<tHczyAi}Y5$EK372fovKJF`0ndMeiJ$q}|XUO>J_?V?!SgF!SXnLq$d>pn+Gqlz5WSOVTIU(@u2Az=KXOX`1R2+}0VbnGwV8CL)<E)6<<l'
    ';ws_2cfD@^2Cm+#3gTk)_v1D6V6nN*jhy|z=CfS-tl3{8hV%qFy#~Z&(o{U`77kKrtZ4`U$&d7nz(&xH@5QWdmz&c)To0(|sU<nP@V;fhBM@*cW0yzN+UT0E'
    'IcU+K`Vru-v@&@kg5o8*#%Lz*nNA_6k!yZu`Q*+vDcr!N-SUp(TxuDN&fNh7I@<b<46O*EeHsLit}_Eb7)Zp`Z3tIt^mHm%I?}wQU+DtA<j%H=fQ<X7d+`Y+'
    '-Y1a4iFYK!3b!HJY0;C;bJ63rJ=_D^G1`R{a3aauV+*@dp>kVN7Z9(8%r(jmE5UmZ7Dx~MoV4d|Z6ANTi1;MZw-iyVhY*_d?mi_=hYoHvPh{Vr^uLJlQzi*N'
    '(;TO#4f5ILJ$_BS^%NfN<(SZ})ESTFXnqJG<@Mg&0~8N;S%*zv>IhiT+nhL?b<6yvs|)LmO}wHJp3L1q(t-cQ)t+?TaG){Gzj|bxLEluT{cwerU~Uz!3w;<7'
    'oiGbi1YQyJ<Wn=$HL)Q?B&c|l<vrZ$Yqs&g1mW@Sbx`1%Jv?u*7w~~-H`-pZgGgqptBL`>o{k}IBVDLD3bnCj_e!Dfj@Ev#zRY0QnSN<&$ls~&m`}Lj0EP(N'
    '$I4i$Yny-D!b`Na^T7?lgO|j#AWzuB42@kgLX;sVsp>31juInyBTP*LkCyF5OQ$v_0X*^NQHX91c_AB~J_k~z@!;zNjPka_urp~y;c?Z*hBOw%{xbvGlRTqe'
    'R$N=;=&{2(onOqef5h3e_}-v-4g<e6>!f=eKCcQ0afRTgZf#BvN&xutRzr@~$_CXAdtE(1KPkLa5U0EmN=){9Shs`8NrmOWk^0Fv9D^7v#$tkvTLoo2gK-lC'
    'wO=hl=xlGp_O}=WyBO$U<8bQ4#_CV>$#YU>7dY#;lpyOK0^N5Z0U@$sY=BtHhb;gdkf=vYmR!3g8ft!TD@2gj(q_YT!HWRwbJQJR>WK|En%oGPtkanef`H9#'
    '&P~6x0no(r^bRP9DP6=DVJ0qEIwt&IzkcLR+SL5>joCc@RX$e?K_OZ*t*ZnvO8+7p+l#pN<~BwX>t^aVnKdFTXj**Cs5*E!evq$1vIT5^j>!es2j94<uSKWg'
    '{i7n+H><PUfK=vHOC0IwgHfyd#}V95aIl@`2f-tlZ}aLyIiEG}>$v0`Kunv*iyfNxej}m8kMwbch&9P!{=$ze!7rH)=s8qwS|vT?T>WYw5~)B;oe+NiZEhOl'
    ';OZGmGL<HBn(Em<WrqO>`G?0J|NLJC#rM-@!1L8Kj1DOz;WUe~PB=PzBH)z)>pvqP*19LM8z6-gDiIa8%rD;y2<~@L{UBdQ`z4&9rPh<@+bUCFloc{YA$Y3f'
    'FrNyrMJizOG(Ss|f^I?>h|}=EL;tLnle?8BWdv0JXh(l!yY^ioIGT&_5*aufkQ%5i3$b-74Z_`S#77{Wdsz7si}?(O@8eKX0BvCJeuzG}iscSE@7R*;q8AI?'
    '^29)IDQ`VHq9}O(9kturiQk$buSx$bXvy$VcApl3way*Q)bHsQ0p)0})zngUdTPMNnFnLryo}%nM8`GRXef**NeNG@J`7bhy=Lp+Cjy7yv)dkU3VN&po0^Wk'
    'y{j`_zFEMFDmXvOQH&%p4K?OmAAFZhUQBdnR=pWsRm~m97RK7Ha+8VPT!~A04hev4_bW&qkWArLb{1m&j_KvKpI38teS(f|k<8DbU*(#v(4#+eusDOAHn}S8'
    'J!VFdJa;d6VUz~RaA>~882+;-#ub^@*<@7VUkSy}J`nyY+wY~rCl*V(!pEFZ;t0a9+zJfm>YiRkFyB=PC6Zk@ll!(}a6_KLqunD-5Qhb6BaZ+YIL#5tCqE)s'
    'hmSZ9I6rcnc)t2NFJ0C<PmcwW+H|qj3DmXu=o>#Q9cr@NF=YY+pl#9@*T1ZGNF@x_jrB>kYyRXa`o)z7@FZ&CmNO~)+w)1bA%H{x8nFUFt&}NCj?epS_h=t<'
    'pOixBx{IR(y^9CAQ5X=%wM6Ma)FikY!g;yl=~X@Ln|i-nr;qjY6R=u!A~$L)&?iuYb5%D)uvAd#;GyyGq?1Y@M4FHDHLU^x%s8l^+CMXH3bS@b($&4oC_j=9'
    'MH~WUc22aEu)CsFaUhoj#~8B7Nt!|bRQ2?`7+hBL?d$5=EvI9fBjco3@IQno59En?&*EUvD;!|dfqCC81U9qn*<wcG)d5m8V>`ZjU0#nr3S_mqgJgN`eZLtn'
    'k8}zCy$J!-aE}zHz}3cRrqtcZq#=6geYX2NbKD2e8qKFX^)%ao#j6rdM|nocj#7DeIB95przf)pU#DVG|HO4~T}pHR5Mc~KM=@guC_Hams$2wqAiy{`W?mF8'
    'JK<e3t}1N!yHZ8C0d=!pd*3Tc(TE7c;)tkCDB)@O#TNJmJSMV|?T@BkQXHEwMt|$vZS`;9??Y;gvxb!cJ>$YwdAg3XM0%ep6SZ6)0)RNykY>Rk9rr;Lz*0BN'
    'c{rXLZVEuS<{rQ~L2(i%5!~5l0DJHQf_E{&8!0fQZy?acWn(smnnn)nXTS?Q;p{Y_975T2JteBnJxcc<q+|f~vbn;57L<c!mB5oykO5~I+c~%Aotnwz>k@^j'
    'pR){*j~#Sd;?+xMp>0er!;mYRGGt(%?xugcuk*32m9OwD6<L8&P#DdwnKCxB63=O{CueCwGWe~MX9nvD#k#@R{yD|vP2RM1Nsw9fd6+Lrr;J6v@Ks>1Kf8$O'
    '!!g6(uf&|hSPa8hBOCAfDRXv@5|umx&_9BOC{{1t(=-R=GBvK3_z~e32Gq#DC|KXn-h4u^m|77a4fzdUQShF&G$AkOVzxB<osUn4?A!dvPv(uf;!&#S!@YaY'
    's-ja`ilGJbLFa?+4GH1$0#9}Qp)9J!Fj1CY7LG9UF?Cyj%Zl5+FP-ToZpJvKQ^=C|tGBz!Y-}tO@@qK{W0y%Bf_g~D(;vobnA<)JlzE22WzcHM%v2P{U0^Fv'
    'q7%FN#7ng9;AKmxaWGzY6T?|d6ZC|l;dyYuOoUVqT0#NME?6zpBx)&n6q<7unrby6!#<i+6%v7fDmd9Mkd#$QVXlflXjqcO*5TBWfSF3_U!`kuF_%^1ApN@x'
    'Xmcur6SdoxgO>+o(Nmq4veEZ|GS!UGBxOmaQykwIcwe_W*Us=&@#48rw96${gm;L0vt!$~kf^#HRu!q^O8SY{a<;Ml<E{>Z9HoSjZ;s|hGHAB3X*%lfXIngd'
    'J;OF3JU<NXiWhjVlZItCv((iTU3wN+CnDajR#DQFJ-z$Lpp$6XV~tz>4SV7K{ge<Wh2re_e&KJ+^2sIHGnUqr<aP>RjxQMiOa-zeV~lySKohamWdsI<6_t#{'
    'x)}^3*M^S}g@-*f5Dc98Qd96t9SGzdSkt~8{fIIy)f$%KgqB#de-05Xnj}Fmp%$a$_>$vu2yF90C~iYGM-lfC-`W07l+kr&Qv_Rg{I>B<RX_?@@z-}s{s|z6'
    'O(E0*hbVhay!V&rTyLCzY6@*QP~sJ=Op@j;VX<o#6Wx@1!<HunVr4VxEm1SIt3@=in{<irbAua11P%0wMhJpmQ0E_G;uqM=b+={GX8uQQrc8|dCKq)or!$x>'
    '{vut6Ox{DjKmKW<Sd%yZSd%ik&HbXsx`j!rhAE}rkIm&Cx2MrlR?eS!Zyd?0NR8vTLA$V|=f6(Ce6dIeW^r|e`i^i~ekB~;$GKS7%@WbG{lN$UN)sxC3@Esz'
    '1%*$54Yj!@Ob4Lv@Jn!oi||fpI{IX5*EaAp6rQ71)n0{*6+(Osq@VBbDV32T7SzC=-z|P~Ls!P?A%d&V1f-Nk;rU~tHw=<WI|MDBxzMxgy{;5s812*aFx9_P'
    '>8M}4-xq*D6)H&mb0joL?}ry4;Rs`Jm|};AMm3g&ST&e7GkPbK1Gi?M0iHMBex))_z^cV{<2{jS*OtNf*!!A0Tf#U^j?#Oe6q(4<PA+#m2AjeVytF6IoM|)O'
    '1r@5%vh7!64ss5hW}OkO8oZ+5&qjWN%ijhiBP8FD1*`^w27#dx6I?j>rNa~4riB97L=SEz$I5j}EMY2$_5M`E_7z}tEP&I)5_`J50-tb*Bzd5Y%tp@?#vU55'
    ';Ag5^wtVdX%Om>^ccoHeG2gC06bh>O`>4c)94|D=1>|&McFYQ@ZJN&bYW<!<7ns~bYID{8%1+&S)(n<1&a{Z%D4%EgO=+;?(#bxt6;c-CCN93bsr!LgfJ-Ou'
    '0dr;<G7Cx}Ky7S5Mr~HuM<t&sgr%#s^{gEgTb(Q@<IM_8{Fz(ia90k1`06DZwQev#cHGYZYWW%1Cd&bdSS)7S)7|bUDvdLQIR0yNXKiFUeB6=Zk36%g$Nv3e'
    'HBp6djVfBla*B~)YBU7i+TS$JG@u=KaTn4`OavU&mKW2mvp)(C?k0X0Ou8HMu3mw9{vNvlXc)#s3dri{{O#vqjV)770n~Q+MMuTw!TWOd^q!o{+_0y8Ye~Hy'
    '&aL*NpGP6h`N8AucUcVcfh9EoBRn=o81XL_k(p{Cb2|CM=%7wNf5_(82T!&NOR}B61ch2)&CBn+({Zk%YGIdy{-0r|3=GgHj((F5H-K`ND@hJQq^NBAq$(-U'
    'jR{&v^o^RFma11^WOvlFywjm>r){YUIkhAfqz%{cCp*|_A*y0>hnK~1*ebZeQy|&mHER56t0tF^RX-SqpjA81w+kiap3Y`CAb~;sVc?(ES@u7;r5`X-h@iKx'
    'Uyu35QUYn$ipp$eRs=AhZ|fhthu2=M6Wp?K4U8+H<R2_<>3F<^`Hr}TaCV*9=e)U@mk_hKhGlS%y=<h;4)C@dX3zz|0XY`_`!$eBk;ncDq7E$s`%O@)jT>tK'
    'dB(KmlbJiGPzM_StB<fo+$|QLJeD){2_LnLR0^xh%xmP^-u^&uCD>@AEB^~@@yKHmrKZkty>ocfDbOzBnVJ+0CwyOJ1L#U5qp+k>kLRDcr<Sj&Kh_u2w_tGU'
    'OS`lRO&d;a!K)=CHR)2P$ur{Be$LGyHP+qvaba|vSvj}&(VNYF^S_N@k4-U30xXVwz%F87aA2l>nPk?B&k1piYpYk(=H(lO2%Y3Fs?g;`J{iUbF}3yLBSbo$'
    'Upk(}=EY^G(EsrDQxyROFnLjoWB4^~;HSBR7Knc;c=R+^>fcIVfs?F%p~S*D<|x&TewN@=y62)s&_IuftEehvQSLKsM(X(vtUzpHjsbf=WV}5ncX@+3NHuKl'
    'Q{kM%ad|IZy`>lDA;)q+)6a0r=IRC;eZt;*cz3B_x)e-@n;rDd{?^YGZA4^dbD$;)9uRkRwRjn-5dnzC^)Q}V-0r^KkuxX=MVe^*`XXJ;cE_X{P|OQ<c{(Vx'
    '$_dlU{n0QSrMbas=jCsMxN3I;Bc1NrKHLuN<+^Ro5!Jey_8El6y(U7#G6nf_L|>3xwB!~0n~zO?RQr{PATjjCIE^4BH}0md=kRAb4)SE4x!Vl_D2V7^_a<o@'
    'i2HngYAlf#1hX$!+^2_?2RAe-66zzzv4h4Dla&h2W$>~gm6!l#!~CWF_=m8)7fcak*zv6}{Cf5{!50Lnu5iQhRW~qiu3aRi1l3<_LK~$qBHVc4FKvf7@2U^R'
    '^?}wCbCrBE-g<kfiBzZF6(?wYsi^H(W;~p#I`>+%t5UshQ3fCsK^8ke_3`3d6>fh=Er-|FH2r`#sL_aYes7#XvS+v3;ybPQ1e*kmqH9e1QgBHy)*@@z9d}>+'
    '*>6=oCBLY`5twOXvSdZ>T%0Dz_O4*cv;E0wC9)`VI#CSI>2$^y7T$(6XcfUvejSn{U)bQ@51vq%YR3ZG2GDmb;56-Pz2Q+jAdp)aXUQd}f*<uAObSpH`;FY;'
    'bI;pc;rUw`xSTB2csIJfcI<dcmL%}tJCBS(XGM}j=}?P54aj3gK3L1F>IiN8kkQJVY{`>S@MRLPdsD-O&IMuD<(_Rrnn#PcC)JgMBZvLSVCX3=&MTkORJxS4'
    'nGbvmrQH+bG~?z!%Q$F8px2}aoMLs0><dqRh&;)k4(R+HV0d5+3CMD!f+T89eDHp5;{zQPC{Zv~OytDk3*@SZ$SIgw$f}pPkj>GQY*Q=nW@rzo+BOokpO|Hj'
    '7uX}kl*K@eS$0gCJmV1h;f9(NjVhZ6EI|z%T)c##*`E*|C|!o$n1<H*Mej!$Bcf*s+hTTr-x*7vP*RH+`G|>v0{UIN%k!Az=}8{69BGn#w$9>`g5Dt+vl%+Y'
    '|8bqszOma1TCV$ONE*O+$lqbz%3wXQYoR}RY@!-0<MY6j<vVswI$E<EreX{|k>FsP_0TqWK76zt5Nq8VLx~r=8+W#fQxmw9Fnx4}mloxMjd^<;6}0~>Ekbsu'
    'F0%t2?K|U4K}M@`5Gr?8QzS)q_q3hWZLd~tz6ssv&u6D^!K(^5^i$31wMH15Z;k{wcl?Ha^es~k5jG=Pw>?|;+*B2Zg=Mn7GKHn9C!_~M_^oE}m-U&NNz(uO'
    'a;bP3X}ltQ2WiJ3HDl$_!=Sg7ax)oxnxJZ2MLmG}7$|3M?|2`{k>L{@cgu=mLQjymV^y7jQPNzy!&ZzD7yQO<KsR5l2$;P_M0U2s<8S{Q+D+je*K8idf={d^'
    'h8uy@08X~<G^KfJ!-q#(Lc<iI2y%TypjFnyYlfW+f!wpLKx3x|GlVdTt*NXW`z68C^9dVN=o!@pq8(p&!5>-2y6tIQM7)Xyn2aXHmH@zvdQo3lE0UZea?@V*'
    'g~325rV6<DNO#D;*v$UOlim<e<9Vfl5VJ%*`z)mKyTygZd_g-){*UIscMT*75H+pwGkypvDc+w$WVwE17KPa~oP$bBp@#FI;6~KnkEG<nh;RC5U;7gp%HhAr'
    'gQd;%YE*MaK6qmS^#7QsoC7RkBBB_|T-P2z+XV||7Ti^Q<ZcPQ(>C<)=Ia`@C7_uDgm(u!Yd1$f0c`jlnF1nydrVDq?mT_&|JlqL&}dQff7GoaZUT}OqG6@W'
    'zBcI8U>*k|4;p~V4hb7+)f8<pz(_1io5g|T+ju14&(RVO$FYZR1t*3>H?amm)SmxDicMb)ss{u?%<ckE7%uT9ybRHjRSejm`3tF1fljJHqp9rq9kE!)Sc@cV'
    'pmIue+p)w1s2TL(Q^cRMO@E71x2{NrG?tSU%K4PZZvj;&JIOCERmHQXnXIj;XYKa_^9Ll?e!C+&Jkqj)S}GWaZ17!!zsP2Jpf(GUsyGU2_|p2pt<g*cIFRQ4'
    'QgkPQX$<phOop;F=&)l|VRO$EcFQaz+5^SHi$Ko!o|#<?5NWAm-JJDxd*P1eq%+cpmv}<?J1_l!+K*XB+urvh+$e6kzJpiZsfSZb?hpL##PkF(+p{`7P=YN$'
    'm4GM|K<pD<Ds9nUqB9LBwc%m7JRN)z3vS=6qcUY#Iz+hxxqNH2Azg36!+riv#T&y0)~N5?DhZ{svRKhV`$HbxDLfj`rr(a*zA-dNra$w;DSFgCTHqGhjwy^C'
    'Cr(nfrg}?Oj=|h#`x$4{$Wit-Czr-kDU{~g+L0xY<XnH?2{_NgP$XT_34NawNEa%H<yg-IC;xL7yomrWSabcl#JUR{0y@Pxr_P4E6~1tJ(D+$OBB5Dl*+dbL'
    'fi~Yer}!5kr<YYsRkyI(8~GPxK4=uZxHYm5MBBfAFRe}mn1aaq_TgzqxqpP14$L8R#oDL81oq=T8&-*3S$gDH6WemTe(HU5CX`K1ptmGmpj&a|A*OcXfqxNB'
    'E!w-<-l3#)q2b$yExy%Q<6jP#wu&-L8znj0%Km+g>nmf>As;<Kc$BRJW9-zobBxy8uGRDnmU&L-6SA!X+^EwB$D>Oq90fdzmA%0==(W`CK%{PG2lWIz7qMM1'
    'j{{{x+1IcAm+B3K^~<=JJf$F@J2YrBZCPIvsB`(&rTx3Yl`&AHYHWsOE4W+{>O+HFHE2S%3!#&Y>YXK3$`zRw+}7DM{NF^d)Pu*|iRLP%gmaSOP3Z{)n-l7#'
    'OVkJB1Y5Rwalbbm1iHYuHe*l?k`g^+k2^W*>-YQV#`+wZ9GSGFH}od+3|X8U()m<%-6MSdRp&YTX@q9N^c+b7kd0iUvw{$KEql>OQH>U(e2g~YDYBH_=9fkS'
    '$6=J>O3vexxSSM~p)Mrm4KR@evn;<84Nn*E+&bnHm?iX?6~sj1jj#WLj5`RWmwnM+T8z^5CqSwG!wbX#509YVPr=c@<5d~_^@(LS{wzxVePYz!ZMgyJp=yG$'
    'UchiBb#A7f5(f6X`C{*B?49AfLA0!+#!bs2qMGm@*Ipxl9Fe&Ta@E`V>6kk`DGQ?y*FB#7A+NKZuccXv(N1juABeKSh=c*~4VXaZGF3pth=H6n8^z?+c8Qq@'
    '&7mgE9eEmY#G=Dn&Z%bveVt<%d~sqKG&0HuxC35+(^WwGGkK(ojk|zxXRBYoZpggve*cqU*OfSgQxO<wf}S5MtBoiJuHNS|N(z_F{N4TepeW2>j%=eDV|0rT'
    'xL)NtuazkA?n}}ooR#oT4MkY?BQf~Y?(<}D(V23b+zzViwKl0x&aL&ICepL?r=CClCV*<|=7^q@lBhv-V{du!^lPCb>TAXNt=(_g-KP$WQ6C_U=HX#lJF*l0'
    '`4|TI<Oj_y9b>G~P7Xz9f8GSx_lbS%Ek(`&dls7$bvdY$8L|QKU88fvQNi*?Um&LgAbM8$W2v0}hMWGa$~`{#86)*RNeP<BRp4>mm5)L~R>9H}W50;AAlMgf'
    '+KZWurJ3^L@s+s#!Kb}8MzDaYOMCMYjcPE-%lj>K1(tN&YnVlD*Wr1nqVOtbh^A<}PH!zud}WO2TSl8X0|tXW71ugA*OueOwudblttmPr7)HjucUo$nth~5&'
    '$rI6cyjEY1rUeQ~FWr}Qy=NPsZNA|rNYXVQRcKBb-{eL%+8vC|OQ{9IkHaWezvYPRKDquClwnur0*#tX_&u187><0kOozREF^(x?UB~7_Vzig{UdJrW;M2AL'
    '2B#`2tzseV!Hs$|nD}aB_YL-Jt8GkHcIID`PL3(<2usp0&|{j7ztgozD#Ymvujlbb@TUQ?za!=xdUWB>^?n-riE+2=@`@z~3(|>wn*m+iPbydi`{&*h-Wecy'
    'R{@eV(%@qZ3XO~%w6O^dv&7WJosqEzs|SuxB>Fq5ODbq5naY1{8L46s%+9$fL?3iI^qK5VjPBc?diCJ1Mp1+2T7W(lMX#sd8_gLYw%!AwuaDR^^d;Br%rx~A'
    'M$sF=gRaC22_uc0!N{-)2t|`XIu>mBM(xv(RQVbyc<gm3a&Gvi?xuHn5wa3gu2u!=?Ffg#?%kibv>Z0-{j1Fhl~0i~$B#`);cvWC&?LmSb)^vnc@}sn9a0FO'
    'EQIF)lJZadD&OLC&<T0Rr4Df&8Q#cWNcpwiCowhfex(KFT8BFC*PcWB-E=?f6HJHUeG=lrXAEsR1dv*pxY?ioNmKQ7tN`lrMy!4<%?ip3Prj_~AsDk|`;^Us'
    'NJU|Q+~qX}9Gk*VaZY{9&gzeRMPI9c#rb0;f<ZMcDFN5-`ZggM-;DcD4pyJTTB}fU!K6u(XwZK9Y@*Qp&8B;G(h`P0KjRD^<j=3z#{k!JEEkr2(1_3F7pAlw'
    'Y$DIS>tV?-=;i+BMU5)<-{;Pauwu#9NfKIN0sP?%nCb$_y)?iLoze9+=}qd*9IzOK@l%s<GGx?$p`{_LNwGfolvOtt0$Y^X$N0%UIzfaa0x8g6g?9Kkdd>Ij'
    'rO3IGW!KS-a0_lTjj!IS7yJT~G5-WY1DIa>b`afZ|8mtikGr0D{L*$ocZp0Gl<tHMhqhjy4zHPD)>@q>hmtZ+KY}wUJc;_efPg6F17CIv$T8=}3690rln*ew'
    'mIPx)8g=w;d7(EWTm^7rcYL<91p6b!tnIIUwA|vj2BOIKHHx8TXtjk07}b9?9?ofQ^KhA(p>lB<0#oy&mfp_e<U^~s>LAA}3t~f#rb?y)d`XY%BORWxpJHjd'
    '{yV~*S$-6q_b}Ut>5F+FD$0pMCRF!%Idr+()VpN@?5XL_S~JB~4EuOKd`NHRKgs;Ev^S|laf{1(x0q_GlI^3c*C40@m}AIrv7lrI0V5L^VSSEW_L_B8#A;AM'
    'h-e~7$@op6fOwUaQD2LwqKdZW;hyLpFWUFSymsUlr|wCEoYaQa7lwnnsR{!`=oZ4k1YWF1@c%)7nYXNrnG|FGgH%gWjSFvtwcOxqYWqsdVM_Etbsx<<4CpAL'
    '{M`G9*Wr@^m##hz8;c`_>#fVI%bU*L!vy7>FYim3Fb5V&H<GyDnV^uum^(#%;730pwu-Vqs4|)$?<6-?(^*s)({*D*@nb@jcvJ)wwK-)Z&B9MpnOD6d+qXQm'
    'gjI))D&%@`>{ve?VH#V*H+C+OFr72*^j3$7uIiuL_dI<qa_Cwl!<}t5Z3GsYP6vJ-<^pLjbJ!0>FQ(zS_rSRB4n$)cL$XTmap~-7`kqzf1bZf|0AoV8enHsw'
    'e9)7%<#KZv_o~Csa}AS{8Ifq0=-=I+ctpx;G%rsPccKM532XMyiQ+p##je$QOAob*T;zfW4r(flh+rW|noR1TrU%Dt?`xl0(c#rBpHtA7U(8%C2CI($l|zP-'
    'p>>XG#f73bE+V{*7F2y)qE|FNBa@g-#OirTg~1LXkDy@odApWg3lOYa=d>x}L<udYkq?;R)s>ebP~k1cuf73h2x#(m49erkw8C+jz_>is9T-4098jhDS0Bh5'
    'Eeag1m(6Ka*53dq<z0JNRoYfYV9f80S<e_pX>8r-SbB3tFzDY>YVdbQ=K|G_r(%C+jB3*jYr;b{HRLBSJm|kfIVzb<yb(9xd2&G9ztjA06{VIu?uoR{Jz(%D'
    '2HA+t#X8~riPI0=qkv<(M~0VEyAln5ZZLB}mNe}PM!k$H$VZ8n)QpO>&Gc3(3k)Uxj6yBO%N-gE4qzMOCU)X7lvD`bn@)p(2c@ep?xC@PlMYYedMe*~;b&(g'
    '*)GzffQ$S-+x16Bm`q-$tcofq>sRIHCu>ng>PtpLlhL2EwP)KG2yGnR9caWLwQ+#xsl7brEAz#!jjJxSjcJ@K`Q;^eV08L7*)a=2(`kEhZ6x2n+j5OCn|ooD'
    '70k%YEm-4PhxW~@K%9Z)ieEZhsO18N%!z9ze|$pf4B>_YCz=Gr!)KG(&gjzk{Xwg5F2`-m>r!fEUpUA1lXw?dv5q3hLU{thU3`3s4AP2`=c#^@3^65WQHZU@'
    '54`T{5{IwqKy(e%Ug}(Ky|nJ}5JJCp)ho_M@VOG7>pxAIzXrjus)NjL{9GOf><+;J9n%<NNIp#P1G~`u=J|v`*tNj8-PM)MFO3jv6${H`kPOCcg-FVrri*J-'
    '-6yFtDImH(T|XR&pYJ>`M8rs4pBgpZxTh-Aac9SkeOkC)y?%AM+EI>&`Jr7kmG`xj*PTo&GQfv8w0v&Cgoqak_hibK^&iuoth5k%QA0n0L;28x<~KHyS}Z;y'
    '-Vr-WUwIplnG9qk%gppbpp(eW-(Dt#!i!Q?3KXU3Ivf;J+zII8dWCB!=MA*!XsBJhDg(~~R;C5EL(TKoNH)I)8rGq`<e7jxWpiBv!BTO<O<OzVG9#BVFRUIY'
    '3rrsfg}E_Jd>aR!0TzfKJC^{h{qC+|qVcWMjs%UDeJRMn2Wr-5`oP2ZGgc$=Ils@nSjwZalMQ<_&Se(RDu_fTiK2rj!0GhWFB(Ta9<cdtK0_zDZ%y(Ex<=Aa'
    '>ORLcK`&NWzxWy8-04G)$6))ke=|V*e+oaSK(DbX7qr?WNpz0dRFA0u(?(0mA1ay=!DdGOP>VmgoZTx=rUymnTXr17^FV8}i1rpT>O5;gqZFDWmFBv!{%3mS'
    '6mcCKoD7%y<(STqJk9Nk3OfV*O-km1OQM-010TqU<uJ#+=ft$MFH_<NxwGNLP^8mJ+BE~ZM%_-3RMHiX?>RBHh;<g@YlTif04*_71_V+tIMZ8(6I${+`&;55'
    'D3{N%E(?%L_tgSmy=`*+1#p?)_Q6I(GjD>v#)Phhqdg`?v`A9x<-^J^+CcX=dHQ^6mqN@Ezz&@3Zj%vJv@=%z^$9f+ub{(q7=p?!@;5FajXaiQw&@K!U)b>@'
    'me4>+Ls#Fa_JlRLiBR4_K(#xD8t}G1YPmyA(Ud}-R{c`AUT$iX5}z!H^*kovqq>5mGW+d#YrV2NH6{WFPp!RY&qdpXt+7^8mJL97+V@G_V@oWcN9mju{@M6i'
    'JX!^+<Qn**Fvc)-_JQ0UBk4i?a*=yuRZmY>aQmp#m%%p;G0xu|-bYjjL&ks{ictVka8;a|ddS8OI5D&eC5Xp!YOXeS5;rb%UDXE$P&9i|G~OXI`E*EXYbhZn'
    'Fw$%C%u=8E@55<1glAByV&#?0)_l30nvA@{Y~MYpbdcs<)ewSAyH(6~=c)GOmLAHf+zS|q;`HK3lMzmIiVLs1Nky%sORJU|9Pn1R&S!VK)=>WXR&lddUT*b6'
    'yuW#25fMB^{J5!K3|kc!;SQ|4Q`Vkg%I=5h+s90VIP+XC5WoS#<&!TB(Z7<#!m$w1&RBydE6DPS<a%<yYJZ%T@uFk4>YL*@McG-%zHSToc$t_6+EV8pMQVx)'
    '-CA(~Ka!3szWNPpRJXKeHo2>=A%|f#8ZO3UziNacU#Dqa6XDj+n~bKYWjl5Gr%pSn{rgzhbpIy|J$C8XKKTm%EB<Re;#Tc(J^~lSyuSNYkzv)uclkO!c5rhi'
    'DPc?OC-Bsq1|&y7q<M~sb`iYpH~H^ssxbHXKYur|-`n@#51yLGaLUg8p|TjHcbQ4jwfl}#4K|pf`y%Phe2A9T2I`!0^QofjlT<F}6wK098wTo!%wFuad@mx{'
    'cG||MvQ&!e+5ewobrj?xyaetVyuW70w(;ZRp%seHs_LgTRfgP+DGa!N-z@N~oHGM(OQQ$<WkGg1y@J2mfL!Rr6ATW{EqZDlz#-d?M1Ga+-p&ZBZ}pbs9oIEw'
    'L95&WJ3&4%$9?RBq9?VL2%Zl-FRB^O_l08zg0L}`TiAF}M5oc+<B`0b>~zYIIC%L^gbA`3S90qQi&M?at|@HNw@4b+?!o$&0E_1vvTA6gjd2_mLF(RRYfDh%'
    'nLiJTu|^`2JpuX#rSzrM<fk)7uo}vJJRbiVZ1Q&bc!nZu!JwP^S0ir9E@00akgrKJGDhHdSl1E55&eKUC0-;S%dI__3=$0im%8&R)gcA}p^lZ!M%u!RZoXG8'
    'Qrwf|Rlaq_+u~aK`w~d)#hbKpH7a%amEo0P*AgcIlDU91n|`fJD>L9Z$3cR0WJc-9O`l;X3)&j4WR2y;YH#JzQgzZo$zw;9V&`ZH@hOYhE$Zk1+;;}{ENTT?'
    'bBy6nr@%Vlfb9_Rwj1<~THE<ldOnu`*WS%i3-ZfT!>7uIDQ!p56T*0_9R{QQBl|t6bdFtbxhC5JY;RB_3kdG$<(1>WbVNB30~}lH!igMietAa{07UM_pHSV#'
    'RXzX0%wlC%a+<Jt>~9Vhrj6$bLrt|bBAA^2fuYJOHA*yJ&N@6erN$<8j1gM~G>s}vD*-5xUiZIIR50F0^*lDq-E-M^CE0(sC&<bYu2CRU3;ebTg?&w(cb%Oz'
    'HxXgQ`gQA$HN}Diy-{gvXQoxx@xoh<ogd<tH*r_-X~gP!R2=NNKRFllppY@4Ty*48%8&KUxRoVoz-gJ(IeiK`rS?0-e4HBdw@AurvIsD9?ZQ&n${7v10xbbm'
    '*<*CG1FfDM<D<~g@dvhbfDq0n7SEK>r${g494sIt^iPihoGz={4w^XpCa}}eYpn?D*ea9&z8`s+?_QD{KaPPZzS(?RTF*{I^#TZtPIj(iX>oIeNBX$X#m*lk'
    'g#6yYyhgH==)0)$h;g9rOvZ%>)TrQgRVy9k9#ZI64}i<8?@>%-4(zi*td#2npH<A4@{3Fy9)hSO6Bbng*uiIuu;yf(nT69y19MJsWCOp(aG(8Km{3Nq4Ul!J'
    'fkB1;?}oX4*!5(xEUW9XCCPG#2iz$Iht9F(Rr6Abm{#tzPxl+F7kdvMDZGH2|MByHjmt##_j8cezBQ;nA+|)@fk}A!=7=pY2LpSN%YT5uzj<5*J1yN|Cxl6X'
    'V`Q{R2?K>y&a8Hv6|Gg%`{@#}PqQ{J{^5JF6=n3!>X*AoGN}__zu*UjuBzrj&&SzGWB&uuYa2tHv9kquf?!P`1O~)I3y_r6XuNIZG}}%dxl2x0h3PhiAqBUl'
    'L?j{kbRw1CkeJx9V~2{2Q&=4v0frv_?w;TOzBa(qDUsmDr0xj_jnFbIb4-pbj>ckWNTZ#`>nU?x8S7Dz=0m^W&3P!o4pHNsjFK&kr6y)hl9M_wSj7jC+G%A`'
    '(&QU#!Iy-Lt9j)<NGvV?g^x0Q8|dusTP2~0vL%buSI*BB*#It4;K5A;ok9Zg13p#a{IJJ~h+KoN9&U03mH1^ICH|5eLbHYgG!-)ZuN@EZ?HcH(FVNW)lEUK{'
    '0?40;G$_usO6E5uK1B0+WX=LYFM=qoc=rCT!09y7))UO{oP)?IrU=IYsC}jECv82Wd&!ZwJ#N(Ayz`iQBX8Df)u2#3{=NX6_ET~M%`TX1@mEnmy5UeH0iRX8'
    '(Q~4FrG|48syN^ShUu{=zs%l>4+LuCn9;JzgKA(!Z`q3+5JC;Y7yeBCJ+ZQM2ElD{^tKw9)X!0F@s4X`pc;}yjRlk-*>HPNCMNMtTlRiq_RqKLjh@YXfuJL|'
    'UWKj(JCE$2N|sS-{!O03J7v#JGa0a)bVC&TD;5tcwq|JOM-*_<e59BB=?Zo_=;Bh&)_aRT)DmXfj1wO!4_`~BF5MT;7czkJ>BtvdnePvk2`npaR*0BhPZ`*v'
    'ujBR3n30NR$cWaQb;)anaF`|`0P^zceStAwki2>x5~=mx*c@MNz%-+d<HLe^jNaLJ19B8a@(<W<;jy0RqFwymoX)?WX<|wJI?CVaVT9%=Hvl2Jd~lEn=Z3AC'
    'yza~pa%G5a2DF&AayfnFGuIKV>6p1iH$=Hu*MwSP+6R%V5LaaL^#|Uik$R1V-h)w=XkQX}_@&#ShwlmnXa*uU`aSkedn^U+74URzmPref&UCgrU+)fD0RYv9'
    'w&KHDMW!~d9<c=~IST?hCq%a_mMFEwT>8MJB%h~2{a3Ypmp}-t`~JTL6IA>|URnU<46QnK`MI3x!@-bL5q1sdtZmy#!V<X@Zf>b@I?a!ZjtsE{n}an*@Ql;;'
    '1`PH~F$FdiiP}5^#O_w>YM%z<r(y%7O3hVYx8*QsGXBcCIxZ<(YI+jml|F~9(*XsHA!xJxAMoYmu!{?T199bLTzsVNtaXdsF|*oVt_UPQB_WP_yYx1ff$`!T'
    'H&#~7wcL0+*0%kx)esgo%gAY2KyRz-_blMZ31{+Ki~tU!Z0er<2un*;bJ16oPTE1eFNy>bZZG30sj2yZWypwFtyZ3y*tXYIf7T)n@`}~e1reo06t1#AZt~1<'
    'JJN-UWVMFhkQuN{sJ`q%5Bhp$6rdQB=)}B%c&%5Zs*1K?{P0lTs)|)J;fgr|pk<m60m97IU#ak|s3e-D(X&pmY$cWc*b)I*h|6^HrRwvg5i+3q<c~X|a->l>'
    'z9x17hj<2z&Tm91eT>~5Nc&u1=wNjNp1ECH`;h7=E=M=Tz?jFsVVdk?D$XYmt{;Sf!$;%d-F5*0_+Mf*s^Z5)En_atB9L@gnIC2GJmC}}2Fdd`JtLj@!(PvW'
    'tmL9Y2paICZuOkl12_6UYbe`3%S52CCrOg*m_}M+&)<V~2kN65?Yvy8h_tOZ#i8&)C4^o=44sT-10Ws7gmjob;jrc{TvdbfllY%l8;wfp2E7*paCcRkX)4(y'
    '!!H4ULvCk(i%r3XZYlO{3?oJfo*UZInDvb6&7iW%Agi!mBIp*i#(eLa%Mn6f8y&@$fZjmh`n5W#EcnC`iYiR*KAX~~J+t0dQV|^hkjtbZ#rztLz=UIW%49-~'
    'jh5d?VC98I_{8|~oqFF+>k3&iQJIZ>otG8Ya!bE|PGiM)CzwFD@kVG*NjJ-hW=4N=+>R9hmdoY;ITe$5#9m#6HGns_6#TSb5Up5fAjfoBT9qx;(~YT^`)h2T'
    '7R(U!Py22vofwIIcvGkxO?GR_VSee*ZKB)hC5_4XpUl~=oHfQeuWOP*0pef8C0>@OUVJ>lvR=GIxYDjlI4pXgbSdodGk@u&sIPMg<sc(x6R&_ium3O{R2tVy'
    '>$JcEyfahL)z6-u)PGsX1q<!8#*d=ve_J)<F8@w@f2)MCXt`hJ<fNL(bTi#`4E5t3pT+fdUzQy(f(;Z`Oy5Q|g!B(d_S;>fPxquY-zZ*gB?4af^@!o-nO4Wl'
    'uyI;?`)m=8uFeojauaT^2v%$cHxDA$iWpkrTw|dqnm!1)-CWpgVg$0UjVZ=#_rso1ziKVFA5gcpbd&7M_0%)d5p*&h&7XlrR#p!W;7NnJ9?vgN9XKr{Ft3sZ'
    'k}(35xLXyuPkQkcFMXbU{g!`=JZHfj6ETN@i!BZ<Qp0Kj_&kWJHre8&d!Rf&U4yzX;nj5M0C8^1=k6JbiB|34BCuqY8^#9PIkgGrYtJ7Hkff4z4QKA3aj%A~'
    'u&vga);;=I(w|IgG3uHZ-e~AZ^h~LO2b&4xU{uMl-=AMPIL{r1VA3~JumR+r9p#%NNFS}mxC-Hyuub8x@9&2G^j=<&{j)O<YH)hqgUaEG8N+Fv+vsG<aQ2oK'
    'bf^JO>X3{jP(eL_{Wo`r^r4zgdI25VunoZqp=j{RH*l{JK2KRThI*%FqTHIB4X9bc38MYPZKD=Bk_x0~vIp#u<2slFvV(+WSYad1Gq=TJFSNIrr_fEh*_01)'
    'ax~=#a4pyMk*S5;a~$y5q5-RtdIs;b3y7*i)IDv{dw+x9v+$gqhfCB=4A)|PzG^vxIWk5xIOol^R$R((<{q(dTC+Q)5lJfG4W>dqH-*vwh#H^_Rm)xcX_*3G'
    'XOiGhs1XURyB`S!2CBOa1-}pc71RA!p~kN^66`lkm%Bbic3qySzOaZo+-1ttJ4OlV@GvUEG_Nm#`qJ7NJ|c>UbnuF@e7$81_&EgsorF25<-K=iLbY}6kNnm|'
    'k?#e47~&X4^6OE0?Ywmuu{MAw0yz%VYDdh56V0ZYjp9r408c20kAv`Uk6x(U0kPqb3(0nB$4MIN{CpsIV=_}}I9@5weFtZA(eDU@hCw8EVi@bClR*>Nf`{tN'
    'z<mp-1T;SrWceIMEf=t6G2T#@niFV6POmJ>yM3*?Q6hHfxA>Ww@<FBtH+f{HEyiNlm0L%h-nbI+oIOk^mX<3oFQE)-?lg|W1QDyu351ZNdgMcI0t5W;rAu_*'
    'w2B@T(eso(MdU5fJR6;+Z9~YH$VH(oKa!}my9~$y9DRkw&CBUTr+4V*mpjuPfGqi|uI?L{^9)@DI(tt)5o@9ncY&1mIQ5|y3z!2-j_CD%weX@to4(~Sjt_IU'
    '#3--kydC7%vB_@>4hIsF-l8e-icxREOR{M>%m4x8smEULRGTWBa4ZoCpC*oi<-v~a{`0P3xGzU-ZFLNd#;`RoltU~5NR=IaUH~|#cfp}cR|6rlY6>|8q|n1g'
    'h%zUd>JG0p=-eE$3us-aiiq6t78slRJ5KfRl@##07G!8d7MT%8PKB$YYth)?YNek0uEcr0{g3Yjj(<Xxv=Ryr%o;pdpCGM-M0@GsusKgw7vs`QCf|R=KITyD'
    'i*f$@Ar^OKOxD5-O?&LPOLt@`3_17iCuVP1XTJo)0}f%aw!BE~JVJr+X{BK9OdAc!)@uR1)Tx2|;jX(TWM~n(y*o!kewd{lMj4J=O^wnbxz?G$UF;wun5);e'
    '>hePrqK&EmY9;hd1kT@mbmpK3e+U$OT3dipixF?r4sKkZvMGj=wzOo0#A?dk1@pjq^YK&fOk)!e+=Lu_x`k$drj@wGeZ<7|11&F&5AW!DDV&BTJ0koRYhUnK'
    '3W5R`I)^z(HB_DdlpYEkpcxECc2y0hSVnqU02TGd@7)kdoA~}+qy*h3ZO+*FdbSB|ztk0u1x`&(H9k~-{Ics1ZwXSM<}1z2!#ARQYS;WOX9$aAzQ0-F9I=P_'
    'zQlDP#P@zp_D9)k`OfPG6&-Ld#c=~O>up;j{FK58FE4&#pP_*3M#;bUv-~2T&4zX0>|fj~qu)tN<3vSAYu&J6rVd4a8uAr0(+PKvKFT|~%y;sbI+FvYEUK0J'
    'bANN!0gNPeX^e#gkBH3YeClN~alwN&+2xJ0@~tIhhtnR(moXSpn%^oJ89kuy!uPM(uv|fc3%W9!>j&{A4p1j;OgFw<kFY=$Vxte_H%_}sXbcFYwVN@xhE^|1'
    'f=p~Pgd;yjtRf5?E?c`WK_nXSXll-&+M^}-H3N9wzqG3{=R-SxfP99|u9Zh9t+J>aG=^a^Ps{3#P8L1v<U!5T`NZwhPzN$cF{&H|*OS%^1Y*{>KWu!-qU~ri'
    '-18dwhCeLDppd20-Nf!J_58VbqTqF`QB^i3^Phc6rP=NEVT4WJ4Q8rX90VDZq+c#ni}AC*<lJ<YLt{k^C)))qB$~ZRW0P7KGDeW&N#&7(JjFstfUXC%JzDTh'
    'Z4$ukJdU&(-OU2QsfpJ;+)AL|$S~?EU<Hb3@QyVwNA3X479*@At*>XO<boB*QIH;*CL;Qau6x5ukHi`9a;?e9{+pN#LW)F^1#iEr8xiifShv+cVN7oxuD{Nq'
    'sl(AI#TRK~>Z#oYAsy9|E4xMP(n=ozHXPc|xSa(OdAh_grzmaTOS^=GhN`6tC38ZCIIt6E`<6=i-3^4Q-!BSW<-tt&Vu&+F8GY&^V4JM!3|b~90{|3(WeEHi'
    'j`?jp9+ew-ebbj$J$x{JVF2Fok8v5z`5Whc@-i&`_NkeBTaeItJozlI#b@LS_=VyUWB3;N=&JHy3kr5VATg2s4~@THjttzuJ$W$#8A=&)#GsIVM?TQHDj2LG'
    '6ciKhZ5rVjWc|qO&FfhZVFZcnv+}z4KUsWfBoj(bfXYZzn_)m-+1|)~F+1ry6)F3BIR`6b<Y@h!rS5?9^+Xb0bA{I4rEae_A?@0mf2LF2BASu5Z2'
)
_GUARD_AES_KEY='81dtSqKvkjVbUfqBdBoK2WeJgNDf+9bUcOanotkh/mU='
_GUARD_SIGNATURE='MEUCICRksekLeHLQC5dmR0zl0vNswqt4Ave9m3vuf4QF0zOiAiEAyArr7edL65D1vJZCJCOixsda0UXfpdSAKNFdoAf5Z+g='
_GUARD_PUBLIC_KEY='MFkwEwYHKoZIzj0CAQYIKoZIzj0DAQcDQgAEZYnRiLB5soes4CAA77R6P0TzbZsMAPPj1gk6o518Fb3dxcknPZS2uCKtbzguIpi/csVr7VJre9DWM+wBgCDyQg=='
_GUARD_PYTHONS = ((3, 8), (3, 10))
_GUARD_DOMAIN = b'miaobo-python-runtime/v1/zhuiju\x00'


def _open_guard():
    try:
        from Crypto.Cipher import AES
        from Crypto.Hash import SHA256
        from Crypto.PublicKey import ECC
        from Crypto.Signature import DSS
    except ImportError as failure:
        raise RuntimeError("宿主 Python 缺少 PyCryptodome，无法校验加密载荷") from failure
    try:
        envelope = _guard_b64.b85decode(_DATA)
        public_key = ECC.import_key(_guard_b64.b64decode(_GUARD_PUBLIC_KEY))
        DSS.new(public_key, "fips-186-3", encoding="der").verify(
            SHA256.new(_GUARD_DOMAIN + envelope), _guard_b64.b64decode(_GUARD_SIGNATURE))
        cipher = AES.new(_guard_b64.b64decode(_GUARD_AES_KEY), AES.MODE_GCM, nonce=envelope[:12])
        cipher.update(_GUARD_DOMAIN)
        payload = cipher.decrypt_and_verify(envelope[12:-16], envelope[-16:])
        if _guard_hash.sha256(payload).hexdigest() != _SHA:
            raise ValueError("payload digest")
        return payload
    except (ValueError, TypeError, IndexError) as failure:
        raise RuntimeError("Guard 校验失败，请替换为完整的发布版 PY 文件") from failure


def _guard_code():
    import marshal
    from importlib.util import MAGIC_NUMBER
    from types import CodeType
    version = _guard_sys.version_info[:2]
    if _guard_sys.implementation.name != "cpython" or version not in _GUARD_PYTHONS:
        raise RuntimeError("当前载荷支持 CPython 3.8、3.10，请使用兼容的 TV Python 内核")
    with _guard_zip.ZipFile(_guard_io.BytesIO(_open_guard())) as archive:
        data = archive.read("guard/%d.%d/tv.bin" % version)
    if data[:4] != MAGIC_NUMBER:
        raise RuntimeError("字节码与当前 Python 不兼容")
    code = marshal.loads(data[4:])
    if not isinstance(code, CodeType):
        raise RuntimeError("字节码载荷格式错误")
    return code


exec(_guard_code(), globals())
