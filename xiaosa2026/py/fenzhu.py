# coding=utf-8
# AES-256-GCM + ECDSA-P256 + CPython 3.8/3.10 混淆字节码单文件封装版
import base64 as _guard_b64
import hashlib as _guard_hash
import io as _guard_io
import sys as _guard_sys
import zipfile as _guard_zip

_SHA='52aa19605cf575dfb1f216d04c4ab24bfe922e9b924ddf4c304ac6ad2373155a'
_DATA=(
    'WU24-lyta_96;RqySj49{k?MGKzPI(BcI}872pGcEk2pOx8c-ldcM>rs$+PBBLjEZ&)$;|Al=wiJrAV^f-<wjaWvKbY9m#ElC*9{2EyX?O-w;y%rHe;<C$D-'
    '3LAtf=l)2bqnPT7>BawfJerR2VI0)H+TcL=e#|Z@%@-;2K_W%c$-K2oQvq0;4#;JEsvXc(zzcDB6O2QjW$Pplrnwp~xe}#kgOQ8CE7lysh>{|I=Q%OjmV#Us'
    'F@S#Oz@)w+Rfpj@XyPg(A@qg|9p8mPMVf-sjR7S7s6PheojIwpe|wO1i&e98n(26OfyN@1kUo;o%jQlhEcI?r%Qj!bwcSh2R;_M?I@nX7Kpftg5zs1`>$#6R'
    'T1&7GQIV5T=|QhYn5p-AuZru>de?Ahjw4%S6R8FhQ$J)G`z|r@uYtL<%zdXOh}#l`w8+s{G{NQ39ebH5x3~1H8&CXgo6pAeh2z?dEFi+?r|!26OmJ=sx5NY}'
    '#W%XAMzlAn0fjiD@Voj4s*MrjBNL6f#TMzQ$hY1NwA1XBb}LQ8=`&c_%XC43Ca?&iAG;-entjqE*Y=2ze!*k{zM^QWx<|zFY&qVmL>U7oH=E>kI1i(WKzA*A'
    'Wc&+`Q>{w-bY3#3p!XcAeanc}S)8tdYmGf+3E~zIOY6zAxxpgrq~Pu2D6#XB$i+ICr<}8tn(Coi1^;vOkYVSkm8J~M>7v|=@#Jp_(-#cA`wxu_(yROkV*$bh'
    '1&4>Z)MQhFObo5gz|%XJdpv8_HpGNko1tHchc>q97D`|7Jj55XAHH~=O#&dSxDzbN#nW%cA}o&|2QE(Lvg4uChB_0cM*oXEI?F`cP@Ie{!)AgblGmHUFXrPB'
    'dH(&3jY!HG-xsu6-U5Q+d?8)3fe3iTQYb|zVmvPV`>XkoOrM_j!*Ljz<F0OV`*|&!;EpN|?OpB827^b0p+pefy<>=eNWC}U?dWErKuEDV*d*!s+r^Yw66w_`'
    'BKa*&^uS>MycqB|g1y~DP%~JmEQE5;Q11muI(-Hq%oy~`ugNS9WQnuSzYe=55m`6^*nOiD{AWD|3wfa{g|NTM(W8?6(Ac6IpoWS_4$S6wPa_avI9iGt(o}0s'
    '3g2KbLGM~hD7nV6HV`ZkGJehWMjfQJkLh@7im-g4pw!I>aR(3x#Az7M(ZhM(sE}&;Pak;O5}bQ=m#gjF-a!P%7&Ps`xOL@xFu%C8h!YhhCytL=1izH>SCWl+'
    'b8_ekXub+v`z(_4ey_rE0yZgWR1Und)qW)SE22CabeX<Se23;Zt~Q-lEqoAjfCqSi(M<8^@c^BM1YQv1Q|iTWojP7Gx@kHI7!Am-wbR)ZQHqlQ|K~_?tKqWR'
    'tZb66{Rjx<krxmEWVv9SzP2V`ZRUw?TsF9{&Y8?$0q?$CPgl-ig?<M*`WWw?SnKDS8XC60k-*gKXTV!sbvk5}p-d;<(`HDEU`Y?5k;TMoazX~!$d2<|e2iE}'
    'kQ98dNGaHwws$s6zKJP4ARm3f`M}=OB~Tbk!^Y<fRV2aESdg**CX8Boc(#eoyW<;KmGN8!>UTGrjJIhG{^$S9G1_Kik2FyHCCbw)*yT5PdC#Itf5FplxakZq'
    'v2~*Qut^%YaEI<i1GGM|)yS=tGJfFpROd+j53tS7#@yp0?(L0{?sL<?#js0<5O>%R`)4YLmZ%~YJFT5Xv7WJ?^oWcG?9V&xiJ3R>-7)-M2@`LcYgUU8Q=QXl'
    'yLzKTFO&oL(i__B(DCYQnqg7wGCDZpD3s~Ln9^}SO$?_>eAe!vR{8d?!UT&w2`Te3WniC^PH~``zMcZl3w8aO6IU%KT~7Xu89+E0L)X2HD!;syI%N!HKxM4B'
    'vN)q4xg|wsnq--x+`|jCm7yO-b?tSD0Ao2o|2kz@r+&t;VR@07lVeI@8p-YZpSf4WPwDA%Xr3=ZC${{jZN2Y4F`Xb?LM6RX(HEX5waV<N0GR$rQ?O!a9U6%L'
    'ewsW^&w=A&9i|ZCuT$>gL4^1}-c*@C9?4wVF+;*oKB^9^gO61U`ekCExh4*2eQq5@=&EWZEFaf<y0H+Fnk3$Vy|zMFAkZD@q4w(B6STDg9^z8}vV^R7dbWIn'
    'K$of=Q__T?4#F9Z=_D-=@NJN+f^}73|J)k9D}jT6!{R!J7)Tot^gs`jPW7OGK`Tx%CB739eMpd-B6nfv`=6Exa+Fa@qa7RG-hnRW-+98J+ljT%OG&LKAzqG@'
    'Zlif0CDJc8Ckv;`#f4}(9xGZcKQhsm8C)a3%K*-5t^yj^aVIj=CFC}{=xTfPUdt4nOK7?x-r1NS8h8Y%Y*9cA4;q;cu?N4fD9#<FNp#(*Sc8ebi0D|+MQnno'
    'm*O){VzFAS8Sw2*@S)Le_n%SIxUJzuA&OI}2-UnyIQ*It*-VP&S2aOogrUmW4XC=+%;Qsj+Y%R`8T_3v-*6p+woMx47WN?c%JhK=%N6$&XdelbY)_1kaMWrS'
    '(q#!FpJ*k?=L`PG=XzQrOA~tl-#mOxqhQxOEcY}f>9<2gmbwgdraA{-1aY_fPf5NgkQr;~dCqQq|Fwz=z;&lgh<PL!j9HG_u6XZF>nqy8FRmj5ZWzh5T%7db'
    'RU%OLLaX<)+Zm07HCR}ML2nO^9t-&r0K{OG19@TU(%s-P_Vk*d-WU=I_iFx#<;;Ljr3|koR^tOOpu;?4>YL=RQMFwWbY*>}()Cy0-|;c{H@in<TY3I~-wT4S'
    'zg*yj`r#eWdTpY3+J>3RnGz@H&9ad^pgeYLkuBua?atxqF~A&6w2-uKJ~=#LG#EAx8AXr3CxVD}j|QfLh8SMBp0xV@KftLSe1IDKM<o&1njG1QprL1mNZV}b'
    'd96SV^-6eIgcZiP+p@>!{n<O&h1w4?3F|sO(Z1`8r&=e+ib1HsYGl_9FKI0{Y@V1N9k4jmU|USV`?VTjcpjwVi`Pol2FIMEKfNq$oRuBldEado2?jrP*Ue}?'
    '{!58mfTGd(PMeEj;xSqbTX8w>Tl=@0PD(~h_i*Z%HdJLsa1i(2vnM>tN+Ddg2bi^%aAu@TvIr&;G`W)jdOwl!Sr&v47df;HKpOH={a>flWcl)i10#xkq|9*e'
    'mw|T3lODzGqz=1E!%VCFqeI-e3oIx(dCq{)M)nO@RquKI;DuI|UGoATTYU(Y(1=al;cB~?rM|OYy^&M&Uwl1?Lw;=#^m8Lq6r5mz5?3adXyF2{PI9~}Ca^jS'
    'pRl!H5=db_1o~%!(yj-s^^<R~=fT~Ur#{XF)4_V1yV}^%$<iM0;jhCUkAm@<t%YZ2tgdv`@bohIo!P1TX|#lAq~~%L=L`w<Kn0<FEj?y_10r>5cQlie@aWmY'
    '&EKP()A^3kRiFCcZBr0T5|neAa?votWlIKGQ5%GtGGMbFMLraS!5TYk<kc4OZx47<t)F>UXE8KbAI@vO3w~~N`iz(7kK$8jKsiu8v%FF}ppkPg%ltCv@a&UZ'
    'YNh}FSk0Lbb8iXkj)p&Mo4|OKFy59Xv-vP2jk5-$X?whb(9=DU5ZWXqq1r@2h#=(s1Yg5a3baOQ`h13m&uDnX%}*7Ho1%nNBdxakyue15wSCd}0V~cRh^_GO'
    '^t)SXFo+vF>DIFT{-$n1yI&`D24+8;k^hc98Z9}HpVeoJo=M&Zh`=N8TjR$w(Kg556MU$jJz#?{1==>zq(JJr5taE<r!|k$qD6EUp2dnM9U?t(*G5#p<3P4M'
    'B%)9utC>$8PALDrc~8I0-K;{)9(v6ML~*y514z3);(4CPcEUl4D+d}O2D30KBD6!~db4MUsK8iI0?hW={sTdi#3{ndrB8V{hmLw@*G87my1_;CN^prvb$P>M'
    'Saz_c`X!Y)FIPFx*p1t(Jz2N0rpHbQvsaN<8{FYFtC26Y8IIQavb9U(=tlCZ#s8&S+YP39#_Yf#2@m|Cq5pT1TYP{mO$A%D-FviV2*^?ssELe&EdS+eci#cK'
    'R5eL)gn#&LYMiTc`NrLANobvNpJ1@O2W6yVFFnlD813$T3@3W8q_~ATD?{Gweb~R@2~bVxJw4X{#+<DBs@D_7&WdTK_}@^VJ{$*~6*<2bSiymMmRo^%YR1mm'
    'mp?#OE!~={QrP>~0Tn`BW_B4g3azAuSm>+_SLzF8*o@Z7v-+L%ze;FYc(;y2(jz7b%+2D5xW4f0%f?w{VUO29(lFuNzwhggRg89mK}Dc<*7daxx~Wla_W)TB'
    'q+X5qhUVM&`0PY>QS~By0qm~oXtsM*pDV+0hixnTIaKFKV%bz7ooc|3LX{6zG_-O3co=at7k@-5yzpjBXYM4-b2$;Iersj}Y%rM16k5zvC=8$n>)?Bi4STw_'
    'i#-kWgtfXE2`Q|zBdxCiG6Hp8%6etoV52qq;|UG!Z_Ze$z~c>6B@CkO^9H}T{fgl0$Z5(*+H6V*Ha#B&OO`e(BA7f=z0GjQ1bR&u!HxbJR%z}M{8D7PDzcWq'
    '-c?WF0~0>J(}LYdHg-i+C7tfrr#4*tZ+acQMMmvAo2^vTnEDy$pH&sviVko<6SA{&WtNGa7qH)BEu^B4@tqz789BROcOz{&r*oI&#g{nu7PZdk$BY~?YO#rA'
    '!I>pR$pOT<gkU&eLBRI5=&I1JfXnxv6GefUi7g@t7LHuNx%1jg;xQ=OazjGxmm9K4h98GryOBVpzZY?`O)DTf;J;S~%is4mm-4ERUcg5;t$izPav)UzlLh~>'
    '%uHCmTY1Ja)rU|Ur)PgO<k8)`hZ#QSrd<CkDhdgRMpB=Y5ac7!@akB@f)*8NV$hpSRtuY=7hwyUY`3qg@~bl-Det^Zu{pk)oCe5VnI7u(C^$No*a~%&8Z)aU'
    '$e1;6vAy+tKs%qu5=wy-d+IWRR}xe06#s=wY`dj;svobM9h;d?3XX0rfe>c$1>K>o4e$whm~b3r6HFuJu6%~kGC;ffXt(Lh*QdUuUmtm4Q_wCb_`bKf6ffQn'
    'GK?*J5@-4YQxr9xruxss0HZRV41j3~iK((s%dGZLG-la_Gtt~$=+<6txLo6**a9qP=CG608dW7VcBNAWQ?#S<0!w}Aayr^SJ@eGcdG>4J%MscP0R`D88YAqt'
    '-@1J?{2o(rzh^*9ATFVU%i&OyiD=jU<BQhz?+o0~yE){ygxSw05j+|a4ypRzCFlzG(Hk?f%k;FUuqth$Cr573^(+)LNgrQP5HxlpKkSsNwwI8HWwpaCgSn6J'
    '!Jdn^iKr&XM+6$m;PV7f6=?#Hm737#kDgKLBGk*tD&q8n@}Ia{3x%qrt#FfoJBIf~4;($1GfRH=i1#Xjtl#sxGFamvvWJ^s8S~0$yeD^<mhbCtOoTnt5_|26'
    'N;ur0C+X;5c1p-5;6+;%G+nCFl<h<9cNldtb(NoR1r&;-UFYNP$NyPm_1H{>s`tJ{&GKgWG#Is@V6r8n%n^!{Yx3*#O?Ny?#kk5Z=u;NIX?{<aiBHse{j^Dp'
    '2&~|r`EHKy1F6d#Vb=JRf~Ou_?h9lSl`XqA9gW@{w1H{jV{g{ezyU_zegX7nUPnZ_35~p{oDI&2;3SG)PPhx53P5-yN6XC2sNxQG%xc9^<fN#L$BZA&eVz2Q'
    '2bnH7N3SmwC_1VE<?iW&WhiYU$lHHGD5H6i8Ls7{wbK1OU@$wlZ`{yI0jNW`m59=hjEv$HMoE>S2jguOx9{+CW0;I<bH74mmN0WfhGkoEKt+7$fI)IU>sSbt'
    '0rtR)NwG4Nd`l!m?g%v9>Jaipue9;d5_-bQ)NE)mfHB$w3LLx2&NotC3TA*{xC^sIf6DjvI`rfn(Oh~5w(=ZURMC@V#J89PCcL5MbIzHRc#a}1`&N+pU2vJq'
    'hc{CYV>8pt-A}I<>t(BwN@CA}KP>p<oCd-nMO#^X_z*%?PIPMf6NOMee{uQ*dNTv}P}6NL{gc})L_o_hm<(qi1+)c?@|4u1s8qNf|I~NG%6Io5`ccUK5q>CT'
    '$`Q{>r|NyCwvMmSM*+n!4bn;0y?$g_RK#0|Hd$yH{~c*r8S3bv2L?dI6K-dQ!>w`0#o+yed)T=cz7|D&&g}+tDRj}@UPA@@Da+<ljxv1gpKOxak{BP#`%vGC'
    '>e~Z_QZDiG1B2^gt^2Jgw;#K(#U<_X9+@$x4fma-YPX)(l8|8=gr5;v%!ZdTcHV6p*J}4nG^c$LoCW2h(?x^RVADkoD?a6uzgu(-t-&L%5Z0-B4vUByFOp{}'
    'o(c`Z$>Y(1m)XaC29kC*kUvp!z9a;ueoL`Pat*21SDl!IG!n8P$C9z+P1=Cf08Cs()EX++3i=Kw@FjD=S{Bh7!c-pzYtqrfyX(dr%rpeV6jpHNmR)PyHeqH{'
    'w}SYWWwPpBXSs<e^Ecmz9v#iuc@D9dY0}O_Iux?NbfD;BpV{%HlDFkLbipfmI21u6#~LJn{CdGk;=JoP6o2{e&kqh!mY6i6f4_8V%|}i*=g@{#7X1^^7Dm5K'
    '6GNTSoyOb6NO<TNc!)EWWi86OSv_&4zeipvZ7Cj^y6se2_O*vxv(LSEyQ-1D0D~xdy8nfb`#(f#!n-LbjaeXMG@wLP-%vc}=z*NUj4sgjmSS+A!!#p}MB!*|'
    's1D90X81jIzN(fvqCnQ;qawLPY2hbsd63*pTl>geRBD@et*eq-ggR<}+W+QORK6kCbG`id3TBw^#FU&ksDb6Qd~N`SDE5p~ul|;Q?zQ#X#?82uuJLbM)%twO'
    '#N-8DjP(33qEz(Ys%?fX!|OK17FEO-dO6^BLnNP*niMY2Zuq2L{>ZIk7H%(QX?_O3S+9SWS+(ZCh$$b!+T&O*MBy2%681h`w4=aEc4O~5gsQ~RH3rmks};K`'
    '%WeOHvonW+*yyX-|DiGlM_#r4sPGM~#@-wqSE!p5JBC<jDwM?!gCG1mPxH8AlFLAYknN!Nj_1ue_)j7Z_Tvf7733)|9GoX(<HU(u!wI$Y7X%$&C9-`B6#62@'
    '01KgHEEwHR0oS+zi$sHP+eabvl^0bn;3Aeo^A{}(aYf6yWgcRCGW=xWP#DgEqcoZ{0Q)Aq&mWp<u_iN%d3rlX3T;}Hwp_%y>!3_oN};LPHk|-aL7)~!2g<M6'
    '+XE~+^5nrM^(x)MH)dpkR-bBuxtZtiW1qZ#9yjX4R@0@qf)Cp;+^t`n#4cJt9z8Xpi&99W+Q;hVajy%PiJYrLZq>m}Yg8I*n|nE~BD|c~zB&6yPFt?Hv;E0%'
    'yztX^xTVdZr>PFpmc7lxx1jIJK!@P!@&*S*eKFlQuriLMyXCqzNqhuIC27}yL0xkQQ8hweY`$j<u&QB|y{`ZaC5H~X;Dn{(ZYE5YW|v&J|1H2WTYPzIpxvy5'
    '0QKH-hcJdviLXQXGD~iGTbL$1tv<e{R2#~kRw)>;!MwD8wWzUL>)GuQq<WnU(D{0*_C(cJH!*(J{p?%tnmup7sTI}8Go72aGb9G`I;`ue!x$A!K*mhO-~tZ#'
    '4;Xaqw@a_H4H#ZvquZsi!ya4xC8W>fNzm?&5LVS%2O3v>^t>C~$dM+Su@g;P&qo5RFDNhC7_Z0EyH~NtHa}unAR%nbA%|mU3e%DPz@_+K&4Y)JeG%;pW|>|h'
    '!q`mF2Gy&WvHq(opTBqtO?;D7Te%ox!t7KCm5mloYTA0Y1eKk5xZv`lQWwKkgw_wCi>#<tNTcPic;X<jzbS%<Rb{H^Cjrao#oDx195>3CEj{vk(SpxsyE(^_'
    'Vn(DQT_v5Ij~F-fkDvSpED<K_umlIVEwTJHc=Xkx8@JL1fD!T}A1uOl8(`_X1p$_Y8`u12aS!I5qRo^<(v?yLJa=&d+s-rWEb7VWDF6hd2u4T|b8@G#B6YdA'
    'QK4!sX=RlERaPhEW}w&e&lE^YN2w=9=~-?@ICiP_&nOYylz-*768dN3<bxKK;?fP>wU4+kn-8qO5vMa?S#gHX{AxT1Sbt9f#2~K?$=M?b{fp>-)zd*(&r=2%'
    'msEw?WoE#dYZRL#bcsuX%a9%^Znv0i3$cGi&W)cR_9OXlgG+JjU%V=l^;K6X<Veo`^$xYGMf`OG0ls%pSOKOMIWwddS=yqR6OMYdgc$s%e1*qp3|qK)`iBMG'
    'nEqVe4c0p@jjXZjka27`Oo_oPxQbBN<7>`ryZ&o)cOyO+>a8}mWiGyz=xHxyB902iQJ{(+h*esY=j+Ck0d<MDBlMkW3cAG#0A9HwABCQ^*Nu1v+SNe=n|fVR'
    '2OFYF?76K3!ak!sl~<P=Duy={kvdEaHS^ZLCY{8zM^RLC#U-~Zr1s?&4@e*OxX{OiY>=&Yq_o^-Ov=cd!sfN$;wTcYbsLQ3=I3Xm7g{Sm)7%QOySDk$?9&%Q'
    '=4exbT0NR5`;cdYdg+$bfarJYk6KmZnq0#Q-k|i=ba1m8Wc;<PunRh%Gr3q-D6aORGL20DtS5Y#exl2PVD*kj>60)mvDpSjVQn@b`2!t`)Ad_dw{|TgUwpwD'
    '5$z7S(;841So60OtLmj4@qlo3@|wa=e<_A^LVA#o;Y6BhDZ_#3FDPd2bF<13+idV~Z(QGE)hgST4~UEkD><Af>Sr>|NG^!Cvevu{1Xdz>Pa*yf7k<0)^1$?L'
    'jW+r*d|-)!tkl^OpqC@0zt_i7X|Kr~j!pfBUHdj%BE<L*k))Yj%fn70pmLcf-Ey0tef-VV0v`F_;+8Qe^^JuA&%W(t?M9Gw<>-XW*%PKa)N65DnV=D}I!M&4'
    '3gM0Wob$&X2RZ7FXTQxSV?oBPMUh&WGn=Vofw0Kws2rZM!gGz&sodsMs>bo@F-(S%@F67TFwC3FFuyI>Jy9meNvX!F^3fCSX<8x{u_e)ICbY8F*ycDxQiJ4N'
    '2ta8BcUUBm-)u>QmpeJgb#@$0x*BNU)~zbLRwu}W{D#O&nG%2N4<~f3_YuTZXU9yiKOwti_GQxT6>F-~-{>sfT{gTq$Vj332fFYd8~MG<W12i?Cu#!vq66QU'
    'uP*7=e02}^s9Fc)ES~sUiFqjNSS1x&fvQCW5omRWpE*HPDCVBH801oi?I2YA8C@2ta(4|Z5#=f{UT5T4VxHB=qN^Kphp?@wzn>}?cNmB+k_uZ|S3n$c>RAs2'
    '+bt$%J1{D}Wf~LC{3jSn&SZ9|fhSgh040ch;DF`sC14L8V$))kaRJl90+y)FBN*9oZvAimt)Z(IMPyHXBP%{0`0b4QC5Cyl@{Y)j%Oq4-USojR!Q#)2HIJHN'
    '^x>8D_#7P3artTnWyGA-$^SOni3PlIvt}qeo3O2<yu*IJ&t(doQ@%*nyG#J<WMdT*!3<TKMcihtlG(*eO_Auh6|ic0Ry=7v=~z$U#TK{bP_7?C4XO#@W#)gP'
    ';v;h$)Yksm-f4F?@dvKEis(Y*AIh(fH1k?iNds=3ML){oaS`Y8o<?=F_I~a902gU6i$vjp#S_*Mtr_+(4A9}OtP=H~^AcMZfXAO0c;Gw`0-#3;*@oWprZ;#_'
    'lhkR8ugyA@Kzc=xvKyDxp()winP}9b=a!B^m<sf1_7b|TiL&QRRqgSvk&BDY4UX~OnIvPX0*3ah07ekaZVmAhV%y8cUnPAKi{F}c&?!nTok9Wa;DvUxE*~eK'
    'q;k28zoq41x4Mhp@;!uS^Q4KZa=$qv(>o!g3#ArxX@>I5!yIbK`ySxsFwi-!s(xKU6#G3DrK}UePC2IQyl0Jri9kKLhU^ICQgr+3>9~J{Vmz?6X|86tRFx}g'
    '-Q{|kI{0oG>%9od1w_eAvf9fElVQYAh05X9!>nIOyFT3QS36~r^Q6>^-l*d?jf!oO@+w$_h|p?Z-E@eQC=K`=G4;uON{rAogE1U<$mYPf9qZlIG>c3mk)!!*'
    '1X7jE4QyQS!zpDxz@hh84Ugn)fSLwuj42Olau5EvCTW|i3Hd94^f1eM3L7VO%<YttXq=ylDSq}xQ-ElLJ@Du)Y}zRL9)B*8_h)Q^kBnGWpa?kUF|a|#+#Es8'
    '0gj_=F0am>?~~Az?w85BS?NQ2O!!bJy4`ovt5;IA3bD~$P}~q6p~dNh^`o{r>EpbtPn)t?BaWc+`P%y%JHawuVKauP<w7@~OH@ZYF$mL^lX%<9!zb)dt>rRp'
    '!~Q0!aX;y7tMHysoU(-4?kd2kiJj6y`q|ioBNt1K;p|~@7|c3EbVFT5$t`*<3OPM;EJyx`5P?#`Jzwl6#7V8SpzZVkfqh#ToE+~v9mIZ*<+8~|EGB|HULym%'
    'p9t*6krg&dBIt`?=oJ=aG6f&+D<u%2g0Tyti*a2+xzM-Bm^CS(8u*f@rFXiz-y|e}o>bTZHtWtn*p+u>p7n38Sx%m@AP0eu^Nxi8u?}>)XaOnnflz3S5r;Nk'
    'Ht6H8t%(e1HIF<C#TkrP>7hGbbEVZHEtErc9IRUrkPunroZe0koz$n5CCs{0COhsWZ29*MY%BEZV)Q)=k#Q-%?8c)T6GiCwN+bo9)yWC|qAPw)cQsGX3&Y#4'
    '<xNHfwzf&m6ViTT$57Ftj;kcA`rPiVW6-n-2z_7%FH4a4@W0<>@9h6Z8(2y>mbluI{=GB3a9%|)5++(eekDQj+zJ%^@>x-;v7UN^Vw$P&Xn1E+J8m*I_kXt0'
    'qBp0o<`??20T0V!IetdZ@Khl5{WGY^Xad)@E6q+{{qx(;Crahn;Ozi!w(`8DzQtOB-0yt)%?sv!6#(werTpxTdLunUd>R4{#1>PkA~2bpcGDho#&`rZU{aqT'
    'elw+0T@U!e%PiE_=hO3+M$;E9yD|Vr4$<X3zc6h_!kH_+R{Hc&fmfJXHKtWgo_K3&clW`5p5UXa1h@mf+P?ZN9ZdC?R8cLkc*gOp@u~1$=U;S(m)p%Y@Ty$('
    '*z(BOJLV+0DUtFU7_$JJXQ?p+56rL&qga-_nEgL{)9NI-B*_udQF|&LlOw(nLkGSylzScjZlmD;%2|hKnR~TEB(7o3<FS8f94=B$clOA25$%5!CWbYSs~xEU'
    'nsAaYAQ>UlWY(42LzV5$S;q-9t2{e=hJMHI2YB&(F<b>ODu#BT^j&a%-1?cDr0NC>D^8lbx|oZog6X36oAVp1)LpR|#e?67k$pD)DqQr|{rZx%`aSdc759a('
    'M^xV4YXe(hK2z6yJGqKuW4MC_d>G>86GScU$d$<DYyM4VSaiQ29q+=I$$dF{sXbN)OmV!;cY0aIf*gzJ`rQRn$W{d<!cybpOB!=@#djV)Umh80EdW$^5H>D?'
    'e4p98^J!)|hlCB0>&b4tx&*C?Bqpt8Jn@0&b#_-8ZMW$`4KQ1TB)?si2Ub1n@zI%asf#!_#Y6D%i9_?Ph_x_5R5Hu<+Sx>5<w7SK&YzhW-Dvp81PV|9RS)c!'
    'o=V3ns%%T%`lror{$7(K$Z?A4pPy%U%OVy;I4^738)s6!lK<l1+jYuwlcCu7wNR(S`xAD+Er5|0H+50Stz@K85ji&oT3x$OIUMY`O(3EYQv8ziyL||m4sRYs'
    '(mSi~aWmXM%iH0NyW{??Q-eH17deUB5hUYm5HkW-QCPvMi>(3y!w3~rJ}%ztJ78QkluhD^;!tSA1%R`^K-nqK5AY)D;-kXT873eQAnX_4bFsI3<%*JUiU{-Z'
    'Sf|sD?4nx;rx7P8dKvM>FSlWBriuNTJncF-jF*+UU!NDkDb!J!^SBBU29+y%TB8V`WUTZ6S&!?Gc1!Suplg)Bf>V%vxTK*e!GK((&6Lf%Qi2l+GXx*l_!!U<'
    ';Mx4ht`R96`rwjX5;to=4DT#%&I^|uI};!Z^j9WBpX*<BW?r-4H3iqMPsq%*+M1RU_Z3+$iC`~~zD7HuC#-=vL6ZXv1E%qRn&nFJw=+d`(2!yy?OAu7D$f`#'
    'Xe09_jkNbCf~r8o#2o~`po!vc^WD*ou!4M<4{7*|;kyh1f<AHV-G#GYgwOk@AqNS)HQR`Grk1$*SW%=Ryi=n%je-Qh3lmdW38&?u@Zu&(%zT=`zF5`?FABX&'
    '2O{~5%4Xq)=NgCVE;)@&ujO#}8ZMX~*4u~OdRwwqedsOx3pc7(0IrDoE}gSJZDqX4mC6FWKfB#;6U>Iu<(j@ZRVi%dDe0A=NRS{Nu^(98^(zC90BGjM{uwbV'
    'DraYvz)}_Dd9;GL>WK!-KlWpCZoJ4nTgQoQvL*K3z1SK6LusI=9K=&nvrm>iNM@j_;N*ymv_WlApySv?Cvdc`7TEp1XBkNN2kM&GhqvkoFH>K|BW}pE_v-7c'
    ';TK!fX|3O#$Q^h)lM>=0Q7y<+8|Gg~2dR=Wy(`UimiX(Jv)zRQ%`R~b_U&R%oNUDTmU;L|H}|4?B)=!7n}aa8Gir;v7jRMR71|_f%#^D7>1t8ixioObP%aoy'
    '4^3W*vADw}tj$EdP|gYFg>p+unwJq6qe986vBj|6$aV>lR$Zc(M-r8DJS4^D^7`IMt1FQ{@rMyK{~n&h@lV_qfu8$s7LHpD0eTPy_#Y6-^X7^ql5&BfqW`d*'
    'kBU603VHfSa!?(UR3@Z3UNTPb$}nNKVI!3A%C9dJ!29VRI@~yQ?%Cx!;}cM=Sw|=?@=|j!+hFK)xEqoI3TEJANN0$ZRH4cQM_!6A%U&jc4wTf1eA++i2nPO*'
    'rj#n%PbT4<Qsvc;dq3<^8GJ_rQS$S$M<%9Of%azfwoayU1Waobp)f96>T?;ZN%aDC0@sv3mZ=wh$Xuj8ux+TMX72E(+uxu#D_F(eZ_O@w%B^U5PBUZ1G05+t'
    '51H*RBd}a4kysZrQTeiMz)rEjPq~Xh>DsIBb<6!#lU)s7A5{z!9DR$0@iotJ$us@|(;F#rF3atS+Xm^E6wQXNl!rWyg4)7>jwuR!_jI!Ke@&TzlGat0@6V&t'
    'UYDOtJ?Le;;nAK=KEasr3J>jNMbn-Twgz%!FoNMNIedEuRe!f{w_{Z2!(6zw)DEJNJK%gK;1@UFH4lYa*5Gq-RF_?z4#N5zK+lEfb3#L8TuR^Ox0V(r{|l*e'
    '8@vxkCK0VQ0l_bGy%G>X+GLNW_md6>%11i?JIAz!hGlESj4Ux~H$`XfoI}M?_rm#wK3?|>w9^jt%?Y`mG+ZQDC(pb%HCEYZfKNMQ!2F}vEKC$`jj39nDDE5;'
    'zag1>AnFyYXDyZ~bhxOkU#_?R-6C{*@&xcD;4=bANZ?kcVFIdtNdclx=nO0?#&rn+L_MiG)_!PJw!^ToV17_b1Vs;-!5~-Lob)7U1AR#zoYy-z8xd7s4LAtg'
    '&OnEsLkrk%k-VGZaITW(z)a)R`29GIF}UVCdaRV6Ik)nB{^6wYi}`=1vyC9Q(_-hKZ<B}aT3W4@1O>Nnq^@`Xe0$hjGNmMd>PUC~w>8Y^*f8`^-1QoS8z`M#'
    '#!bkLj!KC#!znn-sxIDo)Bjbfh)l_^bmbAei;8Ge=_W_Miz>MA`iDxz^uaBUs>KJqt|>m$uX3G`N6UPKCn$Ie?=x^mxZ@n;gxfbEooger!>lI}1-%+>*LA9y'
    'kFPCUn=ssEUA#3jh_x+T0FflpiB>7+7en4;ar2AZIF_(%;x9~Q&0%N(d>d<ayaOvq({kx_jO$n!t`~X%#Z9Nts&Q%Bx(2lqz5@pcnQ}01Z<ywjc8-TZoDqHX'
    'TKN8)i{aaGZJ2rXi8g}|5`nQt7UO6duer{RGbo(t58w>gJ3L`y-G)LMgzIFi1_{VeVg1sxy<PvTs?|6oeuIn#&TWp1K8NIYH$OZ=-%8*>uf-B4-##9WQybs&'
    'iqX@Uel{}^CPssDg_1l=H;Pl&iuizmrE0kN`pG;oS<IIG=U7z<R2i!|Td!_t1xq^|`j-%_{;#>&@t#hSEol)I^@#MK+7}ZEFM0Zbhy`^`m#Z<~;(?rw1U1hQ'
    '<K2~i6;Ov(pWQHH(LOve54yCE`);RZXXHLSea{HHgjc<+@*(;W6D~|7a=Y-j$luXX@Qrv@KI-+iDys8oF9yLbYJxP=)qGKLTvFh!X=U4YI{vs7h|;HY^awiK'
    '9+pbvGZrkM8f%G=f~WC8%vK-FR#nL>zP8Bh`)4&`k+>SRKQ+WlHu0eIn5aFKJtt-H+A2o6sPeS0uNN3l*(0sJTX56&Gu}X>dhRr*o#UHTb8dOxvT1{e&_?$`'
    'GfeyMn6>W5tf8rE5}Oauh4RGT>HvpShTaF_jH!w1tNZ?{OWNxRgF5JfsN1HujmSHmb7>>t904@<U_h1D?Dp`)wHosXnd_Mgs8>r_q9&Ls06k8CAJ{lnJkL4}'
    'm1}KsnRk|={I&-l@2pxH8|I@}(te(g`J8~k5>($MaEbscjp-LA`3H)7U14A0UK}c>Y$eka=LupDaVe}2Xyet{&S2qmK5J3V%Hw_o;MI@!ZwPlAwdBbKT*zB{'
    'AEnT{mtftlGL{vYVM0Et6!IfhxSA?%Z><ln@`}mUlY0b!?$nLo*W_FBOL_Fc0CrjQsPRS6>6q2#nL-RZe%2-2s*D?gamA)iC{-XPFa)oZ&2ay}Ilo9IhRZ{h'
    'w6h%&!cHQ(JM8Y~%QeKS0G=%IG`Fnyv2FJaBkD!}#${O=|I1Z4JC;@*eQ0YA%0g}AtaydIu(sX8##4V|tAyBC#K)y+T!Oi<lyBrq;Dns911Hg;^RJ`5lniEb'
    '-ib-h&t-H*`hFS=)mgr86>ypp#)wrr;3#Hq%dh+*!Q7|IbsdaH7<Rkq4O|$y>|;DlSAh3}LUy|xKgn^$cZ?|sm5{1i%JHZ|0Bo~KKzaQigt{pLy#z@%6o{G6'
    'QidDqe@Ql=x)~Jy`1IZM^*O?gnRvZoJ8pZ@3F`Bd`(4pXh_mSbJBg%nm^qAcACrj-UaOZ-g7;wywts8Z?Dj7+DU|~9)UNGMDg}vnH<m})hVBce0ay|jmwVDl'
    'NPo2o?acb#LY37>`0E-SA~Y7;v%`?2_I&(a1!T49=t`88>pjt5|0n{UV}TVJ#NnNVPxm}IQ=ZfTK@IHu@D=~{t=1$WpJHAg9cp?@NE+`j`Mn?97SZYs<#gZe'
    '>_U1@IRJ=`-0cTa^9Z6mZ$P+qK#et^Inal3ij1+vWnX>{f1O11^_H?`^ws}2)a+|_@5!3HEl!0?L#G{R#Nvf2di)OH%Gei}{c0sqgck>vyL6kAaEMPQjt{-%'
    '`Z<MO4p=7i9m(d1jh}Y^(F@VKNS%u~L2h-FV@8fBNIy4LF8ufa;gT$ApV%)pM1U)D=TNPI2654*x8OxxC0fEA@3R@UARnpkyZ7QkG$TN{P2^<j8~iaGQ}v;!'
    'GKNI*;H1UO@NhHIxnyaZ2j&q|bZf~V8=8A#%BK@!@wM+82DW+0sVb~!wvdqoH}z@e5<=7U`}%fhCr7_{o#C9la7-b<Jgv%xgNz^dR+JNksI!6DByG}!999c#'
    '<4Nz8eSEfv^D6ju3NCNEPIM~PcGHtPlf<=oPR32FU=k62MStq_KQh4|M6(ubY;|6;ce-{dNO1-h9Q6O)|6(KgjN)nZg@-PA!Kh&3%%66~aDotqJJ5&h{kUne'
    '>PE$l6%Rv`u}tYcSWE=YTyIT{)tSU75e!X^-hRz+NQN|pHa2sL+^N&uIgF+a4KZCP-GGp29RaK!{q%YH8MbXve<N0z!k-%pIYZY=rUviGCI@(k?^cqM6ZDz$'
    'Z{Kvt#h$76yFqL2tvGSsta|G>>oEtTT)(heW`V3cB&nQN(KHhtJB_?dw9f_mF@^s;0hXKP0-xW;THNMwl<A~SZvmq4WawB(Fz3Aeijdc_i+4(NqgtL$Z%apm'
    '43JMPM>kJ4?cNred<nG`On@*-RVVN2QcluEnCKzoW)XaT40GEDEoJ;aN|;T9=R@U|ooS*P_U9|07wV<{Gr>M@L@yeo{RyAh`gR$H->3&^I#d8Zyb)B90?Ogu'
    '5I%Xt@G*%1$B>J8yb`kmy|4_yFcZZ3OG!P6G0hwdiu4+7Rn8pqh2bu$_VB83<p=G5D;sjEhv%~s+Qr9cjurI$p26)UdEOd(pU(n<GrR{F9ch5U`1;>DDRTN|'
    'CF?R53N}gFP#a>X7QWKF`$^vnSru#%{C~2xuQhvF459z=NYSZ)furA^e5gyqPcq9`{BI5B6dOH~@D#t&Gsuxp>0J`Z5F+VHB{KNi151;(?;R|MHbbUZI(qW4'
    'Oel~_TH*FWxW2irIG|*{%GyA^{`Fb=+s2xJN%@VjttkF_QQf5uxSNusVz!2rt#0QlHX39%3i{`F#D!p)XL;(LA9=(KScE<^Et946-Wh;l@cati$_LxYC`*#J'
    'jMF6gqjbcto8~HzCl>Nv`}}|iU5*r+wv-V>uI~qy?M5L?Hr5mCaCB%J#%&#mf#84L+O{oP>s4Ja2BJbZTKa?wXHW)PJt3-+;_O*Carw-MtM>yQgD2vjP>vjX'
    'euyluU>6jAj-dq1s}`oe6F230!{zYTs}YyKP$65k*SG3~qASL#LkW@u9)Q(q0i^klB-T51p;uTo<m>88o<`6c6EH%<JQdj=$*1DFR7@*~YXwb!-i_sJ#tQ=7'
    'xKGL`{9Xr$3{91mQ4{hd#lqJi>{tmpstHk}n|k}YYnsE+L%3|JHat!mp9z4y8I2F)ww5ka6qX%6F#!A!s_28#ZMmHj`?gDq+hQ}*ik)HA2{W~@802*z8W*V1'
    '=qX7@DZx*cIev6$D8bGrP4XNp%tE^zJprDo-?qQB=_)%C!}kqFFi_FVdezG(Lx>=P#ENJq`84Riv8WJc4=mvD`E884>`NyR<vH-B$T~-wG7y}ho<F`?+QP%C'
    's7OSu(7{6}`Y=fT6E-3nS^6AD0BjHu<FO3b8#)U0m5-&F+KitAYg=5QZati=biSN+&)Ea+9;c<mb%`EQvw^&UwbTTlHH(7oQQgd<QM6O8pd2P(71`nNyN4y#'
    'sBDRHWW5K=8GPjVwkO(^yYI2Cp)N@qEWEgb+dppU#^lk0!u^h*y0c}gc%DnljvCF&s%8XB(zjfVAVqCB6C3T4kP(BP7e~7=`=Xulcp~10<skw$L7}SqZl1}O'
    'IW3;cwnWNCxJwdSL0FH6ZEIZgpqQdRn$g*nzf%LFbm&vJbw{)9F_*O<+?es^e}?5<T$Ze1Zv^TSY_ZlUnQH*GrBWmLP*0kT3&0%Sx8BwE^T7rz5^!41Pw;*2'
    'XIu9$ccR&PjpJ3O!e66T>Bw)SQf-tDv2=&m;aRqy)#?!U5V9LuRTP9W;0bmBLN<iDW>5Cur>=FYV+jRl>Spo71kU+`7)IJs!otGKXJE7?WgZz;s477~8qIV|'
    '>m)qji6EK^aOGY*Tv(kD(}O%hv)A!c9pNn$qxIWp3_kUCf3?f3ZdAif;J{xd7i@f@%qfj@0iloMTs&<058rDeY-=5<>47X3?rvZ5bykfG5L?G|?mvS)U6vGh'
    'tH(oA;WSvJGjpWTFmyaqD9OcX06)7%LxeZg5?jp&#TPiB#ehb893w%0K5p#ORWC>If88n}1a54<XsE#^1A2OW@V3ru2`&FU1im|TO(i>u_g+g%dH|2s#sdby'
    'kIw34@2orMu^#K{TlAP1rnIzjs0R%1?un=f+r=5zdYnjs!Rb&0ZjZVg1H~jfmSC{gllpY+_eqDJtkXLIq5{eh#Cey}qUr;e247W7pKNjX3ml1XjQa(IaCy@f'
    '9GN6@6&<2DQ$Iy180i3`kDGzX3ib4YT5jf%K&nP_{Q6)z-ha3H5og}e3Sk^UJ0|SLP=RErbn$?Z6%cG@v>{*e-a2LpxFWftV0R>?^+|r7tIN94+s1`O#gna~'
    'qDKd)JT$q1d9nV7=)(^AE1d3{K#MQHN@k;?LfY2v+>>H)HR}o5UB)?Y>+RUO_`+XQF~)5Md<I=9AjTZ_V%FJNvqzOOxMZM2I$G2gVRA=HH&d4#Xio#-E$let'
    ';XgvZ>1%pG%3Dv504f9TjL&x_amwm!|6GBXse&(i9r?Qm9FmCF<4jwYrJZDtQ^e9TS}5583J4)8)TO_=l~arEhf<+mA(O;}&JO<BRw94lU!Lt@sePUZ86#y4'
    'epg>0ei!7gWkWyxqdB96DC8{#i2X_Ly>M7;0)`S%M)Uq|oM?8xJ9ZK2F=&tZCeRu~TfIqWwBp|1>3RAX?9&SB#35+!_gVW%yP!J*zqoLjo$h&f)ku;dzRbdZ'
    'l5Gdz_+^Ms&+#Y;$OOV<g({Tn1`Dn@2^(`(c`)=%RuqRsppvonR5^NbxP}QOzrC4K)+i+%ua!hw<%kuFK^Jwf-lRqoRG_pgHTf*9NHscVr!|~r*Tq=9l)bVv'
    'f4FSAFKbo@MT+wv9Avd#r~rteK$xZ{1vUvSH&=EXbBDTy0S;#njcqF(&;g{JuzDY5&1FrH%A$L7P_pYGxim@ihEPg?t({jMzi)Q{Qx?mcJ5hqoBL2Gt;5-YX'
    'lEU~!qA8IU*Vbr$VbZwy3s&DE5Wn`au6QL<>v@H<SJ>F@c1FRt1L2;)m|n$x(z$=pEd>!tpy9-@&oQeaU6YPGUFS8hC<hhp$&BLaJKB3;7Zezv`8xEKd{3;h'
    'XVsAoabA1%zs`KrXmaQdKyf$;Lw`fws-#Xa#3zHH7$t4s7%oheOMf_rXbWLqwT8`zs^9P#ixnqm0a=qse(`qZdiCUcOZ%w>Y<f}Z&gTK(gUyb28z;CHDDrX%'
    'nOneijZp=k245tI#f%10l8sip@5GmhxBHlV*=2#ag7R0awz|Z7Dqn(GNWP=KhI5c~cJjq-qU3I0bL<2T!%0HB*X&Yv#z<O)G$MD?u5Y%Pwye+=c6J-}ph(x@'
    'zCBa$8k4I_1gX{1E$uBd17S<jwpfu#BVyQRAGnUJxi?#tq`<78ng5FAbIfy2>SD81HJx|{x(Sb_%U^|6BmAgN!pk=b$9YhYMVqRF!gBnY%xY6iB}mJ7HJcZt'
    'egsy_M%CTCEtyigcFirrZwS=B63WXd6AY(?qW@D*AqV~0>L^QL&4OjmYFi$x+u;HjJ&!uJvC%%<-iXiD9IH^{05<p&1!PbYqBBU~N$Whv+MFk%0Wg9Wjc-~v'
    'v#d_N$oT~QoNFl4F!@NtL)sjphEyRpP*-}KJS-S8X7>4M53B)VJ26WJJF2QuOL%i74X?0%3~UFMjq`at>C@k@C3N0^&4iG$FfKM&%wK(N(=kz4*s&aoorA~7'
    '9S%W?(caPg^XQ~*6(WzG;{Q!IOM$^?__tfIvjIFiFLhY(@n=+cEwSg9^Asb|*6kEmd|~m^9L+O%u7Mp*Qw8{F0kPU7$ey%T?^1cFWjD;JCcSth#lFWS!K3>s'
    '+A(5q3dH(&$IVY!>9A0K!>I|nW9CKXThQ5%r6|ira@ueETCBU>_oKOrC$oHCY+Je%xy!?j-Nw0&n@}4zc*R2xY-{Up+-9><eH^nbH()cr+c+!X5T~|^CxLc3'
    '4FJ*(aL7S^N<8VvWFoifl-U_JT%?#B<cmiM@dR@$(8241Hvq`xm$w?(_Ykl9Xl>p=5$dZasy+i-15QAE!ijAX8ks?Keo+qSEo|4mhEOjj@kLr5oe`unJ}<PO'
    'F~UTQb-#-WgzHy=NvMM|R@vwO>JZM)lc@_3Ynz>z+|iu{Cc~<U;L?u8q?mFse}2p(W$vqL9g64BbbQqt!1USC2BFg)Go`s~8=2YQ?s=1pZA+_e(ah3*T3CuZ'
    '{!9HlS@CZnNhP5Me9liN##I1*gW37A)lES4U+i$p8RFG<74xq9F360!o{tC#7<UVYX)~*)9~eH5_fFKJEdHkiwpE1IOi+dZog}^P(M#XBu8A@60gL#P)XZ0@'
    'Xx0?v=Mq=Oew~A|7^ON=VZmK;p15o&f2-nS;pk?hZC7Vu3km@9Pz&CER?VVuhQf`{S((&CTNXbsT1W-MZRD72a}B}2I9Wzn5)HM!={^F<lI01o5n{{T;HBTY'
    'q(xj#H6Dx+wOHsQbrgm_!L3;C2oz5~7iLl9()bC~1Zk$sH6uZwhO1+alNK9y2Cys*^S{|$G_ENdSKV&Cm~tvVwmQ_vS6oWE_p}gE;1H45e01}J!h-M;M-~lN'
    'Lb~2*lzwSTm)MmY7?Qk>CfEHIAhy+!5N99OycaGp1eqDrs89@c;+~~UnWn@iE|>lEmnb=^$CHf;HH-W!F(}n}xa_#AAR=A^b9f`pxP=}kox2g$<h2aJ<bCkJ'
    'b7p(tekrvNq@M)dmt+GGXM&@2j<iyp#XF%u?g9rK-fp5=ATCYJm0BUWX?WPVMAT?|{B6h^EP9!~D4s)frQ_X17{k6>H;(+!A1&&>d%gM{Ss0KB=z@<7&^trv'
    'zck{+&v2R#7lVB-tjMJoW}F6F0NcIFHQnQ#p}-CQmbY4HGEb&BXCQ}G#u(G5e4@2sIr4hCaXsGjg?o#;JRH~eoI6d+drqdGmhj%ZZlI=;)&c)Uf_f0Qe&upf'
    'g@*wGo~U4Hx1)Qj)cX96ypgh28~Kg@GB%?W^EO?0N=}C^u66E##d{WC5^*(7sw53VlGuIE=XExM+IWDK=37b!6|RT{L4ud&@O?>dju{9Gpdq6L28SHrnwjnE'
    'fnQ-s#D3}<(nnONq~yzWA)e8Bl*owVHWpXoYqv(0Y6zF4#)LvuFfc8#V^*|6y_~XTepz}d9Z?y{5Tl-UEvg_gYpvPnZjhy;wa>ATzG~Hl7l`2Dc|Sc_s={O-'
    '8sb6AXzd<NR?P@dpu}L>v2r7lN<sfp0Yn559foyX@zsHXx*9L>KQV;rwp(x+V%As}b}UbyDORGl^tx#xz6Vh@T<FJYFkxN+lswBlei1P{rf<%qh8?4iU$Qew'
    '1l|EwV|i@;t%+yoXCF+lk7Gq;XN<xOLh6Me&rHbav}&ZDXn?bCU9M)nf@58tg8rQl2=QJD|BV43DD!To%J!CE7YzUcG1_*W)EuebLQ&!reJ5$gESi;*$~Sse'
    '{?{(Pp7`R1Q<J*$%Mj)o&^R(1w;}=B&NRR@?I1C%XG!7v&>w{zT);r(psm5Y5{a9fik~Xxa<APredo75IAtj$m25N05E>`az^*65i?1`{4k>V%6Ey3Gp%DwO'
    'DKWiN1BxP*aiNgi|87KkXFmGjuDgdj5?X)7BVvGt3Yk)Y^swl{USBSN2RK4KZ@0hrGq`<miLiDduoJeUt<9Fr_GrOS`Gmt+sJB^-WA8jFfN=F)5Qjul(v_W8'
    'CJLYL;z+vxCfvT~a)4h$s8>mu$@D9=RcgwwQh}R~&w7rl@pnF1jqTj*rE&B$N;IO1{E#L`MQGkN_G&m&4(S!R#p^VF^y>V=|Ja~pA7YB`?<EvBJ8S(O`3Ccc'
    'a!&mlrjO`9tIxRPVM^M^d{g03DgWmlo<S0z@%N+-Q0htT%!-~WuK6AcxHGF<hotfyVceH*Ep8msHzzV`H2`mDKZs_b$P2bbc{)zHA6#X=X^jman=7yFmzAXA'
    'A(&cStD~njPhV)U+eSU|lY<=8_I4tiQ)kR9)07e5kTdk7?ZWJPRu%`K%=V^+sFkc6L~k|KPL)<XceNeJE{!>~3!roE8_10*nd$x@blA`Z86nMtyL-u<-ah&^'
    'v*zN&2N+T|5GIh_4LoIuu7)C*YbdzgRIp2WV1jy&dJ?o>jGS6-6)^A0A)e{L6^}9-ej+h#$s${%*&=%1hHJ8d&z!i*8F&&;)!uUjg;lm(>?SuF#Lu`$M({YJ'
    'xq`v{YPDgtP4U&SUh|$)5{=e2(rT59Am9y#E@Szi+Q2-v#2r$F`T|3a|3UV}`l+drq;Lv6V;SXS;O6eeZxw@#VqR~C1+izL-bUH*b_16D$0x1p%$h$2TSy}e'
    'xHbkn8R-x@uJ|n46%zEG7qOY?O26xKg6%VQ5!0S^DSKEtd$PC`A~ZeE2CDN=Jp)lXNLBF?1qYW96Kd#ET-2o2_vakzH}oyA9P}G7wiWBnxMUlJv1^4U+%!=S'
    'fO8CU{y2a?y+(!kb`qxsw!C1tx$clq6GtE!K`};9Sn5eZOy5(Jz_Ha``rt%|r4W9s^)7&m_fc2?NZU^lO<aTa$sV8cDUIaAxV`GQ9f*-NU%`SGc@C#!04mZt'
    'RrAVB&~cJUm49@Iy4lg=B@lvJ)YK+MxtFvaDc%@33%Cn2oj^<kT&+@=@m_zy&N}Ww1)Mx*ymes~<8+UBfol|*2Y%x(I)L4BH<;uzr?`UiX|vtdiLq^FUw!3s'
    'y6*!{&nGuUBC-}HBt?_O-xH1Pu;dq~T3DE);i5l3f;a#v`fioFw%7MFg}N!75yFVJiB1FYepf|0<{@+mYq?lOduq#_bnTNSR!yl#ZfcSxou$UZw^|A$YWkt3'
    'Z2ukxxLR!urVX#yl_k@3BfI0EWnMtyjZ9HBQ9~i_W^=XiAoxSma6Ooa9^-kJB{X{O=o<~0AjFjNy2wtJAaO%!(M`@bfi9m&DA^t1vbZ8Iuw|S`m0ZEhZEMY#'
    'r1tcHf08nqY(&)ndg0Ie3c|<)W<a}ci|V+Z@xRuE^?0Po?B$^<N5ms>K@a~&eA+lkhs@R?@mrB1MPE*rLUK#1&Wp`3@oe3`&8&^G$#R~tf}Y3RO>1lLB(AbI'
    'OGgozgO$o(2WG9<wBzke+o`B6%R(U})E%Fa56u6ok6DjjPit>EH<GfFkZBM7lCrRkINyIak(}uX!{nZaP+C&`8c%i9n#s8n8H98!TH0<C;s)SsWiygbEVc`T'
    'kBoj02T2m^B_J_^ZnKFS`3B>MfMP6|?+!{}=3?LG4qQ%L@#v@dvqJgcAL4CIR@hiBo|evYi<OHgVc!MkX<9B}+WAGsJ%DdLjMi2Amj6frWvZNDeHJ}|QR6Cm'
    '>`29+IQSyuLlD^Dy|Lc5RdK62iLjz+4s#eVKFET!TU)F3vW!vK>Z=gzdDHNl15!-$n)KoZ6y}T~KXPD<kIeXikC`)JSKmipJ__>P?1@wpMe5`J+SZ|rWu{Kb'
    'iAI4EK2=&|LY%8VWm%D57PJ3o=ek*a+QFKz1NJ!FM#@`FRpEb63mkLoId+vRXXh%6?1wo59wT7s$*3;nMb(Bmive8QRty%rHU*mZ6qb{!Cetc5tpiI7M~k$f'
    'k@_d2d>MXHMO>2tu6@VO^jzlL?@@HcN4NFPA4V2!5=oltsy#(pEo8$Qb3MJllg{!=a}Z7VBd>$g6C+3zG<}Wpw&FNSa*+@xa1%su5;?FrQ^%+_pujd0;XgIU'
    'r!;vxp8~7NK1`HJ1j3+O$lQ~z^|j`?4*Ge?)n+09ZDHh4%A`|0ydrMhgB^bsx0NTtxeFz}^=<GwbqNabugG?k+pp(n=oNToMxyo?C8(*XbqM-rSlt$a6M6+8'
    'QKJ-Kd*@Q-V7Il5&EDL1ttol5VPuu1!3n)ltZ<qc22Qa^7V`u6LOCk4h{1dw0O`)hi_hQMlQkf8Z=Ro8P8fN>^d(6zGJgWbCwH7g{mN+NVYQ!BX1MI$Kmb2F'
    'Wd#<X>@lxw0Qm`U?Wv1Kz<{Op2zku<nS0VONGHAx<mujAs5Iv-DG1dmRF&>q4j{wj%xrIgHWh<@@E-vKVe~yA{@kEtBKnC(RN1iABArM-M~QUe!Iey*L?!zF'
    'R7U_Mo0%*DQe7tLQvrO+1IW@cbPxKJa@ceg`mXkA>ZWsef`MhEZ@S>Cu77=XE4h!p?PNn64QSH2Rg6q!&d~MmZpu!EeR&v-HYE);cYnVapcH+~X)w!Wfb)w|'
    'mWK|~oPw0M{?%QJyIGZ4eNo)J$ft{x7&EwDPLShSk*6q+lZ$HE`cSW*c;`0D99}VQK2UZhKW9e=nmYSo#}X8H%Grmpk>k!-AM>o%Ty0x&X`_`2veT^`=Gwx^'
    'a6$?0h2=ZKPNCu^j3SamHx1q<Wp9@}v`p{LmBY(DVYUc{4-0)0*En$1ZTV}U%{C?(HB&uCf;f0hYL1)S0sKDYSavD~L+F*;{Xqe;9*TSW7sIH1y#J<{Plos3'
    'a9`pGR?OV92NT4Xm6?lxCee)jDTgpVD<SF+`+LhrY<&PR1)1fL9@<WZbnPbK4H+LJmLs@k;2(RLJf~~wlWr%2CSt|6bn@=qCehy{dTXl@>^%t3oVuPGq<#Ro'
    '-4e(dF0ZrslGcA*c;qm$fo0M{i6_-os%SkFvT$Ba=gqC8O&rDQ8dI#e_NK)&VG6W$W{Gra-NY}*7n9;*>hV32BcfSmWr0#i!c}A3`RHsiPOWESDlNktP}_f}'
    'K-Er{*^;NNVnwHJB|W_;Pw)LM%GddA75^#y1UGhkt~~$Yuin*y(1IemTk&jvkioO<d1n8$=n24f)(+N4d{YXz5-WM)weO;Vx5Hdx)UF^Jw#Ca`SvMdPMm@mF'
    'xnh8?>?Q+)W}_&+1rA%XtXLf*5{pjZD34YJ@nq)lbn<WP@%rZrZ6>6;O>NT`jPE*+>us!9#d@?)miFybt&M>bJ?s43NxAn)DSEenP@)Z`cv~?Y*5qA&mf}2f'
    '0-zJZxy}?-_kc=vp6*<s3S0yGSeztcWa{YdQ#ES`$;D?C-ugAdo7WbPo6!C&n<!KoJ(sufls_+*+_pvN5@G7Bt2m4paB%f$Xv3E>f<N$dJYP(mO+R;F*5J@g'
    'jYeweYyGJ;W*btTwO*a3OoVM(m?7oE=^AFDd$hd%I}L3dHbGpLQc)C?b7O}+c_4+}-%KGn0cGAv#}XZ*4I&UnY8M0Rh$czgi6Gf|#_O3Kb&C1'
)
_GUARD_AES_KEY='tsvqm3WxipqW2F6mLZnePFo8eaGoVjkCArgoM2YYa0Y='
_GUARD_SIGNATURE='MEUCIQChTNqNUUsN976TVcI2cyI86KEZfP0ASZlWyu5kzQCPbQIgPizpG7ESjPNGTXXUMxB2c77hA0gD4gN9zEIp5MMVoXc='
_GUARD_PUBLIC_KEY='MFkwEwYHKoZIzj0CAQYIKoZIzj0DAQcDQgAEZYnRiLB5soes4CAA77R6P0TzbZsMAPPj1gk6o518Fb3dxcknPZS2uCKtbzguIpi/csVr7VJre9DWM+wBgCDyQg=='
_GUARD_PYTHONS = ((3, 8), (3, 10))
_GUARD_DOMAIN = b'miaobo-python-runtime/v1/fenzhu\x00'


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
