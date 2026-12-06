# coding=utf-8
# AES-256-GCM + ECDSA-P256 + CPython 3.8/3.10 混淆字节码单文件封装版
import base64 as _guard_b64
import hashlib as _guard_hash
import io as _guard_io
import sys as _guard_sys
import zipfile as _guard_zip

_SHA='7b43fdc5428c3e624c6f3410883da039920a707a264c48a836ec42d3976ebf76'
_DATA=(
    'K|$!NBJEz(!usdz_PY;3o%0M61U(XvSI6*n7tW;+Xib5wuV0{^RgEE=U1z}c9o7i=U+w)~k}&I#H<Gm+gqGQj+Wd9nwstfw?M6Svx(0SE`77^@*v{MIBN#||'
    'PBNWR@29W2j4mqu8%m5$F)c5p71ie3^3|QhsPuT8w(0-shC2OfPj~%+$IjI0B`J;IR#5u41+vd*e~qi-+#B4b4`S1V<AT=^%yMMD;@vVP#N+xs=8HvCl?aqp'
    'RN)&>q|e1YT4}TZtK{Q0RY@Q29=|jvr|d8U!ZfFQlC%=cN?94svO`vh%Kc6U+!q@lV|vZ~cJO}qZUrUC<J=Hz7X1{EKrU(E5Z(#PK&sk-q?VWY`lJ8$n;r&G'
    'n<q!zMEL(Sw*BL@_=TUWqU-6}lhp2aVxFuslTsdFv_LFXeDQycPwI1MCkq6{gM*+Z<lBZq$544OJ&QJAEh<cRGvE(Z906hUgxBqphneoY<b@(PiBNR;fLr;4'
    'oqh{P@wesO%2`Vd95xYc7#fyR+6Qu;ghSoRTCm6@fK$_hM>)V-zY=)sSPhp@vSsWzs!RfTR{hAZA96UECU%S3f0@hIc|+47gZ$u=+k)db01`DK7Pn%WCjxAO'
    'AX#3udh#If6=$bp$QauC_Zzby9~qK#R#Z8e3Z%}U+p2QB|IbSNTv{_?z=mjpX|YME`h#I2ruiNFuG7Iq>bgL}q)VYTs^gF7Fetnu)98K~(pFzPqKGZ)K6U>&'
    '*_5g);6-!bHpy(b3PJDH9kO?e(YQ*jn%3mMQULdzA*RBJv4Wn;)1N^$5oGM=+z{2aPHWM%ujtUfw{=?&t{&1Bs%2>#KUzQ>ZOq4U%Xv&_pzSo7o^9rTl@$Jf'
    'DultTjFV2kpvxVjxyv`<EzXJx^&2hMaOi4fhXHKO$|VXWqp#}J#=DaEs?j9XFgqq_>17w_)XpF@H948O!WDo<Is`vyPZ#!oQ}N%ApeSr($R>#iRJ)s{5tNN5'
    'iU_uJC9S?M*kZLZjUwZb)BWiCZ^bs|2B|=RelkrK3$tJZDmFEn+5t|K&Z6%W?h19k%qDPxfcMiB7!OT|WAV{|Mkz>Uy(TN<_s^xumxrLdw#=7U{6uhJuo5S}'
    '5M5b^CCH+6vmo@|RgQE`Q_YF`EB%A<yCPVuqhlrg5_=Yyt0V^Dt!-rzkLpLBAUDdgOP35CE%jtl$yXy!FMJhq6Q23G(mtUd7MGYid<j-8RoB%f&F=^-8<}ee'
    'tRxnDW+Y(SI(z+4o+tscn9mXS4`)CZ_s~^=qsC%XHHbP*R_Q-B792SZ)BC?K&6rfN9;R^|^K>|-A7_H2?GByKy?~dP+!7icHk7-d5d+QUSL;(7!cF<2C_9}h'
    'Dj8~`n0?GhfyfvWp1O+lXna~tJtH4+n?dXNx68;2^Llea0R^va_~BryirV8t^-|wM6wL0dpDq#&X8rSeq4u3QR0!|>-HX;4L6|2?eqB_qJLp25tA?Ft%&av>'
    '<y5SOKY~y<crP|mX?IWNW=|H3qu=)bS{#8Hg@o&!X#@jaKh1ke>;AY_3vicU8jtfh9%r5}@i;P&<ApV65i0c0+>d?lXJw4kHQMmLc1%s1&HJ*3R8i*=T$;0='
    'Duruh?Q%*ovkM`it0mR?5VA-72>SVygY6>bDYDdYJPjGPAE~1#dE)4DBfLp^`vfp24fSx0Fb^8IavM+NhLNnw*}r8H?Zm*Q=}jHn;;{X9(mmW2rRz=i)ynSl'
    '?koc5sA|$^PRb!A8f&&wM;ilk<YaUg_u}H+3~~lvzn~y#==XxoFEtQ5GYNMWh)!SK9;R*r>I-v<yhZNuFZfCD#Zyz3O#A5i`7sU8I17q*P*<)O&YhKwy1X%g'
    'DZXx^@H9w?|2%Fg56DHVP5)}?-P#s=y}9oM-4Jj|J<X&%yQ8Hx_!g$>Vrt=Ht+OFay*J53Df#E7DwbzzE9;tac@q@+E){1qbfo26Nz#da6!FK_JY>yGKII*;'
    '9-IkvCQ;+y+)KH;R*MV3aKv&x?Llo$DDKkwC$Xvx90QAurTw6w6tu>fb>TKufibw@DIDSc-wPx(z5N$Wsr_0$+{ty^(r4s|rxYqFFB7}UZ2keB<oF)m=5Tcj'
    'HxL_M3SXTAy1m7lMl2Yi;Y{ukTRtkG-54eP^x9P~Hi~>wi$&W|W4P2cc?9sog!WK*-9k^B;8EY3f8-z`!E~Zf3bGqL)3dDBeM2)P$6T1CRu~rWJd^pye_e$?'
    'OoPeVG`S``Q;%7zP~Hh_?RudlTOsFR^O>eMPA4T6#9xLta#v%TkprZbNSyQ>M4`f~8+~<<!{@K1?f*L24k?!G+*X9T{5bGIaPKc}0)}`kY{WJIppw3(j>!VI'
    'oJ_#^nc=M)f&Azv;w9*fdODk7C|6MhTnIP{&_QqPcPmp#*W#A7__wCBo0Vp{Ue4{}km`@(yn$E8TXM>aTWJ65W}lsq#(2f{4f4u|%G!H#H`Jk#W^-Y)$}!mU'
    'vWlQ|Y52(O6+&1Vs1n5?fhpWCm&*DH&&R>TT~`H+hjG2TUI3qC!Hvgp-><v%KXLoxk`8~|yU>8KB3Sf5uC&CEe0qwi=|&8&NkYGkMDh#?GdqKiwvZ6DyDppg'
    ';ZotU=YGwvTpXV-`=6Z!aM(iygsGs`XyycOx7Di1hTp;2&;iKEf#{%j1(Xj1KWWu7*fy}@3yj{5N(p$)K9tm!;E7!@Y-xyHJvA<rxrf5G#%geM?t~uPb^yEJ'
    'YC<CDJ&wZg0w{p})+G*j<BoE5D70WrOpE9TZL}^q9_tV+m03-?6SO_xjOp6zBB|trIOxfc9v11u&D*55`W>V%W2fT6c<kkM_#~Q=`!s?-0RYs>_@Dx4eulhA'
    'kci1|Oc_I<bgXF7{T6_fle(VsaSlOdIEUSQ7eD0`h7k(=-UG|7{4^rvhnoxd9q_+_@I<X+z?0IFlP&r1+xY&RLm%Zwcm5Eu$$`Y?2jSi(*`xx4#OkET3?Tj4'
    'v|KWJx3;2YTx*-#>n$jHzh`_7zV_yHzclP$(lDa~5Yl0enZ)YU*MKAXp0#Riqx|xKA!PH(B#QN4#@Xr(Xd<sfaNH=0s`Ncuk{WfIV^X#cIebkX_$IXWGE=LE'
    'tc0%ARx*Fx!#e81GV*0MIC%!pS)a|H%xixG)%{{a`*O79X0eM1!{Jt9y2u5%?l%TR=JBdRxu|R3p$)a20QxWVdH@8o@D5Agd@G8<9iI|vn@8|hLrXBxSwry;'
    'OyQouP(#HWsggfqgG+N3$g9cklY?{GRogM}f0FO5^P7vntf@vUD~sg5#BJGdgx_u}mTr@3Cl(LY--^c)&B6uV_7QMYr`gW6H+v*H%B8&d*OMgcD<ZGJN3znQ'
    '$%qTr`%vroZ{3+QSh5ETxl(h~VYRPf-+fbU-EE&Xj;+!r<@OYjbU!VqZC6JSI64DgrOvwp`gQ?J>nGDYfur^d-hy!VP8Ll$psZfxdv5Qcq_nci#M?973rurr'
    'gKONIpgUaF+@7X}{M7Gk)zJkTNtC!$c^#MgdfV!?!5H?#?b>79Ue}oa;TAPJTU|>0(>8I6<yb6=liU%sYqMlA<*)wxbq4AS&<}SdUsU^~(f|{;ZvI+K(C&+4'
    'BJUP3d!A}7qQo;vwqRDo?P-rvoix-idFO(65(Dn=Hd6H0p+xvpsQUkGShTl$sF7-__xm}PIFeaGB5ZuYs&k}KOmAD2-fAV207t8N4pKh$hxpI)RTfD-0whT_'
    'CEx&DagZqX05*{1pSV`m>>!WH!6T)Y?J@yX#1H&)Awyb>dI<G^u{-MXk~zEXv`45D*R}!i^n6cfWUx-&G9!`nM6^{m0)?7ucrs6hxa+2V8|V;tE6_w;Be5%o'
    'Y&%F=iTb$9qN^tYoCF%$YU>{Mw}Xj+r}`!IKT_STP&A!EII6xZ(k9W?b;P2v2SQWVt=UVu|9OM4h3C=xRyDudo&<7Z!TiTRO6{)*F?M?Ii?;e4BVy1&fZzat'
    'lhKBYNgDGjcy3nm1IG9G+XajGeK`IvDx5G{HL*;d>5U|(1t3pMl%m}mR8=ff9x<l<27$aJZ`BE_nU}{R)Onw+i*t=UQlbSt;8#=0J{pvA6`kwxsQ9<B%MaYT'
    '6qJQAv?Pi<b`FKoT!Ntdfjj9i);;<#ylFQ}VE@+r+Am$>DH@fG<Z^<lU*uPQP`)mq*D(=~8k7$jm~ASp=+$CJGoqvn`H+~yNcDYse=_mf$MLq=zn8TpGI$I!'
    'h(<5$K8UBxO}Bcys#;l5!SPOCveA54!=<Bc#qcjzUojz{Wc^h0|JD5ygGS*a$ZUk_eMM2U#dg9QV4AcM%+;>EV)vnieddUTy;N6O!+r$i8KxFCR#<N|OAxc0'
    '+mV6)>^9DMtOpB!cjh2K_LG@lmVZnL3R~ShT@olsRi(7l)?yIGv?;>a=OQ@}zP)M4BMadH)-GCAy*zQ0$P_BG(m0urR4zvI=A=y=n;JzLLaKc+Km||?5taiL'
    '=E)`iCZOeFRn&e!7B!F4sF6dMGJ#x>@8OL=Xm@UK+9%>9yaeDz$sLay#9KGw*OWUOJiV{cL6^`tB?}HEi`c0)5Z)OJ4fCxL?C_whJNz42;?q2~2rH$AI(mzU'
    '+MQ3f&c))qG18%Lb_5ThRGs9QM>8SCJ{Chu^DnFTJ`*5`TV2#>z(apI9395LR9=qembBP=l{o1HkG7rMV)F;Jit^pHq(DrtOc-V5YY55S@af?y$-rF1M^R0b'
    's#ImayB!yT8$C@LuJICUi}L>4)OsFbA(woqN|J?(U|>=*sNUNhl)8P>U9F59OVcdxtGVTTcxGS|H6NsKSBsLkHr~f!2f^F~aJN-JVkL1gQmU4&CE_@f8wU%t'
    '5!^kXHqi^@mpVbsnTruMIx5Q@Zwh;&HU7kLJVTdQabTjf&Yq6y8UATMjxtp2Y)ewlJJf}W@++oZ;H8iA@oI6w;@(csdS=SEk1-9~y-v|dBbrIARrQyHkcZ7='
    'tC|}OgdJ8abD}4Y+n?Q3V&2*4AKasWG6MlZhscAM^V$8=$Y=VJ8<wr}b(mS-XG*oD7oyJQX3r<tsTZFas4`Z67Ej_SdkYy#xac;V<4|;TMfTIc!S2!(;SQt6'
    'qSrDpy3oTj5d}~dgjJRqCu8aHrP3L!J{mRTby$++xcRKr?ac1YQCiJ@r<~iHKWRo3w!k(#Ch-Ma?Vs>)X7#MRtP<YX%zQ_%#Rbh^d<`d{QE=r|yV`}PMe@n+'
    'TYo8bq**#>!t_82N4(#xVOy$|*YXX7fGQ}KhsBe7v_-hQ0ClvL*1A6mM`EGL7);V5%X$&9<D1kRLko%1$8^-w-fc2!H&{__bUt?4sN>IpSr-T8*Z23746vUM'
    'p*&(^!+G{`^z-@B6A!nja1jJ32`3btJG<N<jz?OuH$F5Hof|7{d@U#p5lPfwlVW1T650M<zXa2~A4!%9ZINJ=cl-QM<Iu-`*zU)V@*-3<1x3nOj7Qw~VP=E*'
    'h-E1%`Wz<$nvz<A$piIs3|DRfqk>);{Z!<-@#Q#3Jf;LTe!`#d*RxeGW@3D{(gy&WhZoYBb7Sk@-E<PWHr%1HJ)G(rTU&75O3zY`YR2Uv#5x!4O3nF|R#@E('
    '?nfQa9exI;6t#wZHo!$AVa^kGhW(p3^J(~e2JsNb^E`>S#APP)>b8Ck?xLi|u^Js9Te*Yqcwx@g?Td;ZxWmCVQHJyUobbHLm|I!1;yrJMEX;&YII)Nj%zuls'
    '5~>=H1|(hei{+SCze3oGW1|^fCF1*Gm1)zPm|y$gpEMt85@yA*G5U5<o{ZLcEeVu!tp-1i)SWjA=LWH;d$)(ulV2xlIdRc+f1Nr(kVq&d+4mxsZVDVlzdjbD'
    '94sjf-cCVf>;-t1AM4cxiAvt-?bTw(=rOaUFEH`JAO{S_C(3?#07E)mTCr4A93C)QP4GMoUv07cQK;lSzHif)WSb~V*>3vpBt#s+-(GqjV&D|#T%2zV{*H*K'
    'T?kfDlC}U?HN2zL<p6KGm@FgahvHB4Yn>q(p}O+nE57muZ8D<&ptz%$p?K!@j)I~6iITx#5L#x89lx|Zo1VN5E=g%Ht@G<Lw~?_UojUOqb7h!oC|K>r?tC`L'
    'Z@7=hl8<u9S6a1te==MTw7Nw6sCKy*#{pcGl~z&-#>WldWV0=fM{UNe3gxo6rg>i)ZR8$)EYJaY-qb;gfw)!!xq4z~bx;`Q+>=&DX2LWo;TlZWov<JfzK1GI'
    'cmFlk+x?4rYOduoS`Z4eI%#9fLOpFasoIn$O;{qYCCL}qGm)8Lq)JHB=KywrYN#CEN8Hb}t@bxVl^j(H=ab%<*5c#5o?e;I#`%%Wx6v+jYPi1Gj1i-SsR8-I'
    'Py$J}5ST4OruvyoK?#sNqU#r4H)(J2laX14(M_Mj_M^EM{X!ugb>S|kX%QrERUf{_S`6S<Q;L1qs6aGEb$ny%IV5QD37oiQ|2`RalDKw@&97RdNrLf(oI#R$'
    'PCyJ(i`7@vb8T}(&ZB#L@Ly>7XWeJ2-u8S7i3>*Rl(@1`{VWlCLnh<85x2_f?Q=^}HP_3;v8G@txix^|7j>MYdr%KR4k~!`!{fi=%#C7>JmNQ4_Msm`-(Qfo'
    'Xy;-GRI~F+E69_2#d6d>dP(--gk*X;DAlC)%JGQ(%_g*YLd%ShIWuE~3yvScj`0k|Wxd=vwUOk)w;_Fu^cODK8&C4$G4-p1+;40Cz-Fiy&1Yq;H$Nm~z4WPU'
    'K`&uLr9p*%PX!j6InJBfU~I*E*G5aUs=;UjaWab?yx%0qQ!hu)448p@)Kk}TNQ&~C7I6rEgJCYGcUY!wlC?zQ9}{$0G0MC4_@B})3tOz_c=#0HvS$JsKmgDQ'
    'ljOjm;rV>LY0aYJjj!(GuQ3qxlyll~9@tr9P%0EkzYMZQ183?<u>oaZdL6!q`|3d)i#MGeJ{e0lA!t~LmYPgQrvn|5sF8c)ttM|)Lh{}*NMK#eoCD2b7G^rO'
    'amQ(~2-2R}jvzqDLdI8jJ$jZq9PttaZlw8pXdj;-#B>4ow=UErYFUzqr4XP2aud}t+v%q}XOq;Aa18-yDqf~0COko~IW{DStddZ^&G|TBM*_HyL(m>@i_jW<'
    'mQTT7n`|R51t5O%fdmzD?kPjM_>({bYUf|{;*tIaHMclSFpO3@ldxUTy^oN+QdodqM5CWj)QwWu|I2H33zPXH0VyLPJGbc{D8IY2Z#|FRLn-;%{kXtjuuPKi'
    'ZFpJV<!@xx?P#8_7v2q*%?A^LQBhl%7;E*xW;F_G#RNbToU=-m=_vtIY+2GMRe^->kjVyXH3-1>!IEt|*5hNSp*i8`bNh2V#exk1&Az#E8e{5vFy4(%1$Bs-'
    'B58SaBRn%4X=X7(40$?%2a-)x`<)9nO~4onZRxBo7%i<4rhi*61trk=QQTQ2@uvZEwSCvFb!Rk<L=~Had{J4WgaqslTY9=ALEH9x;!NqJqjna+C66jc+PGn$'
    '6)^OTps1h*u{BS%p0L$BR2G#(gP<`I^;zea(!&@0fn1t?QPQT}6Z9!rf-@Z1B3~)nIh!^mNc8X}W5$Uh`-GSv$<R9}0K<>;)wfwZhZXxE3=CTbNHD_sB&UA!'
    'o!%BwqctG)9{(t<ZgwpUKJPAcsyUx?fR@$fKgui%nakEE46=Y;4!_#0&f{z%Vs@?E^_ST4!<6n0j6qZlm-aSv#giyjA%IAaKRZZyRI1Ha@m`U85%(b+)c&q!'
    'x}_{xQIaSj*j|Fz)rzKJtP;&ChJ<%m3mbvniq%Z~=kPp~&G9n;^GG~?*}jJz#X_%O%0=r{b&$4pG)XZ;--0rTcK|Z2F-*UL-k_lVurX^hTqY)a-^E%eT_5j?'
    'LeW(gR(LMs4Hx;7Lr`Y6V{g15OT0Kch%Tvn@*#A2pHS%Sz149q3!YtLurQzHl5OiJnFNiB_n)amn|!svWH5#mV@35hy8iAP*Ok33Txs~9w5c-pX}ewyJq8U7'
    'uIne)l6)2-ZxkQBct#ftrv|@AG?HCvE_D^Dh%PT=&-6Wdi}sIY!$_>Kv4god2;!-B@8w<z;l*B5(*}XqC>3_)jXFlY3@n3-xl^1qkiy~So_44*z1CX(UV?h9'
    'LvD5_ABTM3SgC=RmB>}{IMEy=%uyzDfTEkHfoxG2Kn3&DIPg62WU#hC|2Id;_b1P(cT}$egdCB_vTvShvJc%zc}D={a+*+si2-FIP!ql(1OaRhbtcK;fBy<7'
    'U0sq7z6ww&)|$4s1{ODDvT(((0fE<h<24Gh2%I8`=%DPiE=+Apr>h`(V%{hYr1h9fgnYinq@5`=-c~(zNg_x>g_bK8;^&?k^jJl%#yhF3ICy)A6_rMua5sGl'
    'v%qhMKPC^8t4?u9dkV#1DPhg3tUXJM6mwt68KW%v5rn7s@=(vdK;JrUi~8@`ewy~6rU5YEC_mA)L*T27N7z}@qmwuqHOIK{%WfFsiiZY}`K}()poXfUATwkd'
    'NiGqYDn}%WgX}goCl}}SW(y;igN;EhP1X?;;j2V*!TCiKBU6bkuyaDt#q^bO*&dAK>Y}>f>5dh`JVzsHU(YBPqMxOLXlWIKYtLWyr@s5ZR)!gb1ZUTwv}5<J'
    '!gF$%_|Te7xj2V}!iK2q(?iN&USJx7U2SToa?M0~<1Xns-8((>I)T>E3)YF!Ejvw19WC}$QPP2&9@D=3xEnPO`1Qe1u|JRPPXRm2k4!ByiTvGfLckg#rhQAd'
    'QY+E`KLNC!l?t&gyt9LP#m$GowqTAiKyKv>1De1c2-uMnLEp(fjxm}Ba3U|c?!6J*+}ThK<y4OI9eBJ_viC2}ioT>|zi(VEa!9zN`n%q~;74nAV*DqP2<<@Q'
    'C<A(bDYx=wj2(Je6#c0M&46jefi#2NN^ovilC0!~%p0Btdv}HkDgG|i>~URUM)zdPU<zIX-?<$NYub6acQ$v{czqD^bA-ponasLB-8r9$ZcsjFnQY`8I?IlW'
    '1;JAqa0_3-Z(15k%?6``xnkDNw(3|Er{EM0u$p(s3lGCmiy!)ylMfgO$jps1`Ye!XwgqxrKt~Z<A#G+Z(6O=PVrryXR|n*Fh{bRf6YJQR%JvujDKk}KfYCF9'
    'OsZxsw1ThKL%P+6+1q~VYEbN~&E-!W!exOBd~;sVd|Ww<uAQ`FvFcWr5r~^k!D~kUzd%H)^gQ~`4DI2nUIV5bRi5Hu@E%IP*DsL4={89=@Rq=EKfyJ+$pQTC'
    'rEBH?y(=<H_kxheb@%yyugwHAUlaIqbzNID-Qy6|%IYz|+eP7i*g`1Z#B8868b7AndK-~f6ydI-!Jm}joTmh}e+%wD=x)GJbuASVD_{qK+NlR)T8js=Xx@-v'
    '@&GN|pduCn`}iWC@R&u4E{emMu<O)C>>hSvup)u|YMKOFN;d>yaC|qk!N}dKng|F^ydhLu8H33}HIE6MU|+kkWrryXTxA>U>|8ZO>LH{nD-iE<7{TvbW*69+'
    ';JutPeh~)5{vUA9eTjO5De?l=<eJ<XqwP{_m`(!w8D;K&J%Af!XBHS2Bj)+5{6ZBttrZf1_=z&NtprwFW(3Iod6wBdDA<wAlvlM-(Y`jTZNWw@pY$sioZTde'
    'd2G{G8`@Xm=#`Ml5hdl!AbCC^Z_uAY(cj5DGV7d1wdK8mzVYOZ@D~wGq4Gwe!}*2nAw}%4PbDG#p$P!1i|)#j8i=@1d0p304sHX%=31-T%=PNmyS{YNjd~)_'
    'zl%y0-y#Cv5cjU%Vry+yJX8xVWr8`cUR}EX)XA|>NvKh=GH&ZZG^D*dKqm$-FWvpLv3-kE`O&!+O*85|rEI^LEY;y?7EeVYF1)N=;rGR;om>FGY5BH6076V+'
    'u*<yy1#^t9@KNqQ#TQ{3*8YC^yp8=U5hDfp<ed%5b;1HZb`Wf#?jfe{OT6g8rqja4r`-9Bk)NA3JH-6T;p|ip-<#JljI75UOMwF(V0FKyjA&X}k~fv6`^-)B'
    'w8{WxGMo9G{$OKj^T??yD>A}-)YS7>Q#r~Q2yZzb7f^*@Bk^ywYUc9B={iqkaD?na-;hS=Y^mfD8~<+M%d$o8GWdC>(XjQJ`eRxj4lRYIc+rP^3}b|$=2i%3'
    '9^@UT&?v|!n$-#S3=!Ta@Z1N~Ih<-pp{$PpGGx-wby$=6&LH&s)u6A&(T_#K$nbC1Q`Gi{GeuzM0KuhM6_dkP0eGG#7ZZM4iaA-JeQVuJe;jfZftOjUrztpE'
    '!k_8RnNWHnO!r_nbB0f16D1P_#4Wew8Ux|WgJmHmDV*Vjl#58yYkkV@_(3D6Oe%>}Tn%>IB!L$&2roC@AdB<L0w^9C81vUL?s++Ix(Wi4NU;SE_=VVejFa^{'
    'G6akF4JQff_~9&kmy?MeU>wiYIr&6}oD`@F8djt=vUb}P>V5>Yq|Kr;=kmNvwl<WUQL|0i(RXTPvEV=E#d^boYo&N+E*t^%FbJlh7~RK*;0;)K-hGp=YW#%q'
    'l+#_GV~WeBmu>TM45SRO7JR)b+JeD%tJzT8i9!%Hd}d8XUJ9+~k=2}tVbi40u(cq)gOMc}Do;x+FsVei4!RSs-c>oFoW=ZrB#8V1Pnmj|ypDn|w{Mi+)1p-V'
    '?-h2(?h{=U1fraOAe9F6R1Xu(r3b223d0g~J{NU4=aT#9w+T#UATWOU%`}<i4)Y?c+$};7_B>*=IRE3ZVz~t#@O7T5SA+oM5}qD0@T4e^&sdnmARXLyQuV!{'
    '`T{9|ad^rI-voTef8h=qrc0D`S(>S~BYQqa6kr>`XaC-NUd`jS?@U<8x+OTs6W5fJ{Abo9X$v;;s)9%liJPkOO!`MpR5p;(cn7~d3c&D%W>V{NT9RCCt8S9t'
    'l9Y|^yX16Vvi>SAS~_a;@tUh-6;8i`j;L_kvD&O<MPn!|n&ntH73|NYtcrgd(zk2g|Hc}Hh8CUmD+YMP;r?+i3y^UrA*zVL-BCBmI-8c78}X|sX4+h0<sDLV'
    'mSFW7NS?YDKKR=!7~_lsC~p4ThY51A{XW2%M)9Q>2BER;r)FvGS-Oaf1?3*nLG##0a==Mld7XH7(B95aM^_o&JAKr=n+uPWG9V5l4biMPtixB!f^J;K1jF^='
    '-5)-CPt?#!uA1-j&gS^mfj1?*hwIHPzvbpY2*V~`{HT~-8kb?<g%y~~?cZyVmA~KI(I#wc%zqlL^Rs|6@M_ZOx8N*K=5J}(@^uz!3MRt>dC;RYpb-#3i{v}l'
    'O0`!0+#~X$Fnl18ZFwZ%B5+pd2@w!qN6`;kSka6$%rmO#^!TA6S{*)@JP~pmLBsQ49*G4b*A6y6?#4#vhIiQMT-f$jdlE8t{)&+=ITLVE<kxcunoQiY+0z2!'
    '6e@H{vu19CQN3a+Eo|ap+9~-b@4L`n^-BSI#>#c{+%v@{d~UBQ%#<a|p8(_dKqO8fJC>H}WL?(8T}m)K#geup;?r4?i&5a@UfLT(vuy9+Za!BFG8fMNKDIK)'
    'l)pef@6b++_Qm;a>q@6fm`i=tSGjlUOchVIQ18aCpW#8mSxkmR*0N&bTzLjxpRMM~FNCdaj@wlu_1C9}Ll%pDRzY1;IC2`akho~|f_BRePa-_+;o;(0<n_-l'
    'lEV;-0zwq8O|YqSOX?~(;vU78*r9a(IgXyTKJyBk&-8Puc3p{>Sf?~gmCp(wQP)Y;34ur$jab$(kEHeHFSJ=SWL;I%(_{6Oa9PTSBikpQvzT9eH@W=!y38bC'
    'X3O#JlP>L<N8L;jeqaj6C0y<CMZ9BU`c8TXngTvkDKpc>hk{m5{5y&=QeqpGp!{6uwx2Tz5qeG~IltTvrAkc57X)sly1?wPa4)(|qJcoyLn+L|7)ZXZp-jaQ'
    'qy8QzDcE>~3pcFN83AdPqL=3lEvVVFA91qFg@m~iOET)bm`uzuhEn(vxqI;6RBy&N#xolvgKCA%U@y{7hDu}HFMAZyk_kpQ)<YT^TX_jGl?wGs<Cq|^{_(XN'
    '*|mObS&4S)+gd$9T*vu+WLGrTa*=r@e=9iICLtLkyxw6BIl%g1@85G~I%=8S%26L-oVcOhX!3i$a@4y4KB8f_1F(G1Ht`Fu#qfnTi&hc}3n=~@voKp=v2~1^'
    'CKxyT(Tb_}_<PT*dU6#Z)Xb*I<D^iGJ6vK1vbZgJqmy7V@sNKMj_oHXGexG<raa5y5#?cN%5PNR^*o4^Tlt=%QNj-+Cz{HzgH(Wkh{4A#MD^ce=z)N+w9M82'
    'aY+Z6UWeQSVcp6<kcR@ZLs73UZest796)sg9JXeEhfbOD4nb<T8Dae9OgImy6!jm!>?w%<FT{<#)`mAid>g4<??vBYUeMYg%sqWo!y|z1Rs~YOnO-8Xy?^#B'
    'J_$tkO=9NxSO|EeC0Yz?ry?~_x|;H^)-1dP(6(Br$<W_={{>g<p$XNk#PpzM$2}e{@3-_yOAy>2LfmXVWCL=14papvCQUZGdm{YXmXGKvW_L&-HsFv{{P!l*'
    'gf8>hY6FR&@%bNpUdq5U6L@Yqd!+fiK(Ayf!V$gg)AOvR-T<egGdVEUy+CkG_09!!W8^nTaO09P&gTt7a=PhI^QJMu$c*diGYh3F$}wHa*IRba0(gdAtet3p'
    '<PB#Ro`c?Jr4T^?QskHjFOXwvxc`ydN;uZ+*kflH3X9MryE*yoKnc~J;nQx5uC24O)H0I9cn|$EHqCeag~FQx4t4Ji((%>7#<)>uO|EB;4^|3J;erX2I8l(#'
    'j1k87Y!o5D3xOU%%H1q}h+;+mHWnrcBg%y&U+mD!!Zs6v&Q*NB4!+=Z7<f+f{PBH6_S@^L$Mt1nNkwg(7BvFbpp5|A*={5<vkzK+3<x}F=2tu0H#Td1PR+zL'
    'lkSz}*AL6aT!5g{I;f|$-hD?iiAyWphZBv$nDLLQl9~jihOMlc4r7zcV(^9ipD9Xlxa&L7qzNqDSz`<Te2qJqwmQX5Z+ryqV6frh{ax4Ol^ApcS*}{A5VU()'
    '*{rD792wxNKSC5aU7ms{NajEHHeExv6bTp&7n}D>B=t7`QI=ReWUo7QjLy25y`}5bC|A*_rY(JN>?G0l7QYmJm!4{;IG9aR^u!H*<IPcpxDt=9spA`$R>`?o'
    '4N!pIA;N}rB7%suvb!_!8|dJ09zu@qVIG-VT09VpjH2}bU?=8@Oqx0JQnVu0O}lH=eYbtM3QL25*aPvO_#u!_4wOV#7vjK~(|R_R3)V8oti5+9<Ul@B`cprn'
    '67Mx8pGo@_+X|0~TYPu3As#IcVIvok{$vkOAaP9ODBbSsv`kz#FJpUlUw^lf%Jvyy*uw8Gjec-cUR0LUY-6wyZb%C&kVi!grJc_nor&?NQwVX3?o?Fw$N3UZ'
    '7C6@*zaiPVhEzWg;CLSQ1KPoj&1E|lSLFLV@OSpnNJa+`WBgz*X5dZhk>~>sj|WcFrA}G)`+GbH4<~!iGpcvMHd1v`V7DJ)Qew)tOubJ4C2^YBHtWpuCsNKH'
    'L=KZ@8WUTe>`R_q>w>tIDdcS^(T~F$>9bn9JkiHosFjX+Z2?`gCHthbsfo_NjM^n%Pnn>(h!c8pS|BLTeHgH@@Hy#YbyaGuCg{LY7(G(X^KFv$#DN%iKiFNW'
    'AyO0H++hK>R91FdP)xXmoY|0_3!rOpdR8ggbkFo#^u(ZnNTnMH;CDg@*H=NeD%a^x={RKhoL`XR7X6}vg9(2g_>J3FQ-Jw7;3@#9-TF*YZ{ZWiTNPTM&>v8T'
    '?3LvHgeyJg88lDPXrLRU$38L|CvP@EY+Jfc?6Enx+aE}XR^$>gky;1noP|lfFw=8L6m)yGHPy+^9n<a>hn4EeF;%|<LkwAtR0`<%AtN9if>mNr1XV(uGNbr>'
    '2yMv(F9l^+$j-J9`T8PFc^9Hh&ok{$oq+c$i}#}Q1tpR<I(YK7T92wC%W|E+<{p%kv{A}VpQTm+l~3w@Slo<B9SXLMLCNO#bf1xJp$d^0we-WrxCu}2{X-TE'
    'hUB$Ly8eLbN65BP;5KY9!ct+zbWF7~@>hTh_oDa``YkG~0O@#Z+tJYf5_&K6sU9NC_^?V77m@=DO_4PR26w(<iPgIC%X>h5uRZiwDKZo#;&*T%rIV5wg8Rk$'
    'TYD~2@#HM0hi>?jgyjaIz|u2g2%D5M^%p4h#c<aHOkp&pzU^~W1ihB9^0p(<jq&5!bGQrko=icl06XPHof2D*F(!wyFig<?37DozlS?VG+EwsJCO{~2jplEx'
    'yhCs~$EUFRSYS<JTyGRpL-@rA?8q0u^fIie^q06#*Ja(C1FWMRRP*3tlI_KA26b)6KLVanu<M21)VP<AyIUMdQ$6J>TKNPhtF&pUB`m9RrU_D5ih`MvfH=La'
    'Eep*6i(8|>A&>=Id?Y0LE#e_{9&!aEXbG#wNb<ZAR3>yYGSlQ|l<M0%W3`-pArmgD=~HGxwrgbJ@sS8Rr<NfnFTA5W7~Y4O78w$*;M2YBE_%3TiD!2s;EJ0I'
    'J%t#zE<zWPaPy>hdL0m&+jsR@cfqV1x2L@}m%ylh7@Si31}vf7j7UhAzsL|e;=MbJ%Bw8EFwhtMzxZoKfx%w|T55%|x%F3A?8SlDb1n9gmwKsgf01{veN04)'
    'gBH;UbU=7E<xYYDrE*>F_q%n59Up)S@x2!B!1#eg&gr_G>|zo~@h9Db#q}b*tyMgnoqwnPabK%}wb}vFb6Wi1<;O9t<2?SZkK>o0_<!dlm2WZ4h4F1I0M_p_'
    'QhGCVHc!x_f_<$oCArM9xP@G_aS6}K{*TY&))!tfj?G-V!qhRwW_H2?$f3Rc^3$Eig$D{NXv5n2Yg+ea<7j*GYh$9P>o%nsqbf)>lwvZ5(nYugC<RRgxUe~D'
    '#AxiR5ko@a>;zNdm5aTrNT-o2Q2L83*aCbV^_hqySE;aYUhFqmu39y^yRY-}i3@98Ag;utF(ANsnnoa3+&qd`Vf`X<VzsyB9~Rxee0f47fHJgFa!!>xm7rEN'
    'z8LVmp%eiWux^8}pPRr+`Ib|?-VJ7N<>ckCFaiXxx+=?tsId2|Kfp}$XmENAgA6?n_D<s!`4U!pIo4&Jtl=g%hdVxeZ*T}trJ*NSYu$`(2FGo>d$W<vG@mke'
    '%Kemxoerxga^x=~iNX5=3Iqz2^*yF}IjwA8H|;qsFLRj}TWf7m)Yj$S{b>XssFO~$sp#52PDnhD+A3Jx+C~*yA=>JEH1Q17A?_d-oO7PuzAK~Bk1{|*^U74N'
    '(0r%M(oB~l5(-TrW0#8o{y2&8z~@k7fCm;H%*l|kNhcyspJ)BJ*vStguK(D9@Gqaqx5S;M`Nj`toc%a&#7wwLKZiLM2Pv5>(DVokz%fh3OirWK!;i!h0Hpu|'
    '@>{tH^_?Mqjvz%v)l+9&3vGL;`}3rgS#!~|(RV!LTHBlZF<z%J<!#`z9gvJxCWcOZD^_iV8O$GgsrA;l>8#bD?a#Xy$u{^Hj_joKhA!w&x#Jxq7{Yuhm$sl^'
    '(kB`l;8<IHlM(%$N)fpCFt;00M)6?RKgQ_?jRh~WYEc2N`j7DlMNOF9H+y?DSCK(i6l_&H`fS-FxyI4w!c9|2Zft2JMTbFL7M?@<hn?xk#Llj7I{Duh>iQkJ'
    'i2_Ww;ez{79ZqT^cfkVvCt>0BcamNQ0%73=0fdye`gtS2rSS0rohzPRBO=poH))j(496t3K5GmxFgoy#ajH8QxdqY&pg6-X3g*Tc{d<V52%&%R_M9#$B8R3%'
    '2}(ZM^>+Z&qoh@+ZN-jt9Le?CL}DtG4nKB;plOAON@i&4e;}X)5ogYELM1|RZSDGg@;31U`*E7b_a^#87qi7~KiGv>2=@^q8)WA<>N%5%#4Ly?ql*!)WWDA='
    '^&*`h=&bpNBK#gTS>GbZ%nD<lFf4$dG@<Be@+4gkEqGJUXq(DV+zMT_6)qm#fB-`QsjTY*Q0T?<X%Ad@YmW8Xg+0*X)M8z=BdoF}3k^&Quq~rhQ338y2U$9j'
    'KOYNJXoQRsEVa}iNJU=!r@~SFssXNyoRQv_3UJ6XUK@8KtR^lnB_f{S%(WEUhR5o|{JJh@W_NqtSUNi<0Mji`wBPi#>54<Y26;F~m$4TytPOXJ(@>B@Tm1aJ'
    '+piCXG+40Ev*sF~TK5c(^1`#6Iww6nw4bC$#<8mI(<TxdlR`FOjoH#3FT?)~O6qa~SPbX2kV(CfKA?^bV2N#yA=FE;Zqo^qxl<%uX;**}Z^iHpg%RvMsd+(c'
    '?igMz1~N5$2d@15+);o?Q<0tjKzu1~%u2QOFKi3;ZH=&R;D>%d{sK%_5D)0o&4vm3x&~wUeO0|4H)Dv2Hnr`k2%rae!gY$M@EU2`i|_-?1f)4Jh_tf04mYil'
    'Hyi_r6snBFnS&VbCG%Ya@;J~6Nt^*-Z94aUKUH0wrqKd`I^(I2`LI~4Se-t3P+ZgsP4{qXz3gK=sjO4Jw?!wk52{{cz4j(oe76Q@cTH?EJ-++DBi!LqQgbCZ'
    'o~_apqsZs|Hm*GR*IjrW{T{3=W4W3%Bl2;gR#7)Zd*_-tLl%PG5dkAvh8M%lfhWTKS2<=9!w2T}W(md;86KQcjy@x8X1@X3*3ZYG>t$g&IE$Qo5VuC>t_<yE'
    'KIuQ+O15CP<RSzrn=Y?yM!_ibC?}M+uQBZORXZEtHw$;1D3PR9S8nqwQzU);!V~~tU_i^YOR1Wb@Sh70`6<N6648Q-^1D#^b;oMHt!LEi7}>8bU+y%9zb~8I'
    '4?6DiX3kzCu4kpGSH3wkjN@Dn1#LZBMd3*|sxyr8swGjr_;9+VExH6p<z0f5SAU#@Reo=J=0?r(^Q5=Nt!(;=kROSt--6Qx6k}5)V|Ylb!=u}kW`;06>Ed5r'
    '6_pks-Q>`ax`0?1rb8^{6d)uiIqsjE!e5%vJdyD^H@?eLoiZNpmo%<|oE#TGAs9R1&o(2NcT3WQPjQHMU8~6>Kb2YKZ0fOrb}<$xQgU`G3(5j*Kyir{VG#MZ'
    'qyL!zAp9h*I5_HE*`a`X6EZuv1xV5caG{NVMWx(*Z=|UdD%QyIK;<|}6vkhltOg&|w5dy_py!pkUkX=i*bX!WC;2{6bBRBb0$XpwnH<}_B^RridehM%pf*Bn'
    'tyH&oLgn-i*ZEl57STa`(!zz_n9E-L2#93%nGJer2&RX|q}B!$*0t)*^_=UWPZG08RpmSD54};%9okfiePxS>G7%dFVh)w_Tc|m!i(n*K0om!2<7gPRr$?Sd'
    'm<ND&y2u*d*G7p4OGa=FwHlNeV(>|Q1Ld_&K71PHchj63Qw-zFCtAmm<ve2IW~7L!DuBW1ov1jYty}O>x3fzF)NkY_^{wujia2aorDquoZmJ8ine7F|2Mr_7'
    '3wr117Ix~gOh{Vv4ptlV{}fmX;Y~~__}F_`;VF4+v@zLIOt#%EH(LTuR5+C#B@!VVnfLCPE!S9t`Qu!r-4#6*98YCKZ8W{Vi^~Pf11Wc{B0lT@tfm6DP~J&f'
    '&e;2`&&@B@U#7o0Fe3}lB`;1Dp(q+8WC?b@7!Ur-=0loQc~L7w9_7c5*f4GZN1*K6`Vg%T8J~@6X;M#RMINAixRq>|PbL)Rbx>55bIXgI=`k=u;pOUoGaYY^'
    'HfWXK)NN|n82pXqy02b%MLqwmqPv9e6@Tj#s;XwhTd&EA)`-yH^W}4S_C<pwMua{|Nx*zWMYvn#qkNU+=0H*vChZFM(b(r$2@8InK>lt`_AK!YNHs!@*w-ox'
    '(<Ui&=wZp>Xu0G16x#R<GVZSV!Yo)W-$Mo=Ix2YBT%&p*F@k3d?kWnOMC9}Zz!Aa>hdX&%`Bg^X)u~0yY4~ie^w{M%SPXO11jX(4I0KyvH5cEef((|6+OzmG'
    '-@cxb1aEZHtU^$}u-)hSX=1QXv*zv#G<rlC6;bJPJpeH_6n*94Gd1Q|(eigb{J3GM+d-gGe?9QpdO0<yt1K7c-Hf($o`cyHD(o&8#V(vg23FG-o}WqwC@|GR'
    '@mAWF_KQE~o9<|;?jsr{(q|KYTV?#TG1h^=94OI{ewvF=ZGb>eTX!pXThT{xQ)Jxi+sp^I6X_25C}7Tfj=k6@<clI|_nBUx#7b=q0mueauBFKq>I_k3)%6}p'
    '<MPmPsT?C+Z=0j4lgsWD*v4bEuu{3l%$IrP#fWNab{@A6y1d`Lt7lhcB9QH0^pI{CWSpq}Wi^C}I?jPcBnw<!X3N^wWZ5F*jxdak4OW9~^$<<W<W>6R_g!Rl'
    'ja6jIy&B0admGL(#7f2jEOA}8$Dhq^VEHAjH6HCV0+d<opV0M~F*=YN+T2eB+et(HTpZ&GjcnE>gf{OWdv1pQS*e7f|ER-LVt>)qmAGhr=#>h>4T2)6kvy=&'
    '0eig}CXwkraq?CY2a#Vf6bEQ1rCwCa?YW`iXwlO;VY&fxK{M{F&Y&{hj`lvlGK}p&RoAZ?97_K*iykPompl?D;DQ#aG(Gx2?%UjA+c@xLT)HbjD43l9VLFbo'
    'g4CwIdmK%)fJOhm|5NWvk9;u)iK}oSoVjUun7cGswQYG`h*V%Ik}nvhFLMP3a&RDGPV-gk2~I=nv*xRBdi1j%oMX3!570mJK$zO6Kz;@jhh5Q4?U9ivHyJ;X'
    'TZ$nGUmq9X1NRwTW8rSyiE#JG9Dx%$n&qfpp$gR5HW!W@>U$8T4te>e$bDvk-3Vo|S&Z4$D42cry-gB6o%UyXKn?Il0kNa8gUB4T$!pNi=W7}B)lrE9HL4d-'
    'oBf9TITZvzzb+r;JW&+()QR&jFP=mAp50D)J!VDVp>XJ$_yN0K_4;dmHDbo9WXN~mi)CQ<#1Pp4&Nh-4v2n*a0To)gCn%!TW01B%b6~?89)F80Mx})O#kh49'
    'POau7`;(PjziQPt81pjoOU0aVeJu!UW-^4`yv2#0Wt3Cs)y$`quvrvU_>9@0g#H-VRL#g*kR_el-?IP3ARwh6YsAvF1>F|q9FSP9Do62hK>I}-wN^h@mTL-%'
    'l=!eH^OEs=bIq;U<EX)vmgESk6{S|lHagJdcm;P%Qup?npRYd7>!{Fs08@9dib=Q4#O~4IXxG8Pg`C~OK4TK%<$BU<Z_Z6bcne1aQrzKefm#)_U~G4Jnv9<A'
    'rAXbVk+9i$Mw}BbVM6>yN*moam{3WqAWUH_ax2dqN*&y}Hke>nfStqjMYL5Dv0a6_#nVgB$W`wt7u?3J1@HnWT^JeI6h!iLfBs+UlItvSanT1-E8N{Ci4lB2'
    'Fph<cR~ybunDt&blGCrZZ)+n>1q%NjZ#yuvt{J3;AvL*#hqI!6q$3k^IhB7?by+<azCy($0W2@byqvzbtk9alObi<&B5G)>3E4_RFmCSmO+?^<@y3N4)2Wu8'
    '?A((&qzj_wp0j7S4&xN&wHrx)$~u4_d$V7XuM%`)B#`(WY>1yd8=}2d!j0_-1Ox%I{%QlV*98;x-=gZ*O6@i~3(KO^@GRV)Y;+SL3xtVvhh^;&`)FQn288@^'
    'TA$Py57cbHJxnrT8O8|XTq#^+`F}OS1RkpaY6EoFHUl^gu&mu_4qiN7`xG@cK%|52zv~W!NNR?5**|lV<f^CSp~(lMAdRKWCS-l;iYC7X!sxob<kg=1Qga^T'
    'cQL$6LH*LYaB+amF%(ake66OsU~W%Hi(jP{ZXsxP$u9Z5DZ)bK9A{4`pI@gS@ye&WC@Il4uT1J^E%Hl{Kl>TM@SnIk?V|t}g|kVT>Lr@zR{_N1h9dIFZfx`B'
    'bRTt1ug-X;x)Y0dq|f~Hbb1E`16%~AF{Wj05Pt7WoPQ-d|Fp;~OF3Ab5@T6Ib+`PqLHzl(Qw#5{?H2DJ7GYpl5DNIc3PGuHq}7{_6?FmSWr?vj0I)M#EmL$l'
    'ueqx0yRIDoe}s9vzCWgTX|_LJ50fcK|8-{rGiw22O>fOTY}Kcdm@ri*Tq;pXcyRw$F4DDjTIRSqW(c1{-VzXp0FIk#v>0K_1e*|I%Ml#V6D8?4%3#7L?~@Q{'
    'Kf9G<B6)~SYN1qLQQhp!sc1;;*m+nl=74yWWUCb!KOX{A5)h>hGnXb+hFagNmyWEoMKdI#&{k_{^W11DKO)-wGGg?<Pb?>*yN61?^&e4KR9Bum^c3I!Jg*$W'
    'L|2TRKJpTR+S|F%X}bqAex5IbsjVY3vM8F{%z8^U=PFj+)=uU1&=B&5%MDL|^Z^>fIvXdg)MIxsT-UrF0@rK`w+a<@!nN+8rZtmplT-vkRH&a7199#N@#~I-'
    'Lca(suyF>;YT{MccSH1>32?s~>_ud$+)nT}^%xJg!L>P(xvGvlxt+=A0-00ytU7^=U{(tvtrf{g3N55;lSJ21pU*Vb$Vfu6kRf+tvl<bAr%nk5m>)ByNn`kW'
    'eKT1*^*PD21|<bTN_0@J^Q0R_U5-g3;10ido~Ww8)Kx}^vZTIbLxNJ5II=AOYUK!8FQuGGE6m7laObm{2<f$O`e>spgSI0<U<U`V<EpRea$d{|<~WRDWR?+O'
    'A0$pXYJO!|PJf|$hl;B8nu`pYGko5g5dCWYreI=9%vb0?ntjU%#q<{mzHhgt*EfjQ&Ax_1nYptSYLPct(1NQ+%MUSBuhCRnrXMw0lEF+0@ImY&)j8Y^6Qfgu'
    'qZ!lKm~`|OL69c1con88^^+BJRb>9mb5FO0)mIQunG!)2Dk9DZVrfGBSv&(KCw--OnFk`fUNWEg-396@9Q=Z-!^(X9hg<Si{!W34VEQGRbT(Mu1;-|1OU@Bd'
    'z-f}bn>T}`pIt39{mJSafL@|k6iGyOr}Q*HJnyap9~Q1?rw%JB#_J9g{>46>z%TkM`$rJf$#=NL7T5r?N=EIL1}b28DdjELg&O4O?6Z0u*IktLx*~7eOo)+`'
    '(u?d8k>X#U#V2SF4GQRdxM~4+^4z&78$ZuMuU{580dx$vJ$q4(RE{GtK6=fQJ2OAxa!?At8B>489}>M9VB@l1H9#F2>q>e032ffFLuOW6Ha&U63uFsY|BQ%E'
    '(BVq7m*${@i&zz!@*m~$;U+WaQ*Ai4ct*Uc@oV}Wd>ejU*j1c2Fi2`I1NL^c|I6A0Y0yyG)J>+@)5ecX{)#`2s-A$^-eI?BtSrzclR}_w8sdR;l7A*+Kk&`~'
    '6lEhuB`%T~;L4H{U=c`CKCxJ<gkg@%3Rw({eZX=u6f0ukyGgXHP8TLM?{Q+JH?;tGX~%J-Fp=E22klPVcR^;lAt*w#zZvKyvmD1|)|Jn>XdOBuU2Q^%D!q2*'
    'aRU-{fG3;Hx7ZuDvR_CNeOgZgAcbDS=n$5Od-=hWJjRF~L%0W@%w|YnZMmO#$g#&0%gg(|;n^CB4xPh$FweH0QlSZXx?z<ed%S<|eKJXfgWFM!9b!&kB@*hP'
    'ht3-ok+0NoPVV#P9a-Ct>wI1-meg9BODisJSs2j1y(a9q=eN?|&alS=`P{y}90;4pD9jUXhV1W$4}8jcb#||zbTZ?H@b|-lgo8p8lH`sBQ7Sa{-DEGef`lYm'
    'JLj+?H)p5t?JFUEuE|=CqcD7~RhbPB=_dv|o^na4bt(lyYEv!mC=B?$NOH{K;gIS;wVlUW{qw3>K}tfAywt7<UEe2l205lxMKG<)lBk6BalG#11By2*DrphY'
    'HVEHsrQ?~^>uirB_Z66^OQpD#s@fFRdkHC3r<`GosbEzZxdF(GiYHEU^U0FP#a;OO3~~VS7z2Ims9=SAegzpG&?H7)_Xq#%^uM#ZRTB-5jE;JCn%}|Kl?WL?'
    '5zQZ@bA-_DyW3^J1odY55iz+ls?)<#QFA^n&X*PR#o}Lh3Z{Xp((l`K!&-=J331Ep+y6L|{=r$S{7R9imbS6<UMXh>B7iq`Q3NMtLGj?<SD68e-!m42Jxb-C'
    '{7w6tEiG^B&*Jzej^yzPefzL1ssT`6K!jgXnucE=U**!%Y+JPFzuQpwca!DAg~1MDgyb`aA9r<Z_BR9szrhw@4gEVe374^q-+9Ikj>+Wzkb3UlJF7YPeu}CL'
    'QR*4oT-JUM+nmNt@joL`WqHeHJl-jMac?f8M^dg$H=DkTMQ0S}ky#~sILHp6EpLx`yCC^dI$K5Cs?>FPRRVDt9W%@nm*}AlP^4tP-)pkJb+^kfBdG$VoeX_}'
    'R7k70<n~%<r~seJxm;z>{`juMnIBOx6<IQIbnl(xE?U2S$#>f&hq@aQi*f+rbT*9EM%yYxq%oKWj8Zw4!R{R#dGVcFfug|jquFVDrE4`wKrMz2uw!mjK0{HP'
    'c|p8@&h+s7?MChXpL0yqU$B9avh!Om?xBpqIEIZ@Tm#<W9@D%Kb{yZ2#2g>XCvx1ip-`RV)w|+dk|mlpaHG4>^K_oNs`8dl`f0G#G_YJj%k|MrtS=-H1;)<x'
    'O^*(b9HPR7X&JTB{96S|B5mj{G>Wb%&jnT}0K(%f@!^nQaHP?0sNDCVc!llwQ_V0VaQL>~rL=6OWGOww%)jllbXY5x_RQw<eWg2GlA1zQQ*M*^LCQrt9@sqg'
    'svZ7<rLsN^_A*vnLpeaj2|yVH-s2)~9ro(DYYr3~+(gTSL|tfonI<tFXf#DGc(|~VmQuRBZ`%17;2YgXg2cKpV!4qY%|sST;<^BfmKMX#)Y2_2L#7EF)p6bB'
    '+KMq)YRAN|6vScuXARba?W8TX8>g~^`Nnwl{th5$aG=B%gC4`sthu$#*}2McU#B`+T}`*$HodiBMRIOHSDK5#B3$nP@3Z$)ac@Gs!$tVp4FAQCGO$=ZveG9Q'
    ';j(G4q%N|C)DI;C-#lA<#O|FBugrm{t$Bh~vl!R*E<rNjU7;0HZ3HiM_8Rc6iXBWyIkRu5Sz)B!YuCwZNKmnI*x-`-bkDz4W)WDIiDFfaw?O*|=V62|Ygki{'
    'B2hT3Y>IB-7;w=tmV-H=6)wyGO|sM`xtzGZm4HmnGy{E#u*P&_C;B}VNnCLJ)#X~Ru1%>oZ~_Xtqx#SP-HX&$Xv<&ldlhEM^>RXFm`*8I+?$t9GYeFY=b8RZ'
    'm5tv3KgD~jjgXz1lgTFIjc)owB~0$AG2i3GCexhLDx`tO{{_Sccbe|AvLBIH&(!Mg1%pam86Nc5hxPF>$GdYhFF&sg30aBP2<a$BD!=D#+NDSGEMdl0(VKh4'
    '3-Kh{TS>2Ii4vaX9imy|7s2nl(@0JlP97Q13i!@3%4){`#<2hJQ`^6KH+{x;Zf75QbeK%5h+XE`o;CTyOg9MjHyW2y!NYhBo5IJbCwxNfmVaxQP=>C;Y92RB'
    't4#uBgjWJ7X--(V0lSiLG%-!NrB~=%GYC{GF7hSbGSz-`PPb;rrwQ`|VHh1-6e|`o)P|dKk|dCm+ER`h84&%TrErg3eF1z%REuecZ<ux5)vv!}?WLZ;O{_J&'
    '+KtE+%!r|g@8N`_`TSH+-MSxi+M7jqUJZ`}DqM^4=dV4-Q*hJWshF3DH7l!JFFZShL4=ApGhHKML6`GRvS?&uCUAi1V3VX2swK@Q7rA%hdyl%mP<8u7<u^1q'
    '>?f@Yd~*T<l{)Y~IM92+YX=n;aptNf0j|@a3itKG&aBMx@fw`?P}WLq!0h-nap~t5KsXcs8a&J@I66UBMDiwRvI0ags><X^z9rehtTuRIUfo(<(o1z5(v-ew'
    'Svo<l4MLs<6*Hj#lT~(w&Lxp{$A^2`d?a)cH_&%({^6>|HyB0LUmU2<$bNLx*h`B^+t{Hb8RJ#l`M@Sw0M^t?z}NULH6V7aqRLg|ds2gLyXbrLR=9)XMsbNm'
    '*RInoZmgz|L@Yp4*T3Qx|8Y&fyJmgiSH@F)?zk47WejL6ndyFbVhC~wl_!;v=lRY<PSe2(%!e(CWFip55=|W~bR(~j6zxdD1F5A>@P9I_VppJ{0SDG#I^8W7'
    'XJL0nmN3H7&rxRJ+j8cwlkjBvXtl+iskP(7D&;w7g*5u2ZO2FR>ttA?^=%^zz}`DM%J${d&>B+m>%@nP<Z~s0NkGGJLz?w19e)#i5t$LzN4*s`*$O#PnHO}K'
    'j>^DtgE>ZY7q8IqDgz&?u;!Rm&xe^T<xz|_dXs8`$8n}LF#c&$W&?A;^QW|DtVqwsrrAl{*DSzB$PeeMTPv+P$d?{z2(gx{A?)n~px~*x#zj<ugsZdWkLDF<'
    'lr&;(v>xpf6;eW>67zP1?0G9E>cn75<v<+)BFqwNd;K)#vR`X^+|J6aAVm#CQ<k^e0LPLGq4gtLdn8<6ay^xmlMv5uRS7Fr?`?4(c|<HOsI;PX&;7`=<IuSD'
    'cL=G8W2<U5JUv*Hx=C~)S2bF@gK68#U7f06=otbLXiXp>RK8)g$dhD8({m)oO?M49!*Z@UZIJv7%B_pMZwuLFcbcOg$QUoBkkXViDEv%|=vC3f%o;l0F%Dv1'
    '1HP<+?ifcP3Li?*?7@m`i_WP5<x&@eDaDDUpTQP=I<Sktgbcl>m~d;<A0{mFF8jUL-!7oj)(tqAq*jib2v8|?4JT{GI%?yRx6mP>6WFA=Q=if$?d529CWc(z'
    'Er<SXO~58xH|f6S6bO3?-(y!6k0K2kRIhC58uBRbgpZo-+whgVoye@S#Tg+ThEa@>s<*m@c*uXxNREHBNOl1i#xFCyqpREcps48&4$m&|(YX'
)
_GUARD_AES_KEY='YrUaMYodzXB+KR1Yz8th7bKclSV1JARS9Qs/AazKj7E='
_GUARD_SIGNATURE='MEQCH3HIrRWI8smS+ec5mag4efowhb/jiLScVHg3d1oQ8uYCIQDQ1K1LYWeOUCq+9/RhC8JoQZfNt8S1iZhPkH4pJRHzEw=='
_GUARD_PUBLIC_KEY='MFkwEwYHKoZIzj0CAQYIKoZIzj0DAQcDQgAEZYnRiLB5soes4CAA77R6P0TzbZsMAPPj1gk6o518Fb3dxcknPZS2uCKtbzguIpi/csVr7VJre9DWM+wBgCDyQg=='
_GUARD_PYTHONS = ((3, 8), (3, 10))
_GUARD_DOMAIN = b'miaobo-python-runtime/v1/shixiong\x00'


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
