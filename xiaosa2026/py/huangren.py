# coding=utf-8
# AES-256-GCM + ECDSA-P256 + CPython 3.8/3.10 混淆字节码单文件封装版
import base64 as _guard_b64
import hashlib as _guard_hash
import io as _guard_io
import sys as _guard_sys
import zipfile as _guard_zip

_SHA='786131de8e1a818ce7dc6ae2e20319990155c5bdd3ef7bb6d75cacebd699d2b9'
_DATA=(
    'N6iKjvQZx|v>B9kYGWO7kfex|A}(Vhar1&IKRFAxEW`F8l*B#LOlgW%+IzZK2%><{>&t#cYX-)>Cjtxu-Gf6d1Gno0HH~yx$zQI(Z$=^Je+6Hrc$DeWx|SE3'
    'di<K3&th)ha9$lixp;fA;H)8$+=x{I;@8m5GSC1aBc{I5Y*sQ63}Wn!4g`akdfKPtk3AK`3ZA%hz3+bQ8Tg%W(D4QK2N|B7qMUovzZm7qMomCefg+bB&d>oM'
    'LP*C?001ljtyB}NcajV<?lh)HIkd;wWYshrhcaPpXPvpGkS*S0nPRN%$@>V9F)f)dsE`ej<$?C&a*6g(Sp+qaNwhDgdmp--pbqX}Y@?oxW%oBYhm71zY-aLf'
    'x3(WacIky6#QdlBZKgwTTxP8jdg`k%%D-U&9+uV*s^>C|7Q{V(AS|=z%eQ|{<1FGPA?7AbF4rgI^PNMGQ3#;=S1%X>P=xi7q+M?}zOaOVl1GAd_#U%xUxRDs'
    'wM%6^Ec2|4MTdbot0oY$aS{iK3)95v0X<{a^51AdKM&o|9W@GFAs@6nxgi`GSBt2KPn@6B320iKM-SM3!rMqpK_3iqhzK6xw#~rhjZlPs;??!L2R-)GR$BrN'
    'EN$XA<)<?P#4a#jAf2hFHN<opjG^5;vlCf}r&>-70AWQ6zQq%YeaTKc>*<8j$6Vj_zQ8B7r8|xBu9)WOVp|jCV)}1Ml0)paq`a;2AoAbFkw{(wjRy`on+$1W'
    'p6;kA$?c8_)T@VS(>h)~xw+&=F=PkP=n!KGEsJvCP-#F;paNU(NZSiSxvbWFHs&o52*;Ms%>CI73Uu;;e<k6rB8nK8SJwMWr}lC;El9N<u@!=<T(g2sN^*ha'
    'W(-n9_?3QU7VNi0B5CbQVD-acs?WA_FjIE*qy?RApMnBKL|7`^$m0(=bys039|Fq?RnW|0);s|J428NbBD2cMvTqxTNe7Mi;URdjQ!s}EJaSinbqx#T)iRac'
    '30;1zrd3H;u~l<z=1l=?>-Wv%i4vSOc`sOI>FPZoUfGOPyT8<Se8Cj+Q%N0uSruaL(%b78Sk&)?9i8qb!_Qqtjwp$tYlY1C>CI1!{*%L;bfSR$P~6Edo!$~b'
    'G=hBz^@<{(CvD_NY1!Y4i8~Rj$|(t3zhN&ze0dD<oTO$*n$>gsqe7Ka9zaIjMkPE$c0K+9B;a?fhF{h0u~)@Y{U^B39H%qXCd&bo4{0kT9`8}6R#M=8m*(hj'
    '8!kR^X$v60#%?Y*S_ffDYF1>&fk!ve-gfPIik3>rPI=k`y12aE!`C07?ujduDrbbcP7oF&PgDuU66y?3?~yjfb&**;^R5XK_BlYDP%NqvN_fdIe<kK=Okc<Y'
    'vv=(<Z1!8@x(up|O{dBsJbK{m1nM_~4<xDSlQ+78mBHm1`G5fC20QGvC{9C_JyCSWF;`T~ARy>uyo$FsRJbj7nl^Xk5{05BOsLmW+vm+u!3SM`ZTtZ&W20Q6'
    'e;@Bu(az(gHJHS?#b45{)FVp~;Y^5XFZeMtBz<;XisW9J(XR8VR#qANznqUicZkqhVsqR@PulxUd5;_3t02<#*~h*}o9eh1VIhAvF-GIUz8!;5Y5u*R{+W_N'
    'J!#Xf{+v{_V&yn>vA4qa1|9Z^|L_YogL-s?%HOyh<u%Mn@0xXDR)z6P$uuL@>db=)d3*oBNEdD7Ov7|BMykMy5iTKueFJcEEe;PJ-q@NScFZpNvj!9cbDBI3'
    'pGRev;qi>NKf$h(%7-IM#y@H0#@HK<Hmhv#3&u}haCs~@2jNSbsf;FN$B>2VJBQJ^inTd2Ne)rWkyijKq9oS%t_n3uRJd3Oz*9?+YhiZNWFomOk=xs;Q&PyA'
    'yABj6b~{u%zyv;9j9Bg<g5+6reWZ8r?<7yRUW%4$i!mwtUUg!t2S5luavn<SCMI=&J`2MJfa&Wk7+NYlMD+DkW0=i(w*Ad3@&sbOW+8!)Ti%hnT}4vOeK+Ku'
    'R-D_fh-vVi0PjN1iG;L?j><uiK#e?frn0W4pPxA+!T?_*G1<^aOB_QRaQz<zMx$Ky&Hb}7Rsg@x9medesC3gTKVs57X}!-_bxSg4G?CtG_xp#i)T@}xQ*NFv'
    'oJG{E9FRY`2Ox}BGe*cp0v5_nY>w8xj%-*bSGcXwtvlKBl7==d6tOHxa^iz3Y~(hB(Z62Pvp`!Mew29Ad*bQhSY$<4Jib)ul69{<St}3GZ^Iev^`Fhy!~sY-'
    '`sv&2EgLq&bMQ9;gaU$S@VC8(j5-;WEwcvCkIzEn9$V%+Vh)_x?m?Pmo}Ae<AkY>Xg;ugR3vrhR0?w}b#a^JdOGG%=bm<sruqH#7(r*w{oiwkoy(I>PQ*c0p'
    't=~$RJnaL*qJ{byE*80h(^Vt}?)G0~OdF0Ph<w_0-(flDaZ;#0KsOwsfDJ{GT$G2pLsBdiI8uJ%FJP@?dMKYuaT#R#>#uV5jE@c~V##3C-1wAPsZ$Nz<sE|M'
    '9A_70@XLHH#WGD_<0>Qw7BLR##%B9R9&xy43y?t?e~*jR9ziwv&yzOn@dB45cW$Zl4~p$*kTi_P)%G2$g<%iS6=~|LQ<xd0TVS`jx+v2Ap=l>$QZx+d)9Z4a'
    'aJj)HU1_KnNMKl;Y}g_{KAmCh?lUGNnScL;C+$sm#U$4bzi0Hk&Pi}iZ|*{Zfkw=?d&%GVsjyWhH82SELP2Bk=tMTMro6m7CKB$=G6RPo`i26ax8f3)aN1PP'
    '(hi~Wt-OcwVqZ^TVssv)&*W;o|9r7B4dvgPXH+KlQ(3H^<j1U>UKz5B3OO!%QzgbLKAGA#q?o{Zt&HtL1rO4h2knHWrc<s-k|hm`eKFUc-_{|H==NHUtJRES'
    'STB-kQ1`<ToBfAV?R9h>9F{P|*m|hr>EivIX}!LYe?zDv>v#RuTUVnyAWTflpGIiEakyv^Uxwk`vkVH-<>r<ZB<|4|jjnE9XUI%;_y1YOaA^QQddV>^nW-;`'
    '89P&kia;!(MmB#a>)bFNB1D@Y+-YlKGLW51(=}%cWF@X`l?}50T^Lr8w{}|C8=jvCpMO0(m)&F2Be}##qhXGTv*rQZudYW|u{mFLm)!COKCK#gXIt)X9q>B{'
    '`)+))0p_5euWZoC%>#-nsUA)$Doa;uu+M=zYX?xmj(NdashEEvW)3SOj<yroh!O}7$&<*m-?m8Xj!&X?kZS=GYV!+w(e3;F+Yu2KO?F5vLd|95GWO87BRJjG'
    '!4gF7`qySh@D>Aax78KQKtRv81P`Kn*dH7jdaagn(XQkZUu37!B$1{#)xE#U-6p>tuII9Y2U|@DPSH@bH?zn*-^Q`U;NLIR(*U+>h1%-!592-AQ}_y5T*j`w'
    'Z7T(H_;@=C1r%D`YP;<*MHeR2Genj;o<`@;NPa5I;@HpJnv576BDjc%;h0QB^M*Q>0sWUbY&e?Yt-X{2rts!|VVK$}!YwMvZQhIJOus3_#s{;a$S+<h3+M?y'
    'IwUKN*$Ih-HGnztpxQP`uVR#kf#g(;1t4ND*7lKaYg%eEn$=J+fKP<|F1>Nj*H>xE4NBJ1soQE%uO?RH=h@XD{DE(B**kEv8|l!&RB1brYRx@}U{oyK<f1_<'
    'uFsZ88M*i8_kyfcW07n<sO0gQAqs=xpDB||90Ni($|L-%93)60BsIeoUclKNnhuV$s#?FF24H>3pg(A$^-9LO8?@aWa-YD<hQ4ow-K;s)W3`0a&s`uoW_j(6'
    'fHXOYS<znlz`sZCf_3uPZ!~teSC4Wz2c$u}XshrbdcB$0B!2A`c<)GLEXSnm)XhIjE8K=+5>AQo^G?9Ii%xikDu|#paMR-Rb{a!I7~}z_pk3ipIow|d$Hcrn'
    'tT_O}z2wuw=}Au4lg7+&z@;6)X!)X7kZ*zo=V=VoWSFZhJL8j;S@nK$MJ#o(g-%p$(Y-~V`dS^PBVE+Ay0ju=d3V*&rA@hFVO;n0VQKKMiebpP`9(o47KHnO'
    'Ye9H-OiL)rKBsnUCo%=qI?(v8p#J(Z!iLWipG|}bK*Yg8EG23-$6wuRE3t}Lfb$+ST3bE%4QkFuaQ#nKs8Y7%uq6a!I+u=#6Z{mp<TL1Kj1de~w@SQC2~Uqd'
    'BW!{zYrZx<SIa292ZOMF)2I)gYo=%<T0HW!r~ia%w@fwh|L_|(YVy)BipK!C%F{!=`Tv>3u|Q#W<LzH!X_A%q23rm4YUP{br*M%EMY1h(iARNZu>Ul!I-e{h'
    'cP0l_d{z;LuBncGiLwE9&*iy<0nUA1;?c4^chKEmZ@k8PsxUg3g`bNFA)goA_I-`KNo2mbt<?k+69AxZ?}RyXiM|0$at#xT2U_lCTl5eOR^bzZrqagnD3Dk('
    'z+-mUF!^1UNo$0+qXVUV>@j4;Z0`mEveyO)D?!zI9|P-L9K4Q9*%4=yiA<J*4i3cF!tG2nA};%DANjZLCaeVI-tPpV^qtKvU2YYry@GoxkpMQr==>1yT6%T@'
    'Ad0m;AW1JZxy3B5lS0C4Vh-WC9|rWJz1C;yVS{jIXUkdl#iNYwj^j;AxdWN$!*`NO<p>b0TY}VTmint5{fuMI2r;SF7p!icd|Ok=V|58;Kh6Z9BT}qMX9h{#'
    'v}5VL)c2?io(-sQ+9Pad{`YB^3L#&hDd!5-t|~d^W?-oFMWkiwh6YhDb7#_;^t5g?QAkFuphDB>tSN{Et>0V~g_XUt!`CeJN3|6fYIQ_a1EFae7GiLip2Jva'
    'v@c`rKXV9#1b-HThVwnbXlz~Si#nK(i5S`G5ZcEF`zF5?tscqO>rcmVO(h1zfr*G<#_$h^jgtq_iuPLbrle)V#~I)=0TgSBMl>SOA~5SymSf^bVqVeBw;h|7'
    'n6GCAP$3`wN>2|T2W@BeeRa_*<c@eB6s;IM{B|>ygpDX?QNPCgYn$w37U#eOy+cnHEimjxkYq(y6>^22rS2$?O~3r`f)5aZ$A;-U&dPgZ*kb+dAo}0SpBsi^'
    'iQvDPb5L1f?H(r67e6OeLN?8un6lhjKqU+nhD(hC!Zxbz0X*)fH}<%21uuZM=F+}m^`MbN35<<>Bixa@*3_G0T}+jJHtIWZXoYvk;S!Mm`0TAOc+$cw7V|Le'
    's}{7dGeV}n?21Mtv7srM%;?sJyLNh(IW0)Q%0EW#Pvio;%ah|woL>RgsCtu_Nhab<ZrMbsNL2lXcUm&1I}*zeQq-dblayHkq>v2GNSCx<`D;jChUl2TO-K-i'
    'C6G-mwdhy)%@XQ$_x*M8qrsSNIL?30o^IUbOH&IVpxEU!UubRL`6fO7kbxr#l$z2Z2eqC_THJ6f+ABwoWxDQL^xn)ME^B7wi~v(0-IncCZDM{Z8>sC){9zO5'
    'ws16<KA04D4~yLOtxa$`%fEF6lY={4{!6Xl-r}SJ%3t%2)O;mZh3irNO%E)!zWHY20ow5YsYlH;261i^SyB%oUV*!|{(v(m&jwTSB?0{4@oOK+#FVHaTBi$H'
    '!TNsgGkIDgaob=w+-J&|mz?R$Y1C;;GzCH9JW3q2!2m_b?vduA=lsnFPoGw4jMiY2<18*d)c?%y@N1tX;7K)dSye~Rni{<n{i`m@_UPudP9f}U%rwf*^{w+s'
    '4=!ncEvmKU@rs*XuGQA%hIYCxNo~n7kACG=XJKFr>nzliD(x|~+Nm%wU^4trpy^!?X-$oPlQI)Kd?P6tXn*6z@quY`FdI16A9`wChG`<1|Cp87r7%&Flp8u5'
    'in|?=9WNmp>ojzMXrKEl#xjhB(CUrO>;tNFh6dBY8xOb04;-yjjcmgd-laYBq$Noh(VpTK2{~s<Mu?Lv-|3E3Xh_HOM1`^N{!BaE5YLIf;P_LDKpEtnvke{}'
    'gvsFSm(+>-SzPNWw4%VvC)Oh)Z|P}j;I|r|iFq<SnB8~*?gBzZUS{dn9EPz}A4~OU5N4SXkjl;c+6%EnSO65woWl5UwOCo4Kz}6^3Ica-V`N+PG0_nlmmn37'
    'o&-BMS=hF~@^3v%OvC?|u-^6Hc{2mifjX%%0aXo1L`*kct+9aF8`*IkfAUPX*_bUr45RSkO1l99yakoNq%Q<v6e92lPYWfm>%FeF^yGq{IP$klFpC6ou3iCZ'
    '7qmPtVQ8!xy$%yjX}SG>ZM_Rt`W2DCk!JE|awdKAV<K$ycw!W!?y8&4;f8>Qs8bG6EKu@62~4bB7re_aSvEaBS4J5`(m_R!^rx{5FyNh$xILP~Ol2R<2?U<='
    'qW<Xt%6qW;h$_P+PJPoMB*y-ID)EO^gdh5YJ_^AI=aBEf^CCT<LHyNFKVk^~KgMN}oz4kgRB!OL123P|5C#CPC=^dx6SDDdvhZ5QOYZt5eh9`lT>^$cu+<lu'
    '%=iI`cdMO%fuEYgcxp`PcW<D0fb$<2_~FH_qH(zo1Or92b4e$=ZyB6ck3*ERD)Cn~1f6}a7WgJGRB8P<p!UL#_R8PGJGAs&&z{I8mJ=tD>psc#8LYJq10SQ0'
    'IovyER4!tv<bgP;z8cXNErOBMWE)iCacG5TbUr<L6;0=1_KpeAX>x8;QS5uByk71vE<Y-QF?}t{WoEQ6)(szJ$n@TXsXl^K)(?njfvsxs%NKDXZb&L}VW%eV'
    'n#naGBARalL3BKbd;H9<OjqAwvSi(RE0ae1cp&p*IJ62S<mx~ym!q$Y<}Nes4#mv-&;FVgM)j!Y`>(|;7i!SWX|(RrAgBB)x3)Ar)iDu3)7aM($xnMR(%;}{'
    'NsGB6uiwhhfvhY}j!&}Mr8?Y}k(MkAwT0~uBnJ(JVYvk99m-<Ot>s0^Wz_@+(rJsA>-lS=Pl?*Y;*NIYi-Vac113FE$gX0uY3@Y2B+sr@Oa%aaVdG=$qr7f^'
    'mEf`(MB$P=tIm;;8t+hID({vH%+%F>+}((Q7S@K+a)Kv(P0lu4_WFN38*N!{M5`}gJUx;l1mt`d9NIW89inF|^Cku!G?ovmITmVFf(dHJ?>8H(nP)YlE-^vq'
    'W-It3&h#M0dx0O_uKftSxU`-iuJ9nfTJ-oCV^}~%I!-jK_1DHo93c$%!V9HB_7!h$SsN)LTipSsA<KZSs-@Jq4ayb~J4}Nnr^w%3ZQXVsoa{er_vGu49@AG)'
    'r7REaP#!3#gr)3Ej1kAF+wO#u+Jqk$hu01dh$UC8%*@jXEN}I=c|4c{cf`0Te%070tB-=zP?8!EYT(Z-!ie=B1&uR06uvYlP{3mxCPPtc5Lzgc1HHhC8{z~w'
    '?CKY@at_vPSVOKw3%kV{EsgU<Kb`3}eZq=Im0}wYOeNnfx^KsrQ)@TRKAKTyL~#>L5NDHy5L+UieL$8A>!f!`-u%U#!xKMr8b)+tnq*Q-DJ%nfM01In2@9Ep'
    'pu+(z(h`S*EXRr6>qMfCFaYXWDY!`rYw8u-a;^;Pz}eD1s4ff`6bFeBM61ld!;v{6_I4+wx4EC?kTs-fr|GP`J;m{_j_H!b3=}Amd8%ypVVHGU#j<5SlxR@6'
    'yUd8xa0PPH6bUyfcAspcZ(3%u2grFFY|ptxH-C1XXdBX;4IEUNBMU}!x7!`I5O;u%37UKKG)<+`bKV}o2rl1^zq>b5E9*^TwCMXCFl`7CEy9cG@0)|ELfCIq'
    '<Y1CTS29>!sc9V&11IKCzq(-ZHz%^Z_5zA9aD?j%n2PG71q%9X&JsS-fl`S~nRs9@u}%tflF_h4^;Ieqj*{QXc(Xl8^8ZtMhQo}Hh)Vaz&`sUzh5OBsKMRM7'
    '3Nz#b+O9k?vSr*WJv#3;cZ0tt>?B{h-qLu9EfGkoKkhxdBAUfEv6aLW_fZxoFqB?aDq08_Qqh8kHXWeJCZlc2Z(LHWY+yOY0=_t{ck0G$m+#iLs{K^rJO!jN'
    'E!+%iacQq^AHmc#!=k!lJrxZ~!*+PzQV5SW>jJoB^f$OYZ{x&+rYx-+<+CptO%jjG5xs0!hf>5Bkf<1#MC52WjhIUd=#i_RZa|9p86*UU!Jg`ZHBqw?#}c|&'
    'Y)tdNTKw|nH#a9{YCb6Jsk%(PHw>Z?ybt~iAAR;xjE{rjAym8rCoy}6w&;)0kDW3Qu&aqUJyu)JNQ6MtEfqdMdKUin^j4(!0WsH}3NVOK^s5>|zS`E@x@Z38'
    'qaQ0|K>SU!zS81J%gAV@f&m*O6RY2LmR_u@?k-89O@htm##-?>PNIviJIuYXnjb3*_B>&;#pSUx5e;qdz*rd&H(Z-7RARUShSi>;U(b%j0hUL&2oQm1z8Ym5'
    'WLWHSdSx~O;%}KLv}ch!+dbL(+}t5RvcMB2NiKFw`Iw)5h=s$ttNeRg#*;1-N}hrmtXLH9M+3ibBh^KuxxXVz<gxn(1Rk#u<3l;Jeq@a|Go&v6R3lQtS~2KS'
    '8za$%s%~JLz#3+VYz=PuLQMLjU1@j5>@<_+>mX6Rdj%0Sg={clUIPbGzfn_>)dw6$P<FP;%v1e<O&i`*uA7AK_NUA3Afm>7bQ^<r6hDuA@>cB%ZIz<#MB_eh'
    'U^-%9(CPb=pP);vUsm_ID;82o`i`+F0imcHON71pD_2WN69%d(=>u~Xs<=14h9@eYd&gIVmyNJdU9Skv+8)FDGh;F))q?=z65(c^t8MEOkGY*D=lQHv)v{;t'
    'Dx*?$BG4Pn6A>ab<Mfj|w$qR`n}8R2LYk5O5>djvZBf7&5VYm5TcXqyoF)_)(HjRG9X3p8*RBpbU7m-<0gCuCFbNQ-G6G6-W>bSzpa9DyO2>_Eh~Q)BzXee1'
    'IzDme)vhhbARXWrOYq)7r~9v?govCYr!;KT)jlg>I{H(diJ%sPpg>rG(&0EfOO#DBiY~Uojjf(5vB*U98)&N-fuN40r_V1M)D>G?3on*wu1s(;SwK_-dCob$'
    'Pdc6c=R$RZkDxnj%hHO$27~ca#I`&2tU+bS$-P!6h#1yQ0sgz}jxKt-*+Q0Gu8-oR_O__U6C~LvL32XO(3Sr{J7!LAjDhq6*CtACzKjsXpzkPZ3r8FHi-)EP'
    'jlj3q+ICPb$wnB1hXEf>?UR5>Ehz?=|Jf+39Bdns@(x$czopbnao@SBrggr$Dv}2E<fP*WQ6fHS%6G3NOltC5m;<-3B{eQY&+<Q(A}Q0fvTfU7<9q0nVw%DI'
    '+z978W5>ozyL4SH;OA}L%V`lY#bN!AoJFV7gsu@kuwx6}@Mj7!q-!Ne(xj&}?gWqGY1Ex3+c>j#iEIjMexTJ`WUMfWmSTH>4FMJ}A!K=ke&^_1xi5xVV5>vs'
    'FhB2&G3%w6U{K_J#3~s}Z)J4ot1d7qm{KzSR)&nQZVE%%wRoc*l&idY#CCppEs?2~5%=y6d~DP$;S}A4a5PLQhaW*Hg@R%b&P>u>6C;T5Qr_$`P3w{D{wam9'
    'N_FFvPLIwd)U3ECO7BPiVOeHX&98@4X>~nxgU#a18c*5}ODKh5pI|o{^$4dzC{;1#!JspTCcG-;?<4!Hq};4YYG<o%Iey1Ieqvbbh&(u;MR)~G$5qc2`Rb^('
    '=HQBWq`<RhNp{NJ#39V|$1Y}F*OZHTqOg|BsX`aCV(c3uyr0mYn-GZCI9L02xZlxdP^AHJb|za1q$2vyUw0iCpkl&ExL<R)r;F@kB)Y15U~8L+<rN5DFavrf'
    '4cpvbJu{n&4Ly$xo22uPQL81y`@VLhnm3aOcJbP|CjC!m)KHg)e|zYvK^L{Sn^>8kdPxC|j!OcXC@uH(>?0^3Wrbb8D8d8Crunp)if~XCO(UXO_wNt|wwcLB'
    '>4i3}$%8OJH*#VyM!^KZRbF?k-o;(yNw&J15MCc@G5I#+A`1r#GxHt84-5GW(7G4J=AN}752|6$kz_-RJvu9R-2;LpWKhb6>9S0lknK$-OaGj9soIbP9JYsL'
    'D}<WKZCnmDDGlWkj*9UAi4;I>2g~#RLj|MtM}qQ`^!}N|)io(ZbxJG1oygEY=_E5bCGZQ$o?@rr@X<jf`p(^LWPq|m=ONt{XW6oCyq=!}Ub889I3KRG32hqW'
    '&r;>BUXuy?x8T)=kar5DrMYg!?Vj9h+D<+)5srgiPg;l?WGUrsjWK|crs1%WSH_Qt=k)FWi4StAr0Y_Y9Y3{vu`QAY(7sOm7iU^>GXCEds^+cwfyCTzFU~>v'
    'ArcToM%PWb$Gh;R<{<>3eo<**1AUpm=ivFjN~F2myV@o9^TFo-oYBQ7|Gbrp-w#?x#+j4rlzZMqx{9@y<|^zrfJ}S-X4yrq@nJJFHL}4niTv9c7hr!O7ePIl'
    'Y>CWPlR}{Vdyz8F{Q-4Lik@LLZc9-ABB0Nby;A04vcEksAAX<S2AVoDT?p>QG(=+OJj6+(wms-f==&it?gDKhU-K2yMz=MlEn{i%t4?^S7&S$q8P(A2Gam@U'
    '<b2PwTN{*HzrVAeve`#0fIW4^d}0fNF^{}D)6RNwDkL)P8qT9i<uX6tjJ8GoC}shS6_ELh(l)=W8KGPvdQU!WXKL%GTh!w&9tk`s2~|UI_}xcJNq%)bJ1x3m'
    'ZZuj&uF(ZN?iJ42ouWSSG0Z4(k>MV@E+wdG9nU>Hc)7kYV;-i9FYBvadZ733j780n;Hd_NoL1=L?%*nU12KcKlBWX|+)nM_A*HMuW7S@2s8x6l9_^kuR3D|~'
    'FIP^QERFejLH~463Bfm-mG*upDuHIGDHgX!c3amW?khEPj>=Nx<@ca)a)ADaLgBPrxS+d+wS|7O@lj&n^s~9}K?@s*gz(RD;-3~z8i{NTI3g$jmw5poR}lzK'
    'KeURmSSEbpG>yS{Hz{YkycM}1yxbIfu0J1{HR3$d8#q|y(7%lRtHzh@*d5R@`thZzyBCY*${tHo7|vPHSwJ_QbD#p6`v&gQfvM5iA)6tDf=KuP8Kbr^s5e-B'
    '5XGYHy-v5vsLwA)2QwW7l2pN;_pvJGM(dsVAF$E?#LBR`#!lfjEmgF@%6|x#f#xjKJ$&P_HEh%xBy?daU7IY^qO}1+)D6+=5*QD(SD8q5yhhl~R}|_CYUlCv'
    'j~iYjSiOOrfH$U&Jl+;pqkL_IM!~inYY55xJOaK#&a{zjX~WJ@zN_sBIEvxZ$veyFl1K`X<cFLt_6r>BU|vgxnUwgXyEpdN@U^RD5sHRL^4oz($mD*YY_v<E'
    'hB^yk1U5l<TY<f&Ac(C_Pn0sMMG5gpAibn|Gpb99B+ySPRE?NWXPs*sdF9yKVW4%}f?cwVNqm-lbZR+B)`cbQhrHp6_3?a)P+Vg$?S_BOskz}BI!zX-lIoJD'
    'Wye5bV96P*hG^`F5>O@A9CAJjpyb`ab$?2KKBe1L*wyPZ7&*2eIXRNf<4~%awBuLYZvba>UON3C4pEPw4k7;utv$9>RypWTo#Cp#19MXpG8fyn&9%bW55S)T'
    'fJ#whAHF>UN9xTt+!)y(?e0gM5%;QgFvM@5qEp^!Z{v*-rvl_bhYliMrY~-0S#DftZIqgfujj?*K{^JA8T^7^^FLn|&#4vv8@VzwC~e@^%<%~ze@bEgW(Sf_'
    'L4t-AQIKb&v=QaRweGYml>_||PVpfk`b3N4VEMAJFL!SLHM+PwcT+ItN6{IkvGH_@h(vxGGkKwA#3J?hGkk1o^PFQP{ovswy<fmkP7dI-aO)LRxGoe#Sa23)'
    '=OMTCAl2=^IKMI3Z4$^9$IlFu=7lQCyY;=c7%0n)ETFD*djx-B9)4U{t456lM1@1>KMshVDptER{^>F>gJDM{zgcn^k=6JJrIUXZiRnL1%a*Nq5|H`<Y60~s'
    '=sM}I!wgVZ6QAc%m1MsshuGk|rl!n(2G~cnmO9Qjf;w`?CE+6-qB5DrA2@cndC85rxeiPHQ-cTAx&wg1UAAUWTt9P9ytSlcBdi|!G5!|38p4OGO>W4cX-03g'
    '??)+y6UL)>Lm$70HN_e!SXU#D2uVAREQgNdEuX>*kL@5vuH}QlCYGE&i5>E^OGZqOQc8#euXGd5f|J5eU3O}z$sH%vF_fc+-6QaHTXolbzvSG}GUMiQ@G|u='
    '$lh329x@9E6{2z5Y<2j`R{hPn#Gb;>92`IbWFh`8WlLB`c2&gVUHaX#yhXWKMKhw^9;?Y1u;P}JU;NSHbE=07<_-`FR4$oO{fe(mq2&;zvY+AKPqMF}ilNB9'
    '8rhmEzdY*nbd)<s3R@-JljhR>VjEE+P^8za;>G;y>gN9@L{f;(cy)sxVWj3g)FaRL8Y-$RKPI96C#JKf+g1AUN5J>xGgw<nut@F$f=t-~n)2u^4#Lr?P#Fke'
    '!LBcY0syOl5*s|(+2wtaTY*V0^Yp$zRs?yJ^}5Bi8p;{BCy}#As80UB(W<l(ClnUwKcU_fu7&1<xHM%8Vsg>Nnz!%e5zLQXP2Me`&KrjxemFiWexsTEZO3UQ'
    '(c~aKE2?9-n_U<N1XmF6_(B=uTEg9Bi1_U{G+6;wDi>#J0vpO|_G9$%ZJnLsVrP#u{0Tj^Z~0JS(T%qCav;=?7``G?*T$R}VBHe)M{LC$E-??E4G6mIQEFOT'
    'ckcrN>c&NAh}xV|PitcwTw^}1wlIr;5Aw^PcSe3Y{42StAc19IF9pTJy*-1o&Un?8t7Y2`c-KEo<<{P5xH~M@)~XV2XJX8E#dCZzS{zT}aM68@xBE+d>bEvC'
    'VT}eG#l%8A%+L!Q4oIoJO{=(}2Z_#?Y5yNKEr4N2qJZ-wz$*!x&*1cp=iXW_+BRQX+V~5kV+~l^>W+Oa3Ar>iJ_P)nu}Q{=2Qc)kl=)t59c73V#dEIe)>VRl'
    'MT{ow%VhkjK6s&f8qe9I%JR<|=DI5z(#OZdSBaH^JaPkn@hYUSXIo~G9S~)ok|b#$=lq}9rYVqD+qJepL^}I69|h%yRm&PPsPIE#85Ak*h;8@=ac4`mN3d;?'
    'YM7>OkkWCP(AF9DM^-u;Fx%cH3nSMV1wy_66Z>L-&f!3~m(@-Hkg~52B3q3gJJlG>xE9`d^rm})dKb=;ELC!9nq4gAobA7%6FvZ-o;-uU>P`q8l@I-(W3#7@'
    'i8(eIla>YV>sPjnF$EVVI?pXHa=i3tp2Uxtzh7=S@3)EVW-!r`c?}cOcPll~*Jt|i$Z{{@Y8wukFDx_rlV1jw!Jv?CFfx8^W));-MuUL+?--OGJg~MGYiJoZ'
    '%=i3po?#zvCxvSFOs9dcU3K+y{#1wFLH80&oXmRo<^et1ZIx!fktKxb9%B$G8n4&2gQ)K3sW#A-l!Zb4_%EL}=xc8JeVepOCssDn63KeAo#F+JaNhZfXU}&X'
    '@$m*U()YjWuoq0k;rR5&HgG?NN2^tp-2<e&y$LdIen}ioYeltH{bFn=+TnGl@>r?3mc<i>mXb_@#DObQ^)r54^lkBrY|BTDX5*T#m%nXOndNHe)c;c3N?qTM'
    'wG&7la3*wmzC?ZxBO_8ycF^8PSi(QDl<ka@f<-7gG|2T)#=l=8SF!?!rq%7Q3sWcl5l}`t)Vhh(=sEX(BRyHtouM1~MUm3QQFw7<mK$3-Bulr3Z6Sh&Y5CF%'
    'U8K;>1})wHdvU%+)m3FQC`874k-8hs6@PC`ZI|6-bu9IXyJ8-yC+qx<W)h47dGFCiBpT93Z3zE+yRIg0k?{L@!0Zd-vCdI6(N2uHYVSF@Ll21D{XCs2S9c%+'
    '&LcvJ-a2kd<0ol!<mPK)j$UH7IQ`h*IRqQ5QVOv&NliYpNVLr=e$RB+3X&1~A+>x<cokjI5n-4l+YlZ@rhWed^Z0L*+vHB{1g_m3QRj>Ck-DiDJjJ2W`4o{&'
    'pWfvHz-?zQm7Gi40=^m7bp0;<%W+4<HbZ<@Pw4)*ql4y_zDCzkl+|b4LN#A^uQ1N%uwvBnDGkxdH%<+I4^~sFN&0FL5~+^tank`^3p4XsP2PJ2eZm=XyVJY+'
    'P-u{KvRu~lGD04Vr;|wQdcD)T@<ucMUg%{jkQGW&0f?O+?Zj6vIkl;}tsV_ciWq>Vz3smy2sA!qer}X7axA7f<De#>hvHuuUGyx^-4)w=CL^e`RJ|5{zgR}@'
    'p*=knj>|TvN&0PQs8|u8XZNMtCcHMeftcJqbfLy66kaX6c^+RzPf;^EQ!?#}U26`iT%*2EiRIBBSzWMjP8+MAFEMFeUXrScwx{)`3GB5orG4=c4spRS?8}d$'
    'swMTkS`Jo%Y;kE^&lmXC+h^`E!sqdwGv}f979;yS?>(0}f|7GseXD^K;M5nVz|?&Ww^zGdH<Zg2YC$V&I074?w=b{{0J_S-oNqR{`|BLnbKl&25IRyIAYhP9'
    '*uK_OQ~+1-Gx54-Jt7QaTE@b=ABUKWM+Y-)ymM?uiMnk;^5~dGdhqg_kmp9U)-w@U1n-l!zc4-sqeRU7zU}*|u?1um!S6%dbQ?d|-sIyHYc+B34`HsxiN^t3'
    'zdXEOy+zGFsynuU+sFV;J@{P~`==x&r$2lK<i;&<XE!P^qdwhq;7@hGM6zf=o@-n%K0I^bms`~HLI!rmskh!A(Y5oUuR1xAY0>;s6$>I#*DFkUp)Q(qJJKCJ'
    'Nu2dS=)XVpdHQgRU2=s)bdze+;JO%Q`)<|pC+RTRLGBO2V6~g^U3`HiM38p2s95BRT@671y1#Fr=%RI|ONVW6lc4Vp#%K$3Zf>$pK-X4p7P7#|N(eyR>c1`B'
    'hMwF}w$jm1CH>qItfVYFRoR6Mvny^WAA;~-m{8`zZPoyZ8Zlzxk>M0d9VMCaA_UrHR+MllFVuQfUprL}t@y5I%99unQNI9iZq;7jcS8&}T7ZIa2tmV9m9C!~'
    '4b`#KkY>L(e4O%F;fW(K)U&=59?--SP3>fG5|1|(%Na4b74dNbAkvFG#h|ZypP?dPg5e$sq6N6G6C0Z-G7nVg6bexsf6mTXdgD$>#t9=SnBoiHoWWR>yrnm~'
    'IHSi7&7c3mK_j8(b3<Jtdc?y@blL8ob%@-U$xK28=i!Sv%H~sWVrV2yC<}nn7LKiA;9hnFzSJ-8qQ)D}rQVK<Lu`5%MDa(Ha-<hy9Tokb$ZUwqu>edAJx;@T'
    'c29B;T0ZidFPjt4bWT$Md>&ERoZY|@#mo?T&3)AbQeeqrF+pK`*1~N*M1M;}HZms7fMlD!NgIehF$;WYOxT<3(W*_)iKww$+>!VTMoNybC^$%wPYSl$kheX5'
    'i#P20aNNRT5;p%?UWBHuEo!+pi=-xw3h#T+FXZ8*bPWC8Admc&%3gq(F|g1!6>L|pXZgTy_^z>n%PtM;dK1dJL(SPDcubW}-jPe#xxsUA|4+g5P0&SzB;Zu3'
    '?JE0Dhq`#V#M#+~d~;|3=@Ax$BumMT$vAviF6@;~B-g@D#^`T%#<*@UZ@Pf@2IbgXJnyFT#Ha9w9*_E4wISAf2X5D~06Grjfk`tg&l2lKmgg=8mgkt?W{YA1'
    '4+1{zcNqsxc^cy<YJF4)coK>c(42j#T4knQL!kJN^2Y@@?@~*)2-f2b*6^_$I+M@gCUeC#jRgi4#-onAqYeeME~OYb&RyPghaK2J+Rf^lHvnFj(^BqHjEIm='
    'Lelh`&g66H0g~Y71!%O~>RY*Z;-bG+H%%6FTW2dtWa2;T)n&2`M06J6_`z6((@g!HbOv?gTebS-$3emIjaKaBP2S;Y>-^<>yhw~VThsQF=5Rd!S)?s@X6GDp'
    'T>DC*7=NM94VYXnuV^%YuD;&_cn2O1aaabo7PNz(whF>>F}$NpYi-;C-$rED#)pH-piW!;S?wqqvo1pFrF^GbfWrogp(#{a7^DbN>6h7r)98>krL3lhPuptp'
    'e9U*=q|-yL^)H+TvOeGQ4?5krx*qoQo$~fYjb2l)T$qxxt1m2jR_BhRC%)a1#HxfJQQ855y-{Um(uhcWd^_#+f$dH#gFqP&<JHL6oM^Bgw-`O<Riq;03-M>2'
    '6v$n*)^1-&kuW25=1?5EW$%yjFf|WYo+{vtc+y+t7ZE)Al_t8bY;0`)Dhqbru%L0;KMq#MukD!|JD&FmM5+{MCM_AqQK!EctM7x_WuAgc8L#TV6R*NZfX(#q'
    'HnXO~;`XN=4ZmNW079W_rLmgnnYB2-n~>tfaIS?dZ$p@iufbtO12?U#+VDnnq;aWTz%x!TV?vcR+<7gE%_D4*%*LPaz!Jiwllst3DzCN}IuXs+KZP7Q!HCvJ'
    '?Hek2ZM7dF=RKSE++Q5a&(twUp?a-`IIs0idG%@VjboAAR)igzQJKsKWQgZhdd><7&Flrbh`QpAK;QiGgG4zoEJp{JicYvDXcrPXs}SsCb^%?Xpj1r}1gu}B'
    'F>~6Aph`kbjrLMS6Z1qHC!j5jaYm({OH^(n>Guiv!lOwT(1@qLplmK>_5c>`{a9h{;aa3;_=$fz;d7u2P=W9u9-Gj4mKnlt3nz#&%sAhU7WVSNQ!lWDJvQhh'
    'vQ{jbuu5>=nDxxOe~I?ItAJZ*;haMV0ZbIYUMpHz;;-E+u1QOHZmWL3MniPWo?&^8^5o5q(fm;+J52I2kh@u+Y}I|xP1<0~k}4?0FSp5x^!WuAqnCTYf4tEo'
    'Wb6B(@Zte7JHH{D0kpKmZ#K%{oHhYCPhv@TZ40UzVL?sGhZ_BTwrGKexc*ldt7zdrZg2n}jaF~u#_J{)E71B&yMS-Nr9>z#Fh`#<<1(m$1YUI!bJn&GPT$;y'
    '7kLBcMq>$cWxuUAWdnCiclp~YaFQ8>9a-|RG)QnB)dOfO(}=b9_82kBev)*E4tKIH{7P(6S!@LuV?d!viAkb}!lQ@Ze&k#R;Dn}(BM}uijwkxf!xQlKhWj#g'
    '*DHUWIUlfy+)W`s=yJ*dVl2oD?b7wQcQ+7f*|{PIGM^*0-?RQLFoJAy1E2BGvPF>{(nWO|HqiY}5G~Yp+UQimxq5Sl!1XQa?gpCt{b1ETsPlC5$6@$TVwP&('
    ';wtA5knpqq<?l9!Zk08#)T~C4<eni-b`(r77<61FGQ<Cg)FQP5ZJ64^OvGrRN0lXARbLXzM5LqMUUr7POw(`^y|>oCcamJ@U>mm{gzDRTxpWSjosD9^7;CRL'
    'P#!bx8#9Pc7Ot3g)j+GFUQ-AmF0<p0g4@1B`l5NI6oS>r%*QX81}T<DShnBU?>*9I<nB(T`~$Y?zeT4axWlk!M1>3>1oy~eZ;dkJY@kSTkvu0EEh429%J04;'
    'iv5CtZiP?6!zQjx8&a?}Z=7jW1Ec!9gm%yrG{WJmk5N%{8NSutc{#&}&(l;p<tV%ZC)2|&p9DnbU`ciqSk~DUwl{*urb|cJ*!Q7}7(e1k00_Q-W1tuxMOF#w'
    'wR-8n+L~4&B-#zFns^NbdMb=AjxcD?m1WsYOdBTb_qKQ1r<0YJnRQb>+^a(%{Z*S@4onY+(4m{93E<)L7-qd@0zqk2Wcz)5FX;y->cyNEBdn7lK2_|clk_Po'
    '^o?+9Xpb6Bh94HJQp~ZTG$-C7aNJ}Rk|C)iePoBP*MMdmK2CG3dTOTTx&qwe@5kAdaTJ}NQ}L<cm=30e`(5LKPzh65jZSGYj<_ZA%Sewu#s==qZ}kSDY@$zy'
    '1XlIt7jxMh9$L0$+^%0f>po07udPUcWlV>Qwgj-tJ}s+ZLT3h{M)w|(@2ND3Ua;eSnOgDK70Zok$j#`J!*h>;FxkedM?%@u<iMy91{Tk}ssEx)Sxm(HDE18J'
    '7==DzkRu<VbgDmW-LprsE%5Zfr}+@(&ZI69t6CvL9zRlapG@VKg7G8+tzIPTeXiNEv#9er(CHbZo1iWL@25|Km3U6nVTM2=?TD+=r>h{cN6-RKg4OQH{$+KJ'
    'sQ*XUuo%q1subjWN8*Pl3a(A}z|R9$>OTJwh7y;2aK`dxS<t!oxj5jqmM%r3-&|CxNE_|A*1Gk5`KMt^+K~tIq(Rdje1CqC21)4apvhisS61j#?%;B;p`!Ai'
    'R0>RLP%Q=r8KT|Df5YfjSbyP2@c|MkF|}yMCPKDj$2COMq}P2)Wm`+|GcBv9(~Lo~&#`~?(s`T$l7F3|Fymk_(+u8C%Up5v6nr^?VM*^~*=;ui>q8h7gPCYG'
    '0-VA)<Xg}tT_H<?(a6h6N!bUL^{tZT(9EH4OrGZGc|!YW=_)U(mz+Gt0h${xFsa1^RjG4G@LlYpHnGRGQl8jN^)C8lBUS&(P#<XN^Vf-MIPMcmRXq?Bb8O}S'
    '8ENz>4L*U!c)0DrF@}7&0hPvWCu1#!#ENbf9xCwz+Uxe%XZxNQ?xhuT#uJZtIzSIAZ&2T0?(KD;9!}xw-2vT{(OZD_o*BPWD^Y5_llZvW7HOqaaHRRWv@5cX'
    'cEHjLb@nPcX~WT1j+YeBz;_e{HEKyV@-6<W$$w|tr|?Ey!WgYgR47%uOVc(3zYgz^eZQ9~%WN}y-5^yP#=RlG6q!aw&6t{n0etRkxU6u{RE6LYn^4U=-tG^('
    'uAPPzn;uuk9tJ~Kmzn0~G)P!Pu2cZe_NEXRsC%bx*w!d_0lf_fl22+ER{L>DNfhIN1{%h->?EkG{OOH+CEe|Gq)|lq=apxytD!;6V!miTdfvjlClr_@X*ynq'
    'zc-}IF)M<eu9o~0CY+$I_FWU^;;RG$>0dE)d#vT^J84PCp%%|#Ye!@WRMbcYtm#r>tkd6jL3pTuDN&agjma&~f0qC&ToN&jW=DD`WKE<GNEZXnTP5!O6eB`q'
    '&~kk)aK~(yG&cV&M@v1M?Hz+xrk%`#hq(0o+X!d-(iat~JOEyTuKkgk`o_QySdNTr<_Khh()Fn&US>5rWW9!Be|)aI#9>PeXOj_-$qMjaWf5Qf597*Msem3+'
    'kz`1eX~L(YRqR)gYP-NM%ci82l8s4ttiJ7tx%RPf=+qNJ-IEE>&L}{|fal#OtQ=P)n7o|yLN^+ii|G&`E4&Fb+qy`N0l%)c))$T=K`nwGxMJH*XL3v#JYYeo'
    'XGSc>YLU<j$52nd0%R$OE^>-Ons3wDjewFo11f=Gt*#~U{0B#mdrNa*Z=>h4r$WFJX9Afzc#*7eW8%;FvKdS5OLWeuu4d*L(B!pyc~W;;vX&SkRhNwGGJ8F1'
    'Kvm!TGe&#~&Wx`^hG+SJK<}ow;DB{dfbIfWeF_9>(AAs-)uj~#DlFR0G1CbN5-yLu;iFQ+h1NCsq(TjlD}lmk0SnZ3e|cNMQg+*^DtXITZrnCb64i{=b9eqP'
    'PX|FtX#P7oAOMmC{1u_H^`X@VSv&byXS9R+_awJtHD_NDWHIlQH808-*}z1Z#RRzaFTkn7KXMrZeZWGKk=Zu7e)_OwPsT6yfp{(3am-pgRCHh){`jNh9~P{s'
    'P5gZ<m1#fO2Z>fqTc(LSN>#;^!QaSE=TM`2N=VDts5s|H3a(t3XS*qGNi>XeBEby4l{^;_({Mz#8p*$64?9}2;l~e5dinjg9bm*Jl2`H~<a{^#LMH2bbDVyg'
    'V72$kW#l-qw|TOM4+(@e?K#a-_n5c@Z|6nc8gwXak^yZ%^WE5$7}?cqeBE3JIO7mLZg=|@Ijl*Y<f<hv5>M>r^fXQ@FcIY8#b#<;V>C%D-A%|SO_1Z@uv`-^'
    'r^yWsp5@xzLx&Rx%XXsnF$F%I{1B}I<;<W*^-bA~0+%5l)M`&OGNHgaJ?nUnYvbFN4|wPN(Ji*2q{2IXJmg>YfGB<dT7z&S+q_0TCUs27=?(yyLs(BmIxG!;'
    'IAB?~P7|ypbvP8PB*S|-j`uJ!NuwuOj1wvXHU3qof+_I8C*ZUSTZ~^$@UJvU@v${%oH%Rx7VnO^Wd$=7in&AWcMdZRJd?Gi+kpGqozu6e1E~GpCNgmTDQfM4'
    'ZFS()5W>E&vTj1+Jxi0LU+r-bDzGKu14wg2NHg7QX5)usLPL7BpGPbRbrnA~XVO$nJUZ!qdK5!Kgx;g`8^>|}Z8<$Js`ULCI*FKu@YN9`oXcgGTV6X|{P~hw'
    'tT8_bPo!@yN!k+-PV$xa{1$|U@)c1fQ(^O#JXj7o0nAEx5<_UL>ogBAIY)jr!{HZ1=#3)82lg95lcyR~jVjU|0KRp+OUQb`BJy)$;c=0l_>nNY9}ZZ?OIGu?'
    ';$Mm9bxKE}D(@`an&I;Qtcv+%_C~_m_^|q=1u-(8j<uu+A@JKSJE(x#N*{?>V<&r_3*8>pqe5qSnkU`Tp}nDlHsfzhYW1y<-R+E0i;r@Cjt~@zSM;tjMI=TI'
    'B%_42pdTrry0y&3O1P^8v^GJhwdcmL8gY15DG{)bihzw0;}Ym3*>njH5aZy>`WUwG%tA>rml5@~&|GDe6#YemjrfWs^)(M}t;SV<;<fZiWl<IU<E&e7mG#1L'
    'my7A!N~pgEK&tQl$P~oLPtgg=i6gs;9n@A$%;q<=_5JrCXRvQNHsC2ZPYHtu?h<j<{bZ!t2<BclNdr0~y{kP4<6(NrN7Ywh!3s(H?F2DpRFW<wDgv2s(qoOj'
    'I|dQJD+~by8d0|tPY|tcBR(mc%vW&+6TVMF;l$kP7IU<t69;N<g0V1(6G%I5^!KVO5~HPZ$CfP;FT^A{RHT(B)^NKZg4(2auACN3G=I<oRk_+{xz{5VE1+XZ'
    '*7sv#Qt3E(qjfvr+_j*Rh;aqr=<uauM<Heb@AL`0GO7rdmO|@8vJ-n@S`6zBc>f-kCadJ_0$BuC+cSY*^xa;w?pyI-wrGy1Sp>J>@J~xKghO8~`$O~n`$6r&'
    '$fqdPoYcu|+icDjAx@bsrhP2(okNp)uqU)f->3)EIH3s!>V7+n<Jv~O$&CWlv@2H&WHOjHbcY?k3pF%Zg@x!DK8+&a@1UNAD_<=u6AtML?QSra{~W2F^ntoA'
    'R#RJIz=BzmT5P1Kl=c43eVPRfaLdaMA7>(hy|MuS^_RFm-vAtPso4@ocW=^sq|F4YH`?~<OCa|2DlYuUWrLN5-=uYdNnl27bMV~t1U44Q<We1{pDZ*?-=(x}'
    'jG2dsQ0&5{R*^;8XGR6wVap6tM;r*|avHcJ<C4%CX0N@R(X~-^RPI!E#a1Y)N=45}W9Ik~OEbuP2t*W?CQAdh1pt?gTaE2~E?B`jFSp795KPh`syKF1t4e5&'
    'ZSdiK94QsEXWG)t$n61IZ=cSz*=tmV820czAx|)@knc*}&G~E?Lt<l=Xy_JmBD(ntR5*-Aq%8og(~t}Ul$gge0bDQVZ+W_Jb89eEhFc90HB`H3=}w%)ZVr?h'
    'KD~=NAw)Im0{dfOoVFZ5LfG{?9RhW_fsB*C{d&b2_u!e@F|V-<T=?qr!lM*l+dwj5H13D8_S-Iu(P=)7(cV?YuyAxn$mhG}tHyftUmYJu5j+oNH|jJZRw^yV'
    'e{gQ7@^yTX)NCiQs17RA<~8kVh!P=BqhloY>bI>4Xnq387%(^==Lj`ep0e(WHTaJUo*gec>f|LP+-xEP=M)&RpmTD!i_h~wS*&wFz&)!c7>h{4MNE-D1M)S-'
    'bzArfOpVEBn-X~BwjdJ%5;3Frmxjxueb9va3q|6aM1)TpNkL5VCL(CG(ngqwpwH&bqoD%-+Olhc_caPU$|JpCt75iS2|Lk;SdXB9FDsCMm`tnN&V%Wjb97cV'
    'qDVGG@Uf;%9`pR2KHz?9Mq{NRRgY6$N}zE4Mcy{-Pn~RUQd5z!Emwis%I+sWN0Dh$X-bu4S+@&@?P}u?oU5hpxoq{{Qd%RR84v4<toz(FJDg6;Fd2y=Ib@q1'
    'UuQq0BMZvipsJk2=`Huv`fU%f9s#LDnyz9lHY+Cw{}AA01$->DWR`k*1FS!)SkKawqdWz#1IvVLv-RDm+p?M9NpLv`aWVgS25w<efdu;vAM+aohTe)~zuO^y'
    ')%AsH`?#B*-~+X<;0G$ADx-pP@uo$W2~#Xu#>{Hk!NeL113e8SE$_Y?&4HlabjTlkOLR5du|4<rL*J)<ezI8UDZJ&e-u&<hTqSkAwmmey5>1|P%gJPapkAv)'
    'RLDBt*U9o8|NGFH@#YgG#QwVmUydYn($OZ&JHK6t?%D_P`*g(_+O>=3=)q8aI0a$V*Yf18=%HLTXak5l5Y`6A&b$8Lc#<%gCAdw=1?lEXi3O_8K#R#Qps@nx'
    '_k96EBW!bMIEL>Ct7n#C)aHlG*@qn+Tl&lI^*A9GLP@(kr1>JR&WuE(Aka`Nyn&mN*PfjGq*7`7zck6~f!rH6sWP3;A9U;F1#MuJ*G3;5Pm)lM5nH$Z*}>wb'
    'jI_<z2p2P~NpYi|Gmpmj>uar$ce;O8cU}1*Rjvfjuuziu$=vRjsLY#ZX|Om)4aqn7D#(_tw;l-XD-LTg3kx9>#DgEidO|_0E)S4uEyrFLC}1eBrqSqQ-)<{H'
    'VwC;RPTh8Un%w^b+U*7kJesH4mqFYFOZ*Kn@L6=KRw7A(h7Bank8`^&z;@_59dwvnW(S~Fn4H*!AN-}%8|4l=yrL;1ROiA}V3=AbdzwEAIyFMI#jWaJwN7a^'
    'U~Nb%&($EW9owLQvA|tkB&Ygrc7Gv|sh)TZED6TB@LDDMdG{c43wo#UudZd}+>vh>0}$vZ6@>xY@by1}9#n9+!wyIJ<#10L(OuT0#NN+WoxhFfSvH8h9Xx{4'
    '%2`QyeVorS^uf8Y07SL~w#_&Kr_W|Q(zhWo6C<!LN`>LKM)c34QnT{%103?I$-DbXhIELPWF40l7t28UE=DtIZV#ftmLOj^JrEC7Z~BOXqCuV{RLyxms~qv2'
    'd6wS%?txTC?;pVQHcHJZT2`{RAA#^UIHy>@-{ebKe7dR}a82F3o8ek(YSVWu`h4dQvtfSi&y5018qy-)^@d&mHN)^3<fUQc@-zzI{9LNFsAq<l?#@{_$l3YI'
    'VMJOkydfm{e4d}c-{Gd6gqe2n!=4eiBbDT4^TsO2<Rz;4#pjpMT!1A3b~p|@vDc(pw=;F|V7C?a1UP<w_^tr?AMQFFP-&u}P_f<a<%Yh^uAait4?ZJBhSrxk'
    '1<zc@cl53IdFZ5|v(xBnGrLWNKd?i!HKe`A>_RGnry%SfXVVGFsCwK%;Wqk%<xw*&VE9l3?{<gz^&*l5L_%oE_!11pL#{pUF(oF>0&SS%6s*@^AW!~0WqvRJ'
    'nM^d`Bq-koS;!}>5Ae|ymZZZOc<Jg^83krQVUb1fxl6m~=sI*Ut-#s5_FE5~!0TMFWI!2f2Cn#Hv74p$63Ry>w(=V9_Hd3>ct@OW<QI+6eo1SXse}((&uYb~'
    'L3?aIzGxz!XWKW2lznJ7Ggk>tA=;^zbUu~1z2v)Qs~L6zGyt6$_@YXQm{i?K{fM*FQ^J|QmkVZMf{!0)Az9#Q4LRHbq$u~y5o}Oq;FOLI1af&9QePM+?x~%_'
    'X;@XODivsvFeW<OoK(QikRz$5>|kXQ2UheC94H_`Q!09Fm9hkP#tCTlZ|A=FL>-}Fqh0Z~MlC+n(OK|d-Fd#e?w_KpByt3*HU7XbEr<*d-VAuxz8_^);1xs$'
    'i$b$r5Px$w0J2`y{rjMambCp*55GxR0aDZN<)wP^58gS<h4Z?c$gBLl_3Wg`BKZ@CqU<w+gq9&BuDLqYx=@#5eHov7oRf3(b4!Vg{X}xrrms=M@Vi@67&$vx'
    '<#tZ*mDhD1{@ceNeFzdXuNx&YWEBpzOsyIEK3oY!xpg6|rH&CLrqK`xtb*{e-+VAkeDl((b0jJ0<}?aQ^qaAU?GR(anzLVPAP5HF=6Y0gt~rGA$Ou0RNNL@*'
    'THm(+kTs+*eVB}Nk48N|hMWHqQU73|D^pDQsWhhsJ)z)aTlZ@xu?wKt+QF`w>O7xo%kRP~0u_-a3Qr4kPTdY;D7OGoE<3MAbYM6zzRB^oYi)X<Dfke{mOd5S'
    'Ds~^`$@`$Gl|0z5C?3(w$fd~ROBLX1G(uSJ?wk|Ux?u%!#UZ`n{xw*Ga|VTDiVD)pH>W+s<PnKKrt*Z?t(GMQ7ICH-qb@V1060z4NSHUiM*Zo!_w9?&{o+D!'
    'XeFpwq{MSyG&~GXW4^JLs*uFn{U1UKXD5JJ9ZVEKIkdYblQ;PORge}C-(H6~9ntnjda*iBc>L&3PvOZSydLZVh52)R3}oS<qmmK0lgeARVW%kXXIFf;mcXA*'
    'i<gBl6;<DiDp+-v&N9$d(9o4sv{q2Tlcy55n&biJ>!b?Pib+^$6dAg|3-gJ`Fly-P1+2O1oysCsxu3AdGw&?+N>-fvtSpxs7dvm>%GiGNVopj7`$|S*owCku'
    'GltmF2ilgV-jjbRpJ0M}cEAd)^SJ$QbnY+1(GvZmX`2g36^xO4-w(t1j0#o6S$$%*2&6F5-s-U%zKIxDpmo<`+~>D`dIyK^K=_Lk`A!6k8a3iHhR4|@$Mout'
    '<8ri7k$CgXu&<QtXS|#FfdDS_R3SaGQ9LcpHq@Pk)3my7TBndwWl-BbryThWynneNgr$_0Ot^V67<xE^r}?)8tl&EyS5nkyfoSdqc=oM)xgKV)1Oii<J|bv<'
    'R)}-d+G)Ze7>&Tjh~L<zxv0%wi7%z8G;Shl@<`O?Ur(<~JWWzHi*8?>-%p`5#aLW2v|BVK=_uQ!48X&~ImunjS-Eed7;xVvMh+tw&?q}+ipw>4R(19l!v-jS'
    ')^Q>-`aa`c#|PhzQ2V&c-*qWp{`*f^#@?6m=IWjV)y;HlN|-35L!=>8hAje`$y=a2g<6QgUe941fKQQ(cG_BTp!^EvoYO)Dec*vSD4iv#9-7{o=E-k6B#{+k'
    '*XOUKK2`'
)
_GUARD_AES_KEY='5ZmTUfwLkc95mWUnFERXAETOlgghk6er9sGUl1XaGis='
_GUARD_SIGNATURE='MEUCIGcPOKuTp0NaIrxAASY4NDR+P8NBFuDC/WcqYC+PpVkgAiEA8piPAy0cX6VnnoYk4biKqQLNbxLCLHXXrETqmWdRx28='
_GUARD_PUBLIC_KEY='MFkwEwYHKoZIzj0CAQYIKoZIzj0DAQcDQgAEZYnRiLB5soes4CAA77R6P0TzbZsMAPPj1gk6o518Fb3dxcknPZS2uCKtbzguIpi/csVr7VJre9DWM+wBgCDyQg=='
_GUARD_PYTHONS = ((3, 8), (3, 10))
_GUARD_DOMAIN = b'miaobo-python-runtime/v1/huangren\x00'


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
