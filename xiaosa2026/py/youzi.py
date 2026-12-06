# coding=utf-8
# AES-256-GCM + ECDSA-P256 + CPython 3.8/3.10 混淆字节码单文件封装版
import base64 as _guard_b64
import hashlib as _guard_hash
import io as _guard_io
import sys as _guard_sys
import zipfile as _guard_zip

_SHA='c6e164c783511de1b6ab24bcc6c10b5729bc7ced87c311c2357f5d3d53261aa0'
_DATA=(
    '6&AYwKe@3+MAP~oPm~=S+j)d(t3)4lGg_imx?!b+LsB@{Nm#RredyP-gD_<X*cF*mOv6X_JD<}H9QU6=CoIL69W6zwD^<}9l9_hZ_=c2=ah?>xnT|g%hOM(~'
    'HC3FJj}kReMW?jy>uXFXkOc5KRwHGMI$+UJM%IDH3(h#K3Ly^=>=}XVE^Q5Gm3z8qS9hPvbs?^PXj5tom!tz4UyN;FMr20oxF_pzezR?6o~p}9g$+FT1-rsp'
    '^7x%s6W5Z*rxKovOGC+@LN%QVsG|?51~|?!&=N&`nNt#$oiqj+UF<qbdZyccn<B&Dpv~UZkHc1n`Fs|p+<8r_IAt)E!;wDsGgS<d;6?!kc<5v?8AECT>i~8Q'
    'q-5ej9Ki^Q?taHU+7jtFJ3(li=6gQ3bSU1oh`6mZ=6k>b9X>8c8P2!kiie)5R8hm*iJvN3AHwn-<}-<+%`{?xc3L^5WDxb-U!|@-X=7r|VSKy)y0J@FKmxC}'
    '!`^duNWW;Y7jiLD!^yAb>`4e0iYGV2i@*IBWW{R5MQCb%bu1CYY$%mlEA*(PP7IyQO%ptJXo@PLiwh7p=b)@t!fMb>Er3}-6wv&$R*s8shsx8HKh+UnEGV5q'
    '473*(zlU`MdJQS{|3{u`x}z{K+iYeSq*!-^%W0Yl01$qjDmcC+!3@BRfthEX=GC!!D88@4-H%d3SR{5i);Tu_cW^|J@t815{KGo{6AlgBoEHaN49U4<c>Jf8'
    'EE?f%O#aR|U`dA%zGe4h0#5{-3)-erQ7)pZtZx=FU;@CRLGL@2%jMUpfus4yi|^W6(QwH=>B%+eIEYV)#;erP<diKEPuX$T0uWLW6V54y@p81IY;E@uW6l3S'
    '?M1jMeg78bR_0^Qg=Pq1?nkYqc@P<z*#EbMS4%fgFuzpNXLK$D$GhxXq_0spCkM1P>^7(VOzhiMg<n<=Cgn;y%baR!;2&Kd#NrhbF*oHeTwg>C#$TmN^QZ17'
    'q&eBSy|2!YkR8Vr93LM>CSFiSOR!l@HuCnmtR?i@;BJQG$B9WHR@h?!jr0(6vvr_{OgRbWTwm-fTg+h>=xIV-&e7D^5Z)>q!n$PYJ`HZKcM++DeCe-u!>6Nk'
    'cAF@W(yWCAv!lPeuE!hs@Zbs&{3Ug90mu3G?{Yi7RTvJX$oL#oMhB`TMd4DEf-?FEnlO>VI81ITIQ6|+ZIPMCeIz9GG1MMKatC^{elUb;RjgEK50R2tl!6{Y'
    'lP_4WEeVA4p2KW!(a#HhFMYwj<21rPuA0}M*X}ap^eQWfZqpj_kg+v&0xM55_vvd=Rs$b53lj_2X`$6#Gqq5yYGD*;0R^BbHl8!#{$8r!w4~Syxnt7A0dNK~'
    'Kqd(S`6ock-PNzuCg#J{kEp!Af=^bd2}Q0xtTlK|A0U`1@&?dPn)|%julr2*z=~!Aq~@J?sA#QU+eKU1-k!+Kt74*pE=n`jL2)+1Q-}cS%TEx!QM4)Hnt-#g'
    'Xej$Y+JiA#^*V_b>OVbTff@Ve@AoOt$|SVR+D}CDQ30f9r3Mfsb5cg_CV-Pg5v6CiG<4`t2X<<OuH}XN;OM4Hr>@J)nyr@RQ_ZL2&?roIbNMD773Z!h2kzp='
    '(VMc?GKP%9X@MM^$q|(M(G4bE7%zx<mu>6eQHa^rWVER_e{m6K7GHF39Dpek#!k5CL%L_i_#IGvKV3}q36Qc^4WL0Q{RK`3;4N7+w!tS<4)R>WHybiRvLz&2'
    'a9*#+M8?Iup3fQo@3$FLB%Bn3ulQH&pFPQe|IMF`lv!jrBlFs!_K6&CH1;2>^qL-eaLCa3b+)pR(e}XtX^N(Bim#hUmR<g)9bWn36T5#mT@5k|=JF>q0v(_4'
    'L4)u|*7%Ez#s!Xtx;Kvpt3g1!--W>dyQ5dhBPky!UDWlKZIjI_VaQ<oF0zyDYbbKt1dh<5$#s!O0yx$-+&|v$fN_XU!R#s?kYiH>n)`_~O&J2KV4t4v(|O!S'
    ')Y66RpMp$}3!!;xoWbAfO`;Slq(eByO}rS?3z^eyQ|wrJSZHmv;AGksce=d-EQweYF0o64DV!l+mz0CtY>8#Jy;c>xf%4N`B!|gO#&YAeJ{)6t=+(b&UIjGn'
    '6BADu+N3p6V{;vl3gehOx!wS)FI=z>_7f&%L^15D<tCSHxfv>;q<3wD)>m_OxU+Dky7`t`Vwoq0jdPjiewYjlgj2Dp`GCuL+~X9^r2m<EsU2vviubskA~17!'
    '3QpDy@+t+eb1|ZGEs1~k?Y@KMB|wV4F`)Rp@)m!rb*PWEkW2HHDCYy3I@t&|(o<aZr#vB8-SoF1C8n)o;65#~gJXt6oDTKpb}D&5mZqHvORmPt+8|ZeAUm5+'
    'or_8hAoX7!i}W2fBDfAo_L-*0^Ghvi(0JJFr4)r|kyvV`hV?pibs?=~mb^p>1x{(e;@$%XXeH=;wS)aefE`Y2f~Asxi6;mVGS$ISetsP9m`<@zdgsi@`XANB'
    'Z`nzp0aU-=^UyubS*S9}0Jje+6Yl$#=&g|q(&3GP$gcruDqD^K)F}1Dk4i8ZM#QH@KS`L`S35CxFi}KuaTBhs+GO)I{MD$_N7X6-o2xKE<gbk?as*+Svyo6p'
    'ym3*-Z!UBh|3<Iy+63R1^$(KDL{>r?$6M3o4cPx|(Vg_zjl`f4`XFHzD_(M#=P+X^Pc)4Io?zpAV;bzM(){>zhcbT+#+YV1!D${#Pn26JTh@R*@o(*qtSfsP'
    '9k0pI8coH#Q6`)tELWmg$s$PcJ0-Wp7X+_4179ni{xG3<+$|#oT{xkg`%DX3tZn?AtLXvCXs084&Tz8Axi{5S;ijx=#iG-^?aQ=jA*dfUOm?8?9%!%8j`Rw9'
    '?EY7?uG;D?3VDDkl?-p5DHmVn-wFu->Xj}1dbZ=w43;yi{><(ZX{H?Iima|It(v}5BL9deSChhpr=WEYSY8`y21Q^+Yo80vvMA;=T;{Dqq;IfFf*!6mmx<(h'
    'sM<Z5pTaTOe0-%OD|)_&37stzY+h^nZxez!R{(2|f?l*!xb7r=G?dHCSPJP448Hh$jut*r7=d_)_W|#Iiz>Zw^?MfeU`Cz?X%l`O{JlF-f_);R44wlQ8=|8q'
    'B}wo7aWO{pTCbkx4*+3X>>8N3d`bk9WIEIV#V|TE>ea@6D!v6UJWyPC%cK?@iZ1aQeCW6k{doR9&KI4i?WLZp@6zmmTN~R=?GnsT*z$7uVHWWzrPRVWjWvAS'
    'xSanOGX?3dzN}8G?owJ`7m7w~{`5;`UePZHZ%n6$hA!^`$8J3(eh0sZ=0H~m+6^=_E_aG%`eq&e)tC@BUY|e)2ZEjbFjstK2e4&uQaC`yL8<ii$($E437Vng'
    'rECZL#jiIq8*>=C-^wG=+^!MKr9q^ZmV!G|sMX%{RJ3EftD{F-^oI>C#AX#1wp;OnT8M3$&0?L&I92h`(>y_Zd>~1|{GF1|3nuzOMf)YsZFLYhA?aj01NP~!'
    '8AOh!CR!xZSASPCS&Adz%YSRPG-{P#pMj!Z=ktm7f*x^NRS8xla;~Esb4PSaLV3Thzd|cq_^FR!0bLbq4FunD?;RdkwH%~;f&sze)MTNVlk~ydq|6MSWLp9J'
    'Yx6-(n(p>ZUurp~b>8L*l1iG(Y~=JZMLAj1gECGt;}z!O&7d+z^Z>f9o`mKpxIC3&brJ_Vf2#8_oq3BIsiKE+W2^UuTW#!weOY3qvldG_4|8=;1)Bid^$J?c'
    'hn%BRhh`y(bhULmc?BbSbQy2sLbC=?Nzjb$u1Zn3!J9P&Df2SwLtyC3*S-%D-7A8_)88ShNF8OCj<2|JGB(GR8Hi@x&S$3(x{Ddi=Td&&4ewpG3A_p1q{%^<'
    '@Y(%bvuD1PF)HkC(GUCa-~b^r6o63C8(BH*i$|6o^d!^cx?<ek4TSpaZuM}1%OxO{PcX}TK-bi#IXbv*9fqyJkvNkiJ5_wW7z=b;Npk0miw%#-AkBu|8f~F)'
    'Cyl1iCcGG8Ij0oUg@gQoaWLP&Fx=cw3wrSy(iNMW1t)}6(|8J2^Fs$>rVAW^!C8u)lFpX(C|f^At0{4$ICF|u9ffQ9mojRPhjm_Q<*~4KBlFutcnZA^&81!q'
    'rgd9H?}T5#sh4Ziqu4D;jLWvtxu6B~bA(z;Z++d><e|mP3XpG%VnL)$rS92<z)u*K$*aV}dC3!2!_C3R>l|E~3E#^o2UHc=*jO{*{Pdy2*AWfPlbF8FQsh*@'
    'GzGILMLC1hG?kjAr&U4mLG$-y&>U(jC{6XxBhu%>C``KK3h`MqIS+OLVmKnrUY@Z(Qc_rG!}s=>zQZcC!erQAnTvOZAqt0zj=eK^^pj97j9E8s$Lx%Hfc>Mm'
    'Z>W==#lRZ$_}{C^Kz7lruLzD+UBVO7W^-Rsb=*q5gO<()_1%=%r~A?=bLk*q2AE>DRTI`{hg?%0Q_I3B9rBXfg}M73goN(60jO3F$<m;Ur_hMN)t;zu?O@2s'
    'glThSdIhq6V-X$m3lW)s3RP{CyxKauyg;@aF^tA6l9?@Qf&^`j{x2<cPCo-6b|4013?wuM{OrKfPX=R4PsEt`AAEQsDj7p{o@aE%C%b&SlY9iS$b}zor?f48'
    'uc;dAsQNwa#)c%Lq=Hgex=?wYYOu2Cf5au`2`7*S$f)lUTK$(u5*+|d{Zoz=>Nw85^KJ9{A^|m#6|0U-{`65sE0{OK#2ih+d}|#Js|7`-d)G_Pjib#mI`u^e'
    '>Z?;EWbk<$-Ap_771B>7<}n%Yj}>P@oD$R{Ol>Yx4$vY9Rdfllk<lK?PXMGJ(@c@GOm3>O;$>yBosjj53BW}=Jp**FMtL{GTsoM|98@w!J?qmVRuKP;gf4a^'
    'FYfz8$X9Xy%}|wlM^I>Nh~pdUS5?0GaC^TiBky+xlTY1vM}ti@rpUO%QqpT%zUfsvyvS52&*~ylYjh&T9P7LjtKRz~bOTjP5S*WVGvAqA%^C~LQdW5EQTu^^'
    'x|cWbB6p1q;C~mWGk|5g?@0gHFgzQN<-G4xFpKxMa5-q}rP+4Ya)@!0UW0m*bjn(Os%xWV2tIs3u$%bdo3_Rlm--{&UBl76`sVUldU5g!kTC8wP|g3SrgF)('
    '<jr{jHhR-b1dgB0h9%EzwARPMZ%^86ag)F3alPMe?p@mZ<CW*KKBBsHUwH6LP++}R0>@G%?JFq$%2Bz{Lw~8r)%@<Yf_XT4X2?Q9q<(6A)#hb_g#3Cny|@&2'
    '_*7(bJMdg7t+LNc?u=)B`*5ft+7luf&90b3!*M3Vy4l^tI7CV8P%D}!)3lWGMMLN1B<RF&QJBFm3tz~_3GqVm4!<=79Zg@mPocrgwOVbDa4}+4pW&ECjJp~e'
    '{#?r50*sL~Z#KzVw4F-CTBU}?x4@Swd@)BPu|NxH?S6nPq4%xR0T`(cxRPB*p?LJd1PFHgpvYn+*@`EwL_3(G5PcbVsS`Vi%13Bv?|iWVdR**kvQ3->U_C<Q'
    'rPft3DmSn_z2`_*Lk#KUkR2C;9$ecU5pUEko=Y@AH56w<mb8-2u1q_g6rUjgUp&2t^{O4%vgN$!_U4AijAbeV`cF_16@^~cfBClbNaI8qUN*oAH|+<X#5w=!'
    '+u%3WKG%vOZGkUT7&A<0j*_jEA(}kKzR9~gl9>!vZoUOI?*o^p+;Zqb+}RFnG%+;?MdMj{-0=nohiteOlMb#Kjcx9ZL;h+|JA7AX^!ezjE>|te`|rla=LeWY'
    'K)HyGY*}53n%BEZ#x0}P)NBpfCzElu#8+gV>Su9&L6rex#cucIgBKJ9-(#!~FW1y*4tTaF<t*{*V!F33=6O|UmQ@w~f+C6li}YjQtG%$B+X+1+0fgI|bd8f5'
    'Kt3EfbpiE&XO3z|){uYvZV+1S_Q2?(6fx&Mb~Db|@*V?l1eeet8W=plrXmrv=Bns*rbk$uF~FGRRnv4PR<I+$t{xNUZ{&mlOS7``H}Ox=-yw~8Od?~pj#N@4'
    'opR;lxz~^oqNPC{t8%*r{*K4nOQGZAt!ph0f&9Wq?lKIe1da!xk4NI~UdlmXb|>j3j0~vJ-ScZ&a4W|L*O@YBv00z18mWHs-qTj0Xn_Z%>-uB{%k;B9MX&#Q'
    'Xr4x;_O!z{VgkH(h{G`wf}dNONfm0`hY+zAdZ=?krzq9dvGU_Y_le^EqB{$T<J~%jj%R~*z5HSR`Mq|H)Lg0Sz>%v#D#aYUrmhjKq;YpQAwNpXh``>h02`C{'
    '3F3%0^(ZAk?Y_sb^UH__=s|0!{$#VGDc}4F9XtPgD@1EN8-Fq3S3}lAZw^<!wP1m0-}ZnCVVk$+zx!I0wcLxY)FEu)oz6ab0l~>P5I5q6n9SLc&*YY!5$if4'
    'M$FdaEh@!M*U7bUPw`=~m6i4xS95%+cu(B|>bI^cOG;!vX$Or}h7bjVwfK7Gv%6yx+E6Jid~UmxXs{%uz2F88)1ji!%cwTqumg{i**;oegu|rxa144%s~dm{'
    '#tli_eP=&$J^e`r2p63>lnHp0j($<oPY`2Ho3fbb=;PzQX?26%{?p&*6nx<>q8s9sV<v#e2p$RCED9|Di;um7!*t1hnIH2a70CP#vR^Mkm$~O=U%;i^tpL*L'
    'Ik7Ch+i&8Oi#Z^CO}L;E1)UJT=~@$iBiocAeY%vDAM~RbsL7fCIh0$NT(+e~v$}oJTzU#@I(CIm&@%9g)LfT9^O8H#cP3EI?3s`GzT;^Yti9wrfyx+}JsF_r'
    'BDEPj(j<F8?9H%Y3}a9)hYb6IQ#eGSvTx1tIvhF4#@3KvNIW>Jc@ia+HnkscJuCu)X7r9~=xrwk`f=58^H8Ug%o*f`IBooVB43E=Z_rKWookN0oGhf^6Ebow'
    'tp!RlC-F7N9nBIbH>cKkeTQNl4H**VUB*VkeIB4^JV!1=gm-d2=f=<eON?bh?(O@uEo`nDLgDx^U-8ZdRNJLGQQ<_MXstLd6_<>HN{II!46#lKTIGK{xw?a3'
    'eqS!_EeNT>@~0sUlbn$UyTjnp(EJeAFcP6piaCAnjH#cze-(jt$QQ}PD-jkhzVd_MmR8Z?l}jXW=-g2{>x-$t2tql{TZpQZbF;?!5VO!0slU^VE(|nZOox%u'
    '2BnN`3wfXs^_MYw!7;Og)N&}V)XZ5X+@J~WDw(g;_9tPSX-C}4b*~KA9#>T(N5~HWa+&`X`(S_5At27p3yEEVz-q#ScMF|_EZ)_Kq<V@6uiJ1GpGz1MbJf1#'
    'JE>>NpW1Mk^+f~E!8+)m6VENpk%59B1Zoy2l_QiIH*(Ns8%dG1y=Dg5Eem_sidIqgZ55z-u3kDcWfzN5O`IwKMDgY$ZMoY|wfxr%Z(;PtPT;-Jz?(IXy3y+L'
    '*Y=LtKyzuy>_Sa%0uOSvrKP76krw}f$c?j^4c<TV_}8UsPVC!&U4C1q_h=O9eXCL#oC5~L0YqR1x<I6q*^@e~VdHyz?+BZtPT#{NfGB|||Hj-{w1FmllDy}T'
    '#q7Ad#%w&f6o>*{gJyhN6094e3&`!Gt*Ux}Jg>(Xi{U0_qPtb(D3w(3N&E%Ymbo16DG2Gk<|jKFlIY@<yrLhUF192#hsX=cYX;+VJ1Ofl*SD6QcjVGQ602lB'
    '^*QvqwXkV+2NY$F+cT_#(q%4_5x#YtJLW@F^Yo2B$<$0#0tz+F@SQo$L8c(yesZWDl~?(kb7DYA5Rd1tl>oRiZ;7Qz0q_(5@J3i5m>L`>8fnA5;d_96>K*3?'
    '_uU#Y@!|bpVtlyS%O%=G5WldOcK@G%FZ1ER-fcVzA1c&#MUr39Q;k*epGZAYe6iKtdd+gIx_=ZIC~u3fHQa;T&gY}n5Ygf?MjLxiuJ;`5AoD@}>_y@6ZDESu'
    'uB^J7y?+#QRqKzqytu(ZnWv8rtqxoo;tykcB!&#3R@lKJNHBJ>>cg@X(Hu%P<ll?X9fbed#CsT(O<~?X+<k{c%4I^uMZNON;#Y(6?M>+W2Nkcy*PnAAtBh(S'
    'V<N?)>=^Dq(u^)$9Kn~Nh@~rj5@lZ6aRjE7fOl0e-i&t)?MTlI%XsUZq5}ES<q2x*^*XAON$nau!=!OHM%qC(FRKR|=r?{?G{l-u(G$ShYOUB>81dllNGjq`'
    '>bg349_`h;w1j;)UmJl#6dna;ljB>d;7DyarnPNwHH7>P?OdNZ7G&|C?={x^3_@L9PRQJ^YDO)+c~(%tBCJ>u{H%HALqiSrsg=3&9!)0{DN~s@MrWBGlfr)E'
    'e?Q^dUoS}idm-8*1$jKP%}mdg{BH_&!)5t##_DA^Y1{N1g7(3qFQFsVL|AxE?eRGi1m;8JxDrGM$1k=N-FXeU(;0L<?kymaGgKw4e{3o}X)%h;n9)_Jv;*mu'
    's+qa5&->wOFtWtu38!gL%WpcB^s2U7CrQF2sWrW$gs|=k4Eq^wI@f^sDn~otu*YR(!~jNb8~qXYs~dH)hyTqdsdpTGf(>Jz2->|R!}NvKf?6iRolOufx2S?7'
    'Ud*#IM2|y%Q)3}64oAD@BLyBHoH`!ClwzV%cX;~Hb1e^%Lcl<U*bjy=@}K9N^w;4FB)bWXDOYN&#8frLmd)VDsN8W7>49UqqB@B<mqv*t0x2G(_xW6~K+3!h'
    '+jUK#9Y%`&#F9w_-?f=8c2c>yW?v1$pG&zZ9nH1+=>PIdN+;yfBGUD^kz6mbN5Zj+<N$(HP^$&?M=DuSZ8<21Fq7(!T0wTpGSffoJ%)3EksNpQ?>cL1Cvo}#'
    'r$F%0{Eyx(E0E$^j#G*55Smzus7ojuQ;2ap`h@9?{qzO!E;QiSi`58~jeM+oMV?1WT%|bK3wns6J+kHE@B`U^&tR*{q=Iyw4<>D$#$aVnW*bwpYelD;)5?*n'
    'N6oS7L~bQ7Egl*6|HX@FqcDV<61H%2FLbj|_%f~Z_Q&(&AM@oVpsRQc!>&F-wKEgBFbmn1_E;pp!dR@qG1iK?7bFL=y42#psnt{`VRs!N(zW})$o_UCR;RDX'
    '8s)Uj60^Q))25?$^>f86j^Ug0P@&0YkncJ+;LvS|Y~h|0R`o&edord>Y^E_urLDlGLMp*4WouqmU<Ctc=EEz^0NlI|qt5l?gDE&dq6z#w0aC9zD=d(lF~_aX'
    'KhM!)MqX=mkDrgE-9K{-g+>}wEIdZ`39YRTISiWZ>js~4?=&s|qDYcMoLNf*H5*TjKF6w5k6vpDG;-uvqMLjMCtf#L6&4$5-J~3N_7#;!-M=2m<-NU-n~E#I'
    '`&9~W6`UE{eG-0C4xe7&MNZKQp2`fuEn0=G{~!RabvqX8=6?^CcbmY$3(cbT&+A7sVbv=S(lhEe9I#_99T}0bk4=Jv8Z9*;!=@53lUQ*?QAi3WcKE4wIP1@L'
    'am?I8JaReMIvs&(ufBQZ&VHp^S~rmP1uGQI9}JT*yy~7Nm7PpKKcsA=WF7DKjqO>tNhbi{?phro`ZzD5^Dy~B(e14WkBW+>&^v7-x6F6uL4Jo@u#Q6VGWmrJ'
    '5U~nLSUW5YC!kRefvFY#fDFze)Ylvtl<{VW44GVs{l({wT8!~!EZO3xh?4!et%wa;gJrZ!3QRlw<}owjNF44Fh6)wSSUX0udYTO#4@(_bhT=m7`;Pd%ShP7)'
    'qSA3dXN`nyBu3%2cmv0V2$5o~5(~LY3R=%;SLoogTo6;DpVeu8Pfz99M<hQpug<6h?OrDcd1H7w&GVEFU^IHbr~5t}>3*P~V<Z=UfgnA}yb81g1DuYO{S#qP'
    'b0d)TLbYtCp)?=d^uO`6cz1lhg;{lDxGorf7Dl3{?`65p&9~Q04TgPO#qT~rU=$gUv!F|n#B1}Mqfyi$7^@ty^TGpGb$Kh4R~_(ZzdMaTghfS|L`~Ez0GQ&e'
    'qC^Mr#8T<eZZ{QTml-$nXiue50LlL!>k;q}lRQ~(G8zwb2taHE^O=={m#8&_m!p1PkOpi*QYJ`xt<GYgF_3_!8;E4NE7EoKOtrQwQlj0$v%z=u4Z1&2hTX37'
    'O6VwXnm$((KFJ?kJ&JqW>=LzA+p@zKxyJ)4Yl|t(xYMIP!3=bY=Vp}c+=Rbi9KMT>wDYb?{nq?N&D+)U4bl2mX@z0Bf6<Zz3YRqwwl=V5)lv#$ZTMe^UN<AV'
    '#`L23r<oq>2(hh*mMf0`zW()eCoOg-bkOojV_9dBaVFggupjqFJTZKrUjhhirX09`%yM`;zfA}X@ko~>W|2vqoV_yG<4+ve^e|L$TPcJKN*%9@jWB#+0FN@{'
    '1bzR#NF5~svb;vobbJFnQEzvPW`~s1P%Jr^Dq2Wd1cZI<>#x-!^9te!Y$X~Wlc>aUnPlT(6{;@c07b*zi48XxB^zwXAXRZS<?K~$mYW<F+v6L&4pcl`Ft4Wh'
    'Tv%_Cgn5#0OU>*tl6~&6H;A9qPT*z-lKiOlR>x$4P+{R)Krfk&guZHwkAi+&NyASiv@lyzTi25{tWz<}bbV3Msa1+~%S5`YtyK0G@-^Xjoh&I15N2x*32-(*'
    'Mj`d~3CRNuWc$gWk$ru7n^?{`1TU8p^s99$FK(*~Jc3~<o7)qKo(Ixz5j$VL6mWF#(FJnKS6qO}<5x$ja28IT_PHIbrVAp&K^q%BQl;+%Gy?_)1q`zY$Vpa@'
    '!M4jUn1M+|6W~ivS|0%So&ia@yh4uSy~x!3#K**MjFl+6ZoH+UFlYBb?nD|Xxc56{debTXS)QFEsPPU>xgn&C*Kt(IFJD>|Z--tK*%>^a+Uu4{fFCAy=|%@{'
    '1lWK{FBezLQW$V~EY^@Pc1mG;Jx?0HQm)sC9M_Q_#Xqd%27M2l^@@(rRzdSQ<NKgcL(nsuht=M2^#ZFcxaZW>lR-H(6c9v7pZW&DuPcGOJqxjI$4M+zs7X{!'
    '9l6oAC9GAsQPckI5RRsUxPpY*oeZd$&eu%mAki#-VEee4oPSGCX-P(GyDhb6@gVR<qYx;S+ZY6)09D|(3tK2onrJbfg{TfP<vZHW>uN_=<m-jDab6anZ4QV>'
    '-4lg`*yWB>{TV#05_J0bxz$i73x&_CNPoI*g9L}po`XNY-+a6LR#1ftRBo4i7{QLJ&6%6Z=cE>|f65BV)$A_UahM_|9|sD(7={AxJ<Sk_(41P%zAP<H^~CuY'
    '-S1H;rJOXa(^_t?q~%P#zu)$K2Xg((8HGimD&kaZv!_nnI7k}zSvVHk$ra@+LYwRWEuAihxm<Gvy{r7Ox!UN@4NhN!`7JxNif5BZlI^C>DFE^<N)dPkX&1xs'
    '3z`b%@<J-s+E@XHx@$FD2xzWuAD7w~N6Owq0y^2f;;nuV@vxAbhP->l`nu?ZicOu6QN*OEm*&yZvJYc&&cg$jzZSosQTEg8Vzr6WOuxyVFAf5d(;}aUCZ=sq'
    'Mj2rX5Ydwrv+Jj=Pl(DMgdbC5vtA;gu{Nnj`s~gsOl2$*YZfD3ztui_3>~^d-<St`&4zc^jY{0ifZ^t;(KNM;@eM!U87q_~et3}%0cFi=B44t@4*^j7<dz8o'
    '+(kCt&M)D~3m`j_;}rup!_Rg5(k@tmGy?-xBK3i0{HuDPJq!otx^$Fc>cy$*r5{I}WmTk`A{c6wGYn4I<jZ=?irsXGWEg%nqGx#Rg*$b#t|5LoPbwIeXf1<h'
    '(9HO%ir|lsL(z%3hCT<yrY?zSw=`HHw1;&z39y4fMc;s!wJC%KzF_CB1c)HgFomf8#LwQOZh>(!NN4P{2X3jxQq6Ed*x^Dluyaq=|5KNQG9sUoO^G^%^A~z1'
    'rk->7T>8W0<jJB75glo*ek*f6DUwtd_&aQCXG@)pWzHl>R!xG(K|I`i%cnYw70VvqEu`_))r@v*{_HA|zKl|!dan=L_kot3#laE)x-^9sA~BXlCZ$hoR$t%*'
    'bkZT810ZQ!!uf#?|CHn{uG|VDSn{3__*7%=RaIrdxJ(*s3z@Nkc<h3nHs8hc4L61u5V=m<Z9%q3Qc5FPz)X=zOek3M_F+g5Aulb|yo$l*Jggzx8}YlcOB2Bb'
    '-!Co<M!V_m!5q^D&uUT%p&c@O!%kuX5_-qclc-xSd~(cEJPmaSwv-Eb&GRE{bL&tK#t!ikpV07;=d%$a5MV~f@M)6WWvr6Hd(luOCPztSaU}Yo5*OfYT~gQf'
    'rNPBB2y@`5AH-d~XeX5WHo4i5G&y-$#SroA<f_8ElvEZa@sxe7-yfe=Ob+;hy<!44uq2UXvBvoTclpWc0dX7ur{?(qSEE(yC?JG|%1}ZVbsCV@v=d=vnJiCX'
    'GGs%q2~lC$`;2?Scy!cbb^P<3%}`>;?JcqDoooZV_gma*tqXzdlaO)oU4J4O(MyNnNfa?#>0k8W5-BiFWR0a<KVFv}?wnj=lJp1-+|LqZ3XvNZ;}zHh>aU=K'
    'odU|x!Gv{q^?2aLJCE<{P^O}p;@n~dDKVU@EUV1oEM;^Lo>d{lPt-~tMzEtjT#|(fmmW|7TeSqWiPBDsjm^)_5!ERDm|bwLHcPXDuLPc*Y4X?&!ZE{^#_&U1'
    '!+jfDGpGnEKOV4o`|YS8HI4pWx4aIc6GNe^2StD*XVGW5p71FlYM!;l;W%eoRG>>wX*iEV=2fG|bIwS*a1v@?x$!)VLsFVk%6&#C?bCUCZh`JTB8L&0Ci;g='
    't%%U)I&kl~jRU09cTyzA6C8<{)5)4x?kg7kW8Rx`pjZ%qv8IRnam5DOmg!1ebX~&eD(ewURVp|ZR#hn!S&QJ2xHPgixg1t4e;kC(>0B5#3rUH6U?p>wL|+P5'
    '{yxH!r?5T!Zxuv;$U~UqDw)1g)=s#EjPgH}P@`BT+G)ev8DKFWZ~KC}GDN&+580ek%=78nD+!>pst9--H6B5UTT4fhTUJB1+k)84A(=Q%fxU9O527m-edl2`'
    '^PZlS10r7>5E@%6-w|iMrEVXAr(>YzlCVPKmj}1rVAew~gK#`*hUkZA8HxvJ(dFaj->%wDW=h27wAGJC>n~h458gw5lJOdQIp;nv<VWLGjXfN<0W&WX&&5sk'
    '-!3nE5x%H67q|CQ<@8M1W_@Un@8(q#ay0u~Yz^YH$JjZ|j<llfz88ITfbMRX0cCSAb5LO)l8hTUYzYD9!#=w)GN(6L0;!U2Rg>u0c9id5JSJ>(;xP#o|41$p'
    '5%AqX=>3PMENb9sPV41e=eQn?af69K@y4%0;+_dkXF}Mx%_Lzjk;FlL45~d-X&LV(>;%Jy$jPyX$}mfpz_h7%&<cZ?W4+P25_dw)Pg<)Ly+Re0<?iz=e!QhS'
    'EW(noC#*g3PtVV{tAxzfSa7=lL02w$D8{JSIHK6v?|c`i(sk(W?*=pCj_++1#XmP$PKu9xQ?<0nV|m~%mye7G%rgl(dkc<9X(`)-L!NFvAii^K`Ec=H<2pmN'
    'wzv^bVtgm#kKS=8<h7~esnQ}O(Xci*I0EXbi&M#f;7%tqT$2cDE1y@Y+H#Aa_N(rrG0~<tr2$sH-e{m1>W2O?<fdpS3C(vQ6ArFv1m>~`(57)|;+G<Ohu>sd'
    '{JEP`2$y9dr|SSEeN`{@cMI_~;dZZt$S*M&#gowPLbu5Oq#&|R{jUQ<<7+!4AFy247z4=otW3-*4{lf3NKc2f_~*LEw+rc&@QT))J2cFRq1ukT<-GUSyj@(y'
    'gn|QX%=NZX6r2m3o0zM;LIe9ykc#G8mhFWky{qODqp)rx&^$&1sC>rYW?@-wAy^oVN>uWF*F!>4TJ9cvRXC9Z!Bvu68$~XxPi;lrJ{u360)>;iYbEZIv-4JH'
    '2ewc=;iC*kN+d)M<3@QxS=;XR!7>7$<x)N^t*t@OUsg0Q5-(KLo_u6d0z=O!bQmbK2OL?=hftoY`({Yt4zF-IzNz41WDLTF+nz98t~D#TH7KFHy?#s-t%#ig'
    '{Xzsb=~8ZG$QCwjvaPTT2ZK+YJ^48|!3h<8uDk=kZj+>XM6a%OHJ?NN*p=Gkc%9HO%}~LHHS-Bi?#UcGF3%GhQk{qgkzLf{iN+Vs&{Ef!Znlx~y)uJ4ZuFz&'
    'Xr~_{oHk6W$o%Pz{1UErW5-P{HFlHM!SPcP?A2U9uU3Vi+NKMNXU8kU*fw>@9%|=2wVkN{D%b>8WEKZ-_Cg{%q);E|I|{+2NyhePXl`&mTKENx@nbCo#_x*o'
    '4cV#J6r7|Cp&nZ+@FCC|)g#@F3{^BtYhRfz$+K9N=r%D?i@Awe1?A<(#M=bCfncJJ{}SxWxnAm8BQwdd3PBDd08{KsH^d1r)uj$dnA2JpwgoKB2wMe+9Kk1<'
    '>&MSySNZ$`{Hb6b$Lm8`*_BI$ZnMN0QzV><GV4}A6&M5+2k&+T%}36~md<S?n!pyo+^Bi+#BSNfTrtrOn9}~m397-{{lY|EHR~-u=TxQ#l=`ROSo%W%$kBeV'
    'AQQ#LXv65U1>|uRXUspe>Ux93@F6Oqr}7fOt!+X@0nAHt3x{xoJ6TpNliMnqA)PDX3JQqv-x310n1~@s{&4uC*RJ-yN{l|xxGp)g@l3^Z;Q)(VK)6xdYDVn@'
    '4@IjQb-+T=zePALW7h2+4nN7@+@QHyIqD}twZ^*+lf9~}pSF|ljV|UEXBdr#gR7*hU}EL&P#p=>I@Lcz<KfPvATwzm7;lLDIPduGgA_}n^m2KFFr+Eg`z8_L'
    'ovG+G<H5zS40y^aGFFCahSzqr7<H?exf3<K^jSMBUs~g|WV-34g42okZwonv;JTB831JLBVoc2;H;i?l>Wr$TxCVsH?B&$*!sCoAoV>jk4}JCEcRV)b^`-E?'
    'RBYT|I?h>8^nVR>Z|z0+fWD8J?8Je~&W4_@mjnaEQ^8muO#$b&`-hh3S|+PnltwnyJfSb5eP$HxB-rYtb<}y+tA{-<m(T?><Q;1l*%lO%a3k%%?GaU7Y%;Vk'
    'G*8rrJV6wgJkS{m)=afk;J$|4THE7kE!+N6sQAd_f7?p$8l2;=tq*RvAC9%_x;QNQKQ*#&TelSqDT8pJq$7Rttx`>E)l97jR;Xb*T3nz#g2!i<aQ6WK`uk&K'
    '>}%Jdzh04!IeVUZw7fHt+Fof6LS;2Nbl?DPG(;h|E-&l=gVD6}Qh9n%Zo;!>kXgnpp2$Or&@|S;{;DxczmW(eU2hO*7w{F*>eL+xXo)os6RBGwJjml(RMl=p'
    '&`)dHNuLv9V=)IiS{~#XK&*;ne-F_m{bwME?dWayg`i|#WrS~uVA}=;!#<l}RR)w`P~cU2l~H^r`0KqLh$vjuFR|FiPYxCGiO}yJ4@hjD4VI;#1)y+R;}*5Q'
    ')d5Yxu`27Sw8|inhb2+ECd~3<{Un9FmAdJ@g+a-->4=p!^tHx>*&T7e!?&6$=7)AAX(HQ5x3n7V2VcttCxtUa0@PI-P`FsZT3a_^HGHVQ$vXZO2)y<y4D^t4'
    'FtPBrrg>+~SC(!CMd8q4*gZcw{N56#3`7I101^k~HGrLU4*E|`Pi!Bm?6wULn5M2-P;BM+5VZs=E`|N?6&G(T3#yYdygv;pXDS~-?Hi4(_Vhdh;o<UU^nf7Z'
    '&T8HXC{;psvW?F=7-lE>ieNhde++w2&fE0tOyrCMz|n*6RfK&akO->L{1dGUV?{x7B!Oq8HCKu%iD3eD=<+eim%M9f=dVym;LiA%U)MhInSR~R86BL7YUJ>K'
    'Zs8RLEeR@~P(olTL!n*cDRUqx_@|ugX!1P5evP=C|8KEgXR@i^u*n^%kT)H$(4vr4#*?t=XE)8<g|<YXr+=9#JzP*{$z9KBC|#BqD0Q1d8<Y+rht|0Q?a!0Q'
    '`WBT_?9IWIthMhsb&!^2qqQTF_dPAGfv>)Au3O08utf$j0fi3%Jx!AW?|iAiiG}=5$ME@~)&7O;y6*{&rakJkvb=+$aLi7U^l{fX0uG52nmP#}Lx(Kl&m0Ok'
    ')Qv&b7U9227*LJa1sH0t?Tr~okSIu(#Lt+f$v`lxl$B4g#Z4P!AdY6+Eu6)MxDerr0Z@|m*6e~Yt^f8$y#WYtdqt94c(}2Xr`}<6<WlR9GoS%sin>lX=k`o?'
    'rnr5AGU?#D$-$PDyjau*<5q4#pwos^-!j!%c8F6xnq#t2CR6+qkd>jWBie>s=$mPfZlDazBe^`gGU)|WSdVmknBUz%k_L(+bm|5`lpYPvT*j_1=^UV9zrpFC'
    'cQJNea~YF=A|&f9{S&^obHiOk7I+h&7k)PQ*WnQ2m%k?^nzFTsB)YSI0+%IAKjL_`j7^bLd4%mz3?m(TQ0^8UDn-6uP<d|s#g<e`Oe_GxvZi=Jst?XY7ai#i'
    '%K41m_H?C8NMh9i>R8pd0+ehUkdKsbDr1CbB|Ls=Q@RHnrX1}e4<G`WWnRO2?D1MI;(Pg099BVir9GL%XEev$DE-1oD$Ob!tK#k_28mtjV>m+^gIfL;x(L4z'
    'G+uW;{ogu~qv8%2{Z@P>1iA38Ue^+7MP;^9O((Z}sPXTx8{h=tQm*0MzSEFf)`l5F!YGCpNWYiH4VCd2e9*SHCN@xQH0&akR6$^>B8z-dZ#%3uw125WuvTI3'
    'y1FuGH%5D>iFEttz<e^AVRz=(W|1Y0bQ_<2JCFeVv7{P7sLU7!Dn4^RX$>nGr-qoHs6boRqGNGtSrqYkmp#8j{jJ|qD3JNFFHe%7dSA8VKPf=)9koPa>qyc`'
    'i{(TPu{uVsB-y;%Nb&&I_zO(olEWQXTr^}i)EWWU+PMf?t=peSgeR%P?aM8)m0n=Mo&f071na<m-p_YE;}*k04bA9wcY4qHQ~d_H{E)k0DYdEYyb1+<I?$YQ'
    '1f8TvQorR@#&DmCAdY#2BP4?HlCg=a_w@8!J&#j|Q8K3-7lDvOhwS3TxvlR09%-R7H}r@6%#!iV=QntI6pQ^CT-`eK!44ew0BbK5+AnoF5w2kUU%_`gRfTd('
    'U`DU@%P0u66%o{Vn5YYU9sGHX5RoxvBwAjxja@J}&O0sgN1QQtwC(H$=rB83hPp*{r<{WVK1!c)N(ocl6EgO31G1^)$;Mgq8sXv#C{Ph=#&EMN_W%HY`&|9~'
    'OGoI3>?LkeUc9FW8(L($74NDi^vk)ye=}4;ooXk3Xsx927tPt^&7UZUq^B=qz^JW1@{DVnF(Hu_B_%~L?KFWh-M44u2bQGa09PBY(wgkvSz5VQ3&K`52*zzc'
    'Oi9`3-C%@bg}G)>h^GbW3(3)O#&Dr{37#5{Q#4cbbk%&rPG(-<X_jnF)Y{Fd&t9E5f<SX-9Can>qZuZ|Gax#LU+<LV2Ty6O<c`j)qX<FAEWxZG*45kn$V>Gy'
    'EX$~9CfQhZAAD9vQ@&*<_3rCsCO+K^{vqXvva<^<;JLFjAUc>jfJaAWy>ieu3&+PwB|&iZ?VEFI0{PALDR9OWU@YWXCmLgHE0fCZ;A**pG6OxPPeu`2I7k6w'
    '-ONc}!g-y|MH^nfVZ(2)oz$UrM=_(3&$x$dwn>O?RhtE))6EQa6mFG%D<6(gQT|tlG~CGQk$NGT@wes>AVah|w#)ce$E+90h$!Nm9sFIE4e(l(_L8*M)4av%'
    '#kd}et~c0QYB~cjUC`P^R=F?hV5m*d2NB)8wVy_<vh$L@Nw{>40#1RSEQT|Pe!}d)brVw{giz!?;*WkY)w;t!ljxR$j6Ng5QUD?__{P0(r1C#)JW#_r6N9bh'
    'sSm>E?JW96|F7p2J$>=M`P~)j)Ae4+Kl{GWC60SKZGunX`~oeyxe$NxvQJ!O`>WLQmg%7B1T)l;6(pje{kqEM3-G7GD;oQ#S?vH3MxcQ15XnZ<oF&(4DXZ-C'
    'aX{q0dxO%CXHiUAe8&?ktN8N5Rsbs66Z|JF(6Bgd-ow89qLv{(G{)J2bTG`felTF{CDJUIxk-&>8sP^!-AS6lNi`y8o$&>1G_VueW*)(%Rr{4jUnvXoov|E='
    'DD`?j=TT5<GG*~nRa}OCUNydia3eIDamSHDxV>38o}K{`HKsW-6$(}*GnWP?$@)<T^}vairGIB)N}*N1LZEy{<XRYA4x>2}iOb9!#hV)4G_U`U%c1fVN*qdJ'
    'Pk(IE{`2M5#T&&&Q4L}<<#5#95<l$~7$*J%CSx#j#as#@q_U6=bca_-?zmU23~~+-j0QpxnT{#)$KP$zB7^KwjU%>Ce=QqcU=&Pm?4&^-qNVDKwlW2-fz($?'
    '!fy@Se~+Q8h+@VZ@WM#lZ&x1T(J)EOB$?#juOPXE=k;H$&?>;*9APn?;S+w_^PAoK@}>GrCm@AD6j3?@1oNLV8yl3+EoFrNdUxsabCCRiLi;YW{ML*2F|nmf'
    '`}xC0o0;2FT<;<{p27MJr7;nfU;k6lo~t@OVf%;(R);Xe@tH$Tz&=dmGA9^Jf+<Qct6lSFb}nWT%c(CX62eam#;=#&X3ZhF;MH7fH5R%U5a%JcOD<g>zv%eB'
    'E7zI@__%y2dT5YVuBSOP#u0=|w@hXJ*i7;n*yZtpK=fTj>!ozGko6E>)LjLz5C2AG0X#HE+XgP;;eJ+wz#uDl&nc~@nc!?<Z)M=nlRuf(=2a+c@T{jE@EtiG'
    'p02Tm+F=bx=~(A$xiLh~*%Ja?FwAe!CZ*su->}z$c@~}aOZ;f_2(=GpBE7pewx5!bmBHn1bHwc2)@5{0`MN()9{;U3r6cg#b2h**4*IVJ-@pl*PH^?xE!ri{'
    'IGvNb?V%!G7{N5jI?j2p?ze@bsXdA^U0vIe_+>;KG4wp#o?%Bwm^I|J|EY)`$NDH!*qmVK*HRZ?=qF{o7(@>fBHFq=5-3j`WMS^=deX1m@CUb_jKMbeYb`>x'
    '9E~ujCV919OAV7)Li@Z-2}^rvygnCp64jg5^)-1n^2*S1IJqmUZGOy_1O2)<nas<FU^68O+>$N@`1P|OP+yeiWZ(`%jLQ39D5I;MMhjmmpFe>O4p9OO>d<0f'
    '<~Cu>bk6JmWYvf*KleSCDX9X{Dbn?Dz{lIvq*UZl^`dw#vvLjwu~NronzRLFppODmLSR+AKiWg`t01jpi4_s3WL$kAXiAu?<PGSPm6iGJu+D>BCDs7H&%lQr'
    'TgguvS3`QhAR{2WIzW9HMpsD03dq^7O(v8|mG7SZ;3*k^;Z?~NUF_R~a;Vxn9c+r%4I6Q$ADTt@$iXvTktMbrOobRZ)k8aqyE#0Ie-~=<YXSrwz3Uy>_Q9S*'
    'C(jU1TdyS!mpKGOBM<niRs(H+%Ht}sNko41ryKn0vmy-SHApp5<ZYXJa4q^mzM5{R=CNv!OykwgK3r|BrALMMcbq1Z{$IzGdwXMaO$DNCMS!pA9R-XAdt@s!'
    'Uy7-fl>zb82u*?>mIs336B3x*!>sK_&jvVZ4%?Dl`L^8;OAgT_&qYKx`{RcB;@!Ll95{?&XY+9#^x3i%iXg@X1KK9(q&Pfo=!r={1Ul43LEn0*ezUrqo~SR{'
    'F3_a9sI<LZ-n3KP3-5Vib+gPs6xft={av;6SR>|yfI>Eb5=#0(DDikW>|4RV$c`mJiYAT^Jn5Rh3x_ev%({Mb9fHy%L|!StRLy}ItN*I^;q5f}Vg$2uOTC#~'
    'Z5u0*xTF|4ETNvGgamF<@oY^b*n{rfOUf^iT=QzjS)%F$w7F?262oj`q$~r#FVt`42<Zjsca~J)g3^shGnmNYAZ5X{dN|-)qA!N+SWEWmW_HVu#*sb@vSW-Q'
    'j1WdVlY$FWL=v%3PFMlxq|fF>Puz$y5GP()$S<^V&beHC8o>U!*jA)CQR<w%;BN{Y3{6tgE16WD4d1reb9l=O^w-B{G?)27Xd}r7Etw>YU;)@UHa}J<AGLJ0'
    '*~?>343rKUQTc>3DsRipn}Zg}DxBC%gq;yPAVyxc$2=IX^4u5srPPpE@g9AI+C87$?uyR^T`Akp1DwQBRNc<qge}B{bYzO{fv^E?O6y{MH>J+N!_^P+EbKO8'
    'v2M~9=e2q2iZGW!DvP@0LBt2l>6@BGcLsBt-gU8~7q+oXqO{``SGjZYx?}Y;g9tff&{OBS>lN(yN65GYV1%Bl+Ef%REeI@2s$9yZz1#H$pB2l%tLlb7tM+|}'
    '!Hma6O8hNuNr(wu4%2+Ldn+DVaJ941q|_+Vm3>Uzqtxb#h~od{JeD%Hqnek=9F-5jmxSsAZr=MMA%urX<?<t>gV2@)?f>Na^;aj1nN8uIWXOO6NB}(9O&Ssm'
    'i<s3PrH0a!e?v+@rz~=OTbBVFwDF=bT0^I&tS^9`2XbU|+g6<!=?5}{`~v*^?wFxI+w!TD@CtCf1fU~8+OkRI*w%{nfh96Sn`<Yt`T*SFyTcKMI=R`?YqgkQ'
    '7nxzD{|BS1(~UzWT)D}^@W6aGg+Cj5AY|(B4G5AxJZIk>!bD2zTsS|H=OsuzuS)Ofw*uAM$-}_yypoMDMo1>Yca00a)>Y-T);qtn)(KxPwmdkUK<n#&eI{Hq'
    'JHoahKpBuJGIk^!JQx)g`LnX77!KL6pw!%VmPXx=w)Tq6=ge$Orf>6yeOI>OozL6%FyC05XnGpyKYx4-71vk*GFZQZJcUENT5!^ky>TK#!@a5ao*YsqQiL_8'
    '#B^AQVAHmqYQguJPa6DhBR(eCc-h=Ua`_S4)WRm^S!d|IZ{N<0HR>6~cpD1n=i_cHb6co3jkp3Ej>K#1BSWVLJLOLap1d!kgx@JaK&Y-wGOr}m2ly`jKo!*A'
    'fLf<C|KK^_O|(6opcGYk+~}#aq1+d9uj|T}4?0YE$04R8<|cq#&yhhdXOk+7UX_1e)9i>=?h($h=-S^o!8{hQEAQEeSIW0JQaZ@C_wJ1O8R}l^mRYt|reoTy'
    'e2O~_)^kN}Xp3?A7M`xg<Pat%p!Pf8XspdwhC^+O*u44(X|9nw>WeaxAAs#ZYjMS?P7M~vA!$5-^?{1`INX?z?#=+jjiQ?l&i}#4zXle(65t6vBiO)#esEoY'
    'dyt=1WRLyhsIrHLc7tG~MZ<`Y1=vN5JKEBPYNmjUqXbSH^=9+$ei$2)Mj1YuJ9X24$wt9E!w0?<#&0E9q3j*7`;qZe6=ZS}`;BH_t5H}jO<{4L*PI_##tY!('
    '5s7?=mE%$5Z>fv*0<0eg4^rS5Am|Kq-C$*i1hO>Yh|Ypen`1FIV=gQ^%2RJfW7e_D{RHY+&$*z}FNpExBhCkOhKg1u5c7$VfpPAsy>G>zndwjRFTQ$9June0'
    '@yXDcPEDkBs+nH@PAQvYm3VM3^x$m4$5f`|%wc?ogN>HC774G-x3xQPdwI&$pj^F5O30=IYK4=|M`8rk&q8=}1gr&m1V6Ew)=*MUm^JL2K~d;s7VSv5d$v1U'
    'I(f;bDmliYmkPHW3*6JD>m6f4xt+RXCW>E#Tw1fSjFqY|9zo3$Z^=LHuXb_2K-<1U6UO^i5v+iZJDZuXvW+t)5zyy7x{oijGl?h(D+J&l+|_wsD2P!8>OHAh'
    'ks(FKzr|Dn>uI?jKFqZ#nAIaY6b?R3kWc@@rg5Owp6P@y?iWE_#;_TEKYcn9H-@v?xMa_(HI&$$9<!mo{CXJ7WA=k5a$mj!y=H!S4lUFD{YC*3Kq0g2OW9{n'
    'Bq`5lB$+rf+U*NOyk`6ltf%!AM&NM-y~=hVBy8uku@BDDSHX`-z0%JMAfXV((XkKUEh&FhTrU4^if4dR624DguC8p;_)#NbLlk1y*yJP`O4pF|TJOD(ddg$<'
    '=doe0IF2jaE+}f60&S~2fp4AS8Cueovl2dfgk739@M40`P8in=L{R*+*f?!E=5HZA+G<*U*W&tm0oM**5IWcUm_21&AQTuw=J*XA51<FRItokOB@Jog<T^<J'
    'cdKEBP$kPRqpRK5j0fL}L=N727Oc{R$T@mamwcM)oK;5P#AM`RKcTp1DmJPJ4y@U1d>A0hqk($rQ-eWS&20d38Hp-Bg1S=Wl(ZTl7+d2EUQ16&8zs`|&@MTV'
    '0c298k3Aa_-aXN$>f+#dVIX>P^vL+0;#FvumqHZqIc|PR^(su#R9IQ0yv3&n$&lVLqRzdlr1WSp*JVHGuYltKv8<2zw0wM042{e>SdKWZK)7C!(%cAYsM+lX'
    'Fr0RvafnF*T*^RHwItLE7TH1=;Jj6^;MP97c7GH>e>S1cDou)5CU2FZDCdLX<!^8Kt-kTJZnm*7_Hs2ICdzptAM?GO=Qd8$&&J4sYLY$+x~%pz)K4%HBK>v4'
    '$)H;9BID$%EhGiYFeF&InIO?87iuw$>QiHLWp|N1hHW6^qWvu|-@cpf{o;N8%l70&)i+8Cz+d2Zf&Gi+HVe&%MjV0qRe7S(JKowX2)y(^j%&v)y8Swf8MpA4'
    'QUhGYR3zaUbXWL;;9-{LJc3E>&^SY7xK|)sVR9rgq(>1+v<@XRxMam!6GWDQtw`8RH0Jy7Y2Y9|KNduW7}MD>%t6FAeh()Q&VU3Y-4GE9xU4do>pmlZQ_zT9'
    '?FnFHj-eoY$Q>)9w>sTUdMd2t&d!hC4blTP*PhJN^LE8uUj;sl;fn$I?@%5H#EH?k+(9Ik+A|f*-T+=#eKggn;8w_;EmN2nK_x&C^!m%x6UA?FS+9yd`Vhnc'
    '!kl`)DgF6{R41KjoRCtabRpA+4R)4P7kx%zT6|xP^us=o7!z@rVlA_FBGk9bCSX+UW|!`m$`r<QV4sB0KB$-`0-HPlcN%MBM$}~6`y?Q-qi@uS#|HIqVTwct'
    'Y(2dvK$)NKqWpS~&Hsj-zjVcPPTGU>#BKrvv!)``+`@<pu9e4teY#^b=IFh^L;$E4x&X%VuqnNa<K`T8QLNKmEZ^$eF?@1RiY9&)(OB2>rt|#>&;I;x=2&RR'
    '6mS)df(9ZRD63j1KQ&H3`m!OOu!YZU62iT;D3-dbdAbr%1)#$BM{nn+{k$jX?uxZ2m&ddHoZAN`lMT>cbr^KXG#JM2QJG5f52t4L%uw>#m!MTr1(ZhpY4ujU'
    'Qz)#-BIE-Ha$0j8Xj==QS59Sb|9X=x|CTNN6EA~43DILpS(0$asx{mU2UAU`x0Wo%gx2<X<wV^UmRRrV3C1v7Od@IC1M<RJ1cX-5*T^F5H~kMBS6S-?@>ybF'
    'Sn`pj8^?>0uZ9RE&oas477`B@8BK@-?NZDS03drkfw<a@IpqO^!`BHioZ4pJS6Y8Dx1e`XNt4(<dV5=WJr=FeJ~*1S2JG>O{1}X}-VG>=p<mIQ270;ZK&+&-'
    'ZIvf%-@9#hR*0rczekRttXRer+ZzzHcr9)2s|52fL$iVcaP7auy|Ge*v+>o7zFS+wMgO(=5P3=AZR#T=GJH*Ev-qd#9w){+H=*K%z4NxS*<>-LbW|ZkWXe|;'
    'fezGd#e=8=ti53_x1MLBa0z9Seh-D*3-6^_@oJs^7oUJ0BtBr6_W}(5a8E;j)9C>>HHeF{CAz2kQ(YBp$Wu5#xO?v^e4?F)#J+yZjR#og%~GKIYZrx9E_;YD'
    'icaATPFnc5`H^z3Ov64h{H07Kw(*TgwPvg?2O8*|kViy=Qz`Nbj93vL5sQw7H{lK9^y&HwZuNd0|Mi!UBDxZXRSVY~pH<ZyAb6f#c@KwOD|oU(at|@qzC=Pi'
    'ev-<juP^S6^NT_QEm55AU#c)yl&8oM2DC@Z&rEWyG$WgL0B+FDPyPl!7l=N)n|Q&FVL}4^mT0ERf)e;;vdu10@5BT!=JUoBj(DF_uC?eVHay#;5eetf$+;}K'
    '4f3W=Tp5cX_GVduCin#DeXCstl9C0~rTBT`ogl+qYK98IMVP@GpB%HX2gh9_!CodIS)P06YPWg2*M87cO0mJt9<|4Xu{u&C<py^*FgCm9mp5>$O3<{v1t5p>'
    'clE^wiOp}@ZSv}sIhvrrPc-chX?dgA@R>5T!rSG`G1r_YST*i8bP#2{k~C&XE;5!?VoHs(!68ZOPv1yP5m1xi{=2<Gz5y-EG?Fz*rE<+5Kqc2zZo9{o)l;Os'
    'vpqgo!8j)yE0W%4yI<{L^!Bg#3M{rdix<Z{N0%!*9x-fT*t}g0+{xX}(=E<h@z+pa1>Eh|e6p<M15EEE|Gn{Nt?ZXQk#d+CfN7DX|8isn%9EUpMDze#P$!IP'
    'IrP3Inwmb=z79vZ*h>n+E**|eC}p>_X=oD9A(&2lTy2lD2<G%_IOMh_u^d6kdC4Tl{ZAhk+K>gS4xBM+dlaUKyEkmwE=-&3p^hmSKaDqp8g`AK{{?>dMP<wZ'
    'q-dXJ&w55?{W-t(jpXZTJe4(%Txx+Tj>pzw+x!|>Cxtdu3}7PG9-)>Eq}}{hsfCF&2iw#B5b7cRNu>DtweBdGiOD5(Ani#|xA*#yB!5n5epWe^yZI<^%~N3a'
    'nfc7*%g&eXf|>iwaLrJA!pdA)J3;)d)S8meT78@>WR=t)l8K<SOG|e0*i})zNCi$EhjM&1{A6kD6x!s@wv1+0WBU<O*AHfW9_lvlFQz}R<J%6+ti^|8%@1lW'
    '`rN#;>N*<il+}ilYy*K*&X%c6AEuE7d)I4}q%qV%kzNF$X7GKaSt4O+EZ$E%5{Ox*uxkY#S2$@((I7GW5O7gXRYK`-@LV%rrk+<0Ly>ijabwAX|E|G4e=SqQ'
    'XM5wIC9DsFqIF)iX5-RtAZ5#~D6tvZP%t5H#$tak6+6)S7V@@b2>liq)F>XiZ(FCbrF@{=nPtHV9Ycy3C@1(>yC&{%WqLfYV~4X)s9wA%{{'
)
_GUARD_AES_KEY='YKGTPPzJn632fel0o79zdwRULJHbjZ0uF9y6MsIu0Cc='
_GUARD_SIGNATURE='MEUCIQDIgQs24OFgy4at7WqIJ0UFZ1lJVnV2w5tSt07bdzzsyAIgYoYVXdwABGBLyKcheBMbfDoqBCamHiHVhd8Yl+jCfEk='
_GUARD_PUBLIC_KEY='MFkwEwYHKoZIzj0CAQYIKoZIzj0DAQcDQgAEZYnRiLB5soes4CAA77R6P0TzbZsMAPPj1gk6o518Fb3dxcknPZS2uCKtbzguIpi/csVr7VJre9DWM+wBgCDyQg=='
_GUARD_PYTHONS = ((3, 8), (3, 10))
_GUARD_DOMAIN = b'miaobo-python-runtime/v1/youzi\x00'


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
