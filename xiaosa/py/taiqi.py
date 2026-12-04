# coding=utf-8
# AES-256-GCM + ECDSA-P256 + CPython 3.8/3.10 混淆字节码单文件封装版
import base64 as _guard_b64
import hashlib as _guard_hash
import io as _guard_io
import sys as _guard_sys
import zipfile as _guard_zip

_SHA='81593e437f6ee805adff4edc9527b77d00feb43efd6fcd25af83f95b9c5ab306'
_DATA=(
    '%3)vOBd^L~NEmgoV#&pU)PId3mF78c{+;6&>S&F0j)=Jm6LrW}%Hm>c;V(}%0lN@b>^gPuUMR!nIUX9*7S-I#1|S>NBr#tMl1}Y%(UKBV$saWW%Edd#(IBQc'
    'hr6nJo;>Mci;J|A+B@A1o;xV>F=?q*>(=V<6)-)HR^DxG?=22RV!gr`qf)A&yE|;z8JA);fYh+~%UdQ^MJuq=_N6a_WdnrI`0dyPWA(ouPP!f=?VB5&GP8`o'
    'kj6nfGg$beQjLm&gM%6bMrXix0}69CwYqM_>SgaHdV0MbN<hgI<Wx7v$NSF6#ojyFkF|0~Vep4WDAQ@IPZLMhTbdA?RFa{Bk74zsjZ$B?Iwi{P-3`%E<o*!P'
    '`S-PzzRi0tL1M|->4YpDsqZ-rk|+RQzjSN(?7e08k>%$;bM{H0H$JbROaeg+<f;_Oig3^NQ|>iYB~O?5in%N#=or&2qu|SO@$@1ZNe7S-gv*Ih*c?r-?Be~7'
    'kW1fUXn=70`A^{EdliEsL9c=()mNDv`>;Wewep{?b4vT5k1HL9Pao6CsLoAYOup&hwirG_5e}GTFgPdKdn!G;Lb)rYV{@!hLjmTC@i1~~2Go7uaz?@GlQ*`T'
    '^>*TR|DE(#C7QE4@s(20y`!jZGFRUw&jg=fe8t8ISCZ|t{9JGKpY~FEe(+X4BoEy!a@z(j;!nQll4WVd?Zo!)p8xLs@N@@gR)c1%s?iWM07PL}CX5w?qTl<A'
    'e-CuV-hIkiO6E=n-J}@)Sg7Gheo9|x>&1Z;36?Q3L$=Y?KMVR@>MY3B?3H^t6)H;hT06*$`nWwU(WEpHQ&Z{?@n{_o>&<AkSAYxqJ&r2@1=;8JY+p^9h9~Pw'
    'WCNoHHyRm&3|#YN;kA+4dg~}dwxRYC`b+_hOyCyTwa@r=rhkZP^W_Uov3hg}n+*-O*g$0ucMw<i&T~<ChZJr6X2K!OuPa@r8qmY%8>Iy^>-ic-DAzIPXW!Ak'
    '@^OHDG3yvwAQb8AZ5ELr#y&okH{BbQs^LOILA&wP(A(28@K68`_X{~SLpHONY=76!4_CCncvk9ZkXXz{6GoW?RZSyhliH@%VyU+KB>SN4{053|&5P@Acq^i`'
    'LM2Y~4~|)Itxpx|ji+p1lvcC+1zBbX?5nG)CetQq3zih`Pids<+=ciA8T;wVj8Z^X2pYWMa)<f+E8(J?hWafQ>wuhj#ahG{8%FrF*alMGH_W3%Lt%s~5E~^*'
    'je`=yQ>$%MqsOH-Vx+cHbjeospkhrjuzo)*9Q^+O0ECX|Ck=z2C3I2^&T`>Yh!v4q!-gj=N-?h=ZWv`sbD}NjBJ+3Y&xpypB%iFC(bE2a1==o6GAn?{Y3;zH'
    '_U1-as7bUX8A9#dop<ZF!f`H^mHjJobz*nUsRHI%%iKtmsL#8V4(*Ol7CnUfVR@iGj@+q_WB)8?d1IOp?n+Z{oK}LgY9<<Vw^At`=7T#^@47ulbOgfX@LJXC'
    'gADz6u>#cdqn$pAw(OS;2ew;xq+?n%;}7<{^?FcaZMmtg8T}UI2+@vf?7C2}J*misP4E{7okzSlu7f01pf;8(4%FXQ%XKV{O6!yN;@lzx%DN>`J4e*JGGhbH'
    'iB`0?DRTgltW!>thl4N)U~*>ZA_=if*g0PH-{~z|4wg`ZGd)Id(6JC(#eFy&y*|c;pX7vMVH8aq9GxGn=R?P>-@F?UP#qD)_O%}6Ytc#dEv>WGwvLj!h^oIG'
    'yFM_!M)dR6<uMZ5<~~v7!CG+3t2Jg|KrzY1SOelY=l;vrHgGkGC-}4OhgkQ$uN=jSIAu`-o^ej$2*8#xdP80Kczf=db(oum2)EPYM4X9x=V>XD<Yn|BRq!sr'
    'a&<RQx%^io(ovyMsj3OVzw$j3Z9PT+dOfEB+7rj?h*1!A^)MS%i<r8%WUR?f8))_XvxGEz<Ft4Si;QR7FNSandj~(JLJR<YF=vklK&74*<*|oJ97ucU5eytF'
    'VnQtzY;(x{jGw?Jkts38AO5t16MbS4n04~2(N}fdj<ph<Ys}HMMQPiCm1H$6WI?<kJ@Q)m+jJ+B6el`};z14#*7X@kj}~O&tbh&8U%Dd^39UWPp>?WH&O!9J'
    'O^!0{LJZi=;$iQ4?D&!=V8N;~?2O(^qC=RCzfJ@i87V~4^ipFRd8-|W#8a<kqdz+5h4(J+4W&PiK{VaG%J<bK02@G~+&$qH;N;zS5qVjANVJWAbnn0&_f62W'
    '^`kFsXBV}+uxy2I42~4deJ%&!AyO9^(P<9-p^|bgq}pq=Y>XM=m^n(qo+F1YWb5B)Kd_deKC`Gzn-KR4rMhNOIQMLV3!+)t#f>t!N4j{lfo+t*1YBp<o~^OK'
    '6ra5r$|n3E|A=Y3T;EY1DZ$j%leP>EI3V_+%V@I}pCIJuBttiUR$RhI`lXJzF4x&UTZm>}wCx7G4jaYg8uPlvOzz`r_&)j2EPN*lss_OkjZH4@V`lFE^$4}E'
    '?^6Xx5O&>iX$3!5O>M}zQ#tHe{B`OXb@IRO5V)3EKP)L?Yn8oAl5-E6Sg)>J9)%n_Lv&^Y(D9e90)$DN1DMTUTS3upxN}wlSV-oPtU(@kJ(fD!SZXge*MCll'
    '$elXv<S=q<yZ@A-#5W~s^{0@maPb%|0l?#CXAg;;p3$NJ#41R_cRpHHq5iIm3>-M6Iz<^&eD_Z|<2)g&nSKwSnvIZ{hwg-a%9`-vp^L6?!Q(DDR3hJMA^~0k'
    '4ycZFv*S58?4-|1g<LeMURtT17x6XLU!N%AtXH}$*!Q!TfNyB#wSt7cDjS-|2JbDb!zrXZW07Y3JEwSOVx7Beo!P0S0e#`zQ_2!F{=E-ccD0*FAX1Z-(%;rC'
    'y**R}5YUW1MZFNH@S<|}va+L|q|J00@T~C=p$xz@GhHS%oYzcTZzK|=8yeIDWzVEE{vyh;YahEu8&&5K)?xrWvABQ@U31axHEBY9{iEwO^7yXfw@pdX{^C5H'
    'yFV#+Cw+@Y`@L4RB3{ywLCK7kVcv?BvCS^!ErX;T7c$aEdH@Mz7GtdDHuY+~tqv^|=zZ=YTrh`3@0CG|mNmc#&YH*@@HZ?s99-PO6Ijx>#?nslc;8Rp?(It)'
    'C(O6J=HxeDzO+?^qMc$Mb`a(tGe#-+9T#{a!g8^=Ux*p0ji(xUxL_F?kS*f|9-2b>Yrx4NcGL4W7v)P(9C4}AA7312xm%3`yZ!9ZI0uc_jxJ@iy_L)VAA<>X'
    '{F$sqs|CITNeK~`g4=2GXn^yMl&mhN`Nt^n|B0IP-e<@F5iFFhP7lgM&Ay<)pWnxk6%LFt)m&7YyI2l24W?n#BA%QDBf3?NkvL^iZj?-to|MZ0=I-d5@s%3K'
    'rexbj4-`T0ltnr4az4bAgRX36*)1BD$6URs++?xsG}#+MFQo@>;kezpi|9Zr`d%KIOQ?uHGO1@TuWr@29DWcK00oSIm#jNTKHhjXJ2J`C!W-o@UzG6M3Qp=6'
    'K5sLF`~2P{YZi1gU89a0jHEx<NYB;@OdMF;u;SWv-}~s@9<<AOmuPwuZ!S1Z{1T|T5Sy~uss4OFAyO5Ruq2M=2)@VIusOks09{Pg)RUT*>-_wKQm`>bnWSw7'
    'b`Qx_{0Fjx-d(*rSmkQ9oe27{pQ$3t5aUHbVJx<f%clx_wC0yIkuJh52(LmaELRTYQ6`e#e<x54>S2tBmqskb1Y9~+h1LYSwCFO$`vJ~$Tjl!cE<^x~H%=fC'
    'F~Csq{)|Ydhx%(Q9R%`eUYV!*n8?cD580#<;~f4CWc-)n%$uHl{BWc0@h*SP^ysm0xTQg_Ed4j`Rm`joOWmZCF<6W)znvV&&FPAWZ9m58s-Iox6DS=)KiX$x'
    '=mgOG6&mCa)vS2yAhlV)1rR8sP_7#`qX{V!4qV@k)sDqb3~VnfWiXtVL9ny6B`TR+)o=t+Q_-wyFDRz6d~y}GF+`uIlRgaAmMf?tg<0hmctbX+0qGtM&*go;'
    '+Qwxr+ux9+UdzV|uIJE9gu=lhtOOuaJa7=`pIo^TS+!slC>L1ulJ3rpuMCG^d?Zm!M2P?uPdsk-Ra$$dL$oygo$WB$1loq7XRE!duY3YUa<7mu4w)@0n3($p'
    't^sH_3M7QSn?uEfN*CJVxLWt)4s94;fZh&HU&j9L3xIA>g*8<CWklicMEvKp?=>!sm((lEiPiUQ6$#8!MyUz$h{B>a`_!#uk%>#grNU4<kk_?ukBeb5<yYU&'
    '@X#yqDVZk-lEkdG;!&=?%^!PsxOc>@=f3&9Y<tp(-?dYX4>TWLDthy%S|Uz4J~UPC!03W{MH51Mot&0v5(v*viAQHN`vZH`>A#lS{O*8qOd*H<$kxV^Uwjf('
    'H-MiX$A{SZ6O8eEZR-y!r7f^12Y4Uzpi2RPfWThpYX9Te;A%v%yTdr{*2HG=nwmzypab=>;=ZmYl}j!K>XW2jy!>=BPMyoJs!L-&)|}|BVY&--$QBt}=5Q$7'
    'P9{F^274*F>eDX~b<R}FT^+JuXZ0?{=_X~{D*RP@2@py+2!=?^N{&}#jG0-Ja36qTWde7B)D*mqye-vYsRd|Lf8>jfzCk9(Ju-A_B`=W_pnZ_mgv=r<eU{X#'
    'WGme~Cqa9Y6gyo6(&?na5A3GoH<s}(ISD3Y!&=fXV!!^WU*b5GUoWc*D?w|9yeZ~^v(_8!{ym8~fQ5-r&z;{3SoAUU!NF=do68sgq<`7+@K%ldN$@B|U#*?M'
    'XC^^&VtB-(3Vvx(FJ~b0{cJG9BKR)@i$sfd!k!rAP*|#m&T%Y6q*D$yi^bFyD#+com4c;$Eugf$ze6;<uJUl_i>@s(n@FeLNEr(VQG=~6`$Ms@1(<djgcXEQ'
    'q$gB^H{lkgGCO|A!TY&v19~tefF>6*MXi=1Qg*<QBt}^WlY=3cc7MMoJ4W222Cx5g+{VKv=Rfl;dKk6<9Uwviqs?L8QM9<fRF?o@qP|A1HQP&Nt4By;7VS6r'
    '?-gf@jmLluhM-og6zt$XQ&pVT5tf~<h3P(6QKli1?`3Dbgye0oTTmtikq$1;jk6izN#M#c*>F)ICL_B@92ID}f@%7O>YrXYp}`QnF^$RMbJ58PhpsddvE6=G'
    'u)}-Q^jKBgWQu&&ncM%N8uk}Cq@wI+)R6iGn%MYunxy4TyN-FDjq0gx&My76LQLiNvn8}Pna{{8^mQc9WNg|ZeJpVmQ-~>L!`l){34Lp1s&mA8mFn--cED(~'
    'XSJy;PciYTzA=s^N13t`bYSuv?Kn1Lr5_Dl8WwoOXb~T}XIdf_k@2^cseRzkR<~S9LYd8UD|qzsXgB=-RJg!p5~u8dqm7O{$jWYxqG_#I%K5iI30{F(QSfMW'
    'VkV;^q=~V5cen=Ts^X3?lFidFUu#^XzyiKPs%VWQU@o3l;fPtM_h8d-n#3U^G-Xh!aqVV9kJ?%fXeS*MddNu=&z25a*h$KpS?D5QD?yV)a#H3|I7#1nnD#WQ'
    '2jfJr^tpv#Q0Hv4rYjtf<6Rb$hk}N)R#k9e(;(_)-&i~@fdGmRgYabWS63p5^S=~q4?+EQM0#nF*eXp>UnAjelfL0Of2UgD4N7JiC<c?<gX1cC^A<$gg%>rp'
    'KYd&zugmMLbdGDHPjl)ZNLC{OUhe>46vit*j;GBL@>)63;caY_#S!sYXsr8xPuW+cz&%XO;mst&$a6;{oN}zeY`&ajnGY@d@4N2km^llbFyMTAlbKm=olY;_'
    '3QS`6$Qt$2>U49`q<;joSTmVX&=~h->S}hdyvIZGr}SE#=8%9+aMHc=_`hhb-gT%)1hkPy)~rM>Mg#k{CL+<bbn2POt4I$<ar)$R59n#9(1<+UGx~NsMgm}D'
    '8XmdKdr^NnsicW{e!DB`Fn8p$+GN(@=}q&~^Skp1uepvT7t;FvkWqqonRLPhc#6l5vf6pOc7!k6UJvAiw)A#o<Wd@D>?Bc8<GiR8`+h`CHeUjcXDtF)!-#ts'
    '`&~MVWKLZ0EN3-N_agn505i#e?f5IT9!R(9qORgWU7n@Q<UKxSmHVg8y`>4O`?&$g{dMEC5%bjYpW?%|DC^!LQCVZrF5RO=vKRI7-J%Z!;1}QEA_M#R-_PYo'
    'EV*LF;BWQ9<+z)ke+bgaCrTy^riy+IELKyCU7Q-^{~dM5)aBI#nWCM-v&fcJi@NsTl=2J+-I&}00Q?H6)s>tL+a*%~mC-yPQFpIr5(}o=<C#KJQn-J7?pV_9'
    '>Fs1(Cs)Dwvs4vW`_4Nm^pMEAmVL{MtP#C^@5OoIE0m*h;<F=f<a;(PRiw+?!AwR*N(Cgv%8S6r(tkY~syiL4T1+mTYXoG>dlbG(+7ZDjf=dZxA~Oo+Y=Oxs'
    'C-=M`{P#WNa_>7rNIrO7XM<mIn?PZyB@ao!4WG&F$NWZGP2?x@XqQ}Hp)F(nZlmt@kBV}3t8&u$9{4+xN#S|=x(koSVvH~ftK4+J?gr{2$(CkG<f-U7b|;ZB'
    'c#;yfZ#J3~(wUg;fz!d)PD2{xL45-{zQd{kCZ~Ifu(O1I_`ZH8=&@9eAYB#tVpVD;xs|<&z|sd$vOxvf$Bb5ES!L-HL+uMK+{8eO^|c*!8z;$dcOPJg5z1y|'
    'G=Ono+ts3_+6pX9jpLEu5enXjOV{5nX<{jh)C7`o6G1xlP=RHJ3F!*dV5i8;SDd^>oCscj422zo)abI`kGmDuvK0Ws_bl+uGhP1-b5Jv1L2xDjaN^30`ZQ-C'
    'hA-DF>rwR3dbCL@)}I>R8;uA2v=1}*K&7F!QZnMPIp8PQ)<#Evr4a!j+@J)}+}M7NGn1$gQ`U^+#6l1PF1iSx(kQLzm0HyuVKtk)h2Fb*H6V6qMiLPLvSN$9'
    'nCV<b%!xK_NP?R(<?imwQoAQC>g^u5rsw)&id5%ea=T+0TP-@M(quZp&Mz8LEU}9j6lOB2E^Z)|IIad!F4ocn$UWfai-P`T=t2xPFNwo*W6c3s);bh$B`bXb'
    'UAzu~Z^BADqx*Ush3>-}54mLMi*e5qxQ(S9z~u@J@DA4xAzGENyQUzuLV|6LpInqB*>;dw(LH?S-6j~+60^%-umBk*SXU*XndM2cewn$na9|8@vZSQ6CFa~n'
    'ZYABIP{=?X!J;_9KF1kN)95DT91c~W-~(zDYh`t#F}5aqy8N<l&?4yk3wLS*v(*xefxgC7<%I2>XaC$4B7LcR?=d^=Ex5(Y8+tqDN}ELFoLnI9GBY=(sBexZ'
    '`K**Yp^?{4K%Fp%1#oGAqJCuK)pnR$OWEsZd>7#GoESotbIV{jnmi2Ln82nP6xF4)w{!~1*bPp*D80hm$zQ$tu$`da^X{aocPb`MnH5p;xu-=mSp1-e&1YuQ'
    '3lK{NrRaFWVVxg;;2<vY)K{P?ly(0-sX1VRNa{=OYd-9^gm>eg^OIx^%`NI^Z6mEBgE_W!5jnJU<rY)|w_{bfx3py^4a;HHGa!yk6*9swT|o%ms=63bHX?$3'
    '!^nU~KqV~U&;!oA3Rm3k*P&D{m{J}NMA-V_{{{6M<ICr~SrmalQ|mcxWHoJ5%)bO&J1x&F49m53rTPu-x0C|)>_4M{C*+qJe<xxEj%WPt@pS=4k}Nt1UAN`D'
    'Z=4RnqsG7eToxfrzM_A#RsGOy%HAcfFlKH0=FIA9pM0!_J2j<p>&By<hI@QZO17G|ETCg%UWl22EnS;sSO!cSo%2x)9>JC`5&7+mzD%HQH!{jC>G&B7vZUC}'
    '6z}|kd`V&P1uwqxr!Y2bzzWOaV^!Swhg!oOg}0nTCuW_m&?MK@f?_R}h0tQCt4GUsHa*k-OwFS9y&08iCnlv><dcY=ZvIFb!su-G+g;m6M)e!{=lR1Y`nDWL'
    'I+F|08h>RfCYB!&Rc=CMaE9yoJo|W)Dr3nZZs=(hUcnLyhdk_ruja@1&QkOMGv^ZvN4@B0^!E`&e<=<eob?Qe2La!PLZVaL!UPJjGq`b6skHF6B^|-{=GAj8'
    'FFtTusFM7v_awg~wXf0<)1b@{OV8I|_gNC49=fcF5|KSMlEXgtbTg4St^9{<PlVa!d+*u(_M94!xbAL@%vOwZ{gN1oSxYk>FphL#Hy4&J<#PZ+FHRF!aGjO2'
    '|54*&=D4j+t-7xiRC}${TGoE?h2(pYwdug7ZCaCtK_&_@M!4d@k1igF=3}w62eBQVG09!DMg%ecn@4$>UVd2D%-Hq{>YfN+R!eoOR8z03`OVkU|APInimr^o'
    'xh;jYRbVD~gNZpf@So7iZoO4HJGAm48`W7bnA>O0VkuHc1pf~fi-YzitvEb9#%=LySTVU<Vly5*@=31a#n@Shu(*fM(ffxgVtYa6g3L2V^(@X|U+%-gXe8t*'
    'm0*eT!V37YmDs?6`$&97_qJLsY%XQ~cE<03THP2%H;oMo`<4;YRkJTVdILqqj!KmrRsO;-Cp!Zbm{|_vcJ>HUOO;La_YCY;k*4oAbd5xXn7@fDsO;n<<Gm4%'
    'vk)|8#SM!f?BD_Sf%<JRuH0<TyMf(SRO@ku!^}f2L8}yMU$*K|m5tH1V>clUAs6|-+(p4O9>Jtsd(VPaa}%Fj$7|*p)C#xBfS1~l1Hy9!3Vhi(57d9*yO;uv'
    '$#MlLvfdjS{{u(n7dMZ@43F2p`bdnMNho&eUrEyrNF3IGl1VlrLMvZ;?7-Z|pwI84CPiauFa78V>k7?;i-Xn=aK}tFVB4%>KD&!Jqirs+l1f1g5JZtNDJnKt'
    '8;+QkPArcrxuQi}1E$|VPZyi%dSlUvAL&@!{wObMU8J*yqak#@)U&p8v@}!1WThZ6r?dPl6l`M34&q1-hOlfGOkq4b#x-)Comn%DvE02bPgXlipzLwqw_Qh+'
    '0bTbi>7RvU=jUDcQVm^Co`{fCPdVIDI><-j)PL&7Jf@6Rm7AeU6O}y)H2jrq5ShMAc!-N)z77%COV22~AzDvx@UHzj*nn>}AP6zPSjdpnbL6N9j2^%zy{Zr+'
    'Yl@t!F=uNSQLU!M4N`qD$d{h*aqI-yAZUabYBIn={%IfCyr}`garCWvZ)~C|S^gFvq>(%2*R_`W!8kEr-zy7CIv!QavB_|lmLg?(*cj=*Q0WLXxkQWQ)KFu$'
    'n_Q)S{!WtjNuc&y=U36W#HqX8BWI}v_)Ra~2?i;8@-OEYu?$yYMAN0-U~}ai*|XR$DwsDacJnioo|Bcn<%LZ=UQs9`mN=MEwQW+qE!E@~Ts6Z<jh~NkpXK9D'
    '@jLRoNzt$UE<K5da~r#Z(7!n!Vjvq|I706~E6vHl&!FP%VbiArv-oaPyLaLgyK;0w7&>=vEwkv1GfaB&SNTS1xbYO=&|_5eRzWi|Bg?@JCGwJwsO+X|4cd|9'
    'XIu#Qc(sT`kc^k(3wa(y8$7F<Im<31Ko6W?(m3b9W)FR;8cN*3JzSbi9pnf0ShkKc<cfR)N1lIH3ZR>U<f9pbpAjb^#Y7`owBGG4JR*d}6KMPPD?uIiJglRX'
    '%rbDzCVxvaCtL^ifW?D7xqkp7B#~`5;^p0M<;>yIP45YsOJvs$GwYQ4=SHa7Mb@vCvI4#o4bSy5dhw0&GRKI&o?;XjL;hY@KbCbwgsvGE%U1ye_(W`Bx53zE'
    '7VQsS;Z#W^c`jue9&V!sY)9cmS8GCq485J!<`Z^hNO%4E7SWSdvJ2`@a)aO*2E0ACk_IfFdE6shC&34I|H$7ICUty6?-|kLt`W5{ef-m5$Pb2DVKTe029A3%'
    'k|TM!w+x)khp|ieKv~SYzwAMV{&WH><SV13(?066Dgl~C(e~25+Q1`?cDUyx59C)px`-3fYesbm95H+Mb`x4bqT%cYA@%{c^s+A+ZO@0mANU=ha4ZQc19Q5w'
    'jXPMuNZh4kA!T&Gwm6*XDEp-1)$O-2jHvi}wjvMT=WhT^VLxdic-<A0wSn5n;d1e>7p>JTvAreS=-VrZ1s~hJK%1qK&3}nSydk-JQ@0hVx6o{>dRJ2g+)&jf'
    'X%}YPUg2I6I2AU1(7T$g5>S#U3+;~Pqp-f;o(@R?khsyOr>E?2gvff{3MvZfvRg*kICPMB$cB(~<5An8YIo=1mlkm}5g?uotJm2O7)UG}g}2t<i>Lv)kQeKm'
    'y|C7#XpDD&6BbyzUx$<fX@pL^sO9KP4r|^sFTIeVDi^5`<skrMp{J+jF;q?${lKH((bi^hXa53?uvxlrUZNzxJ8+0|ejti9VN+eJ^CZXicAj<=#|sRvZaa$1'
    'AjNn)r%#bWhG3-3QoDumgZ5z9($bQ<Qjt0+1|3+y=eBP&_fFV0c-k`7E=0DkWxF<^%NZaTDrHiW)Z=NvjO@H1l9XUR@6WaPvdGZBw0EWjs^aPz9;H_rXRaiZ'
    'uVcRzZW&)*ZkjNBsVH=`MbCgW0$DRk%Gmd%n2X7fTHE42E=~=FKOarIFk}#aan9Wl&jP@ON2FiQ;otd*g34RE<1-6Y4s~l5lqHy#DBH}d$TDFR>IBDz1rh79'
    'n+?kPJtTH#HZMZpt-GJD?Y*yVAcT_xe%k575^SB>6)i?0@U-Ui4NDwzZiIK<D%kZ7q^j4p-ry}#h`y$+h(cOIzTRz2QJ)A}dW2LKV&Vg$FUs|;RdtR-a>bY6'
    '_Tu=cIDfEVhVm11@4+-_2QT4_$KB)FJQ;bmy9UxCU33yCO3;GN@hDmA9r1{IdIcx5a1wB}Bg&J!Es;F;Y;l^`JWfXv?HNns^XRU<88Ojw7p+WwQjSms2<(1a'
    '(Z2Q-&2e+SRHceXd{uhKwn|{go<d=6vn<8V4+e!@-G5+2kbD_ebU^&tkJOZnV?*us9JO|FL?&gI-mM5w&dtl%SSToWHtD<}|4Ge)#4rr)49AO%*5HlgV*5?W'
    'q2s9>bGVHLgO0+aW|)ENBeiR`Cv<a?<|SNkLFZ*hii}>K%)*pztNETZ_f7Iv`e9QG>Bgi<bt}9&qf1Ttgendm+N4^If;)i#vu}2S-W4Bj>oDC;cpw6TUrCbG'
    '4VS`^U%a|L6Zq3#T`9#axE##R!q1*vfp(}jGm$`xjkbjz0Z2^cxM=y~OghsCa+ZhX0O|PuhUSwY_xWI1i?sXnUWZqF*3affe0nf(SYn-gV#9ruBwQlrV!PQ6'
    'f`~r9$vvpme(wrdY#4KRu$+rN11A<}OR-x*yf2XS1t)I*TXhpzoZS#mpd~dcI9XmBvIz!i$t-%X<Y=R*ocefCPD7*lU<p*9^Sdat+5msDW9Ypz0OHru4uA?G'
    '^i0K!pLxyVyDFiUsCFzbaoE`4K=OsBjuRb3=^Pls;l$s`95OPNon<I8DRXQsm&Htmy^&lJ%dOA6Gv=dlNd;hj8OzK@Txoi%e3^rzR_LDKbbSCAB_46`6Oero'
    '+K!pk((N*+b*|#`Q!hQ%u$Bt=sAbofI@y1dzF98T33`a&W`%#{3-;<S4Ttkd8nh0!DC?9h#$g@k1P^ylU>9H6zt~pGQAYIn!gVICGl;QloGBZ}KDL++P;78j'
    'SzuQuqw$^g*dId%W0>lr)?dhxmPYjyy8{O*YR0VS^yJE53A99Uhm^Mdzu9*J!kz7o*c0W{JMkWrmriphJow$0{v3}}>I}OfCc_N}fW}#aU1?9dl8yc}Hl-n`'
    'EI|AwDKgetI5Pk-S}}OKfKr>n-WP>40#AsH@)Ng%D;?OHuV+6lzkok5UW2G+;8s45i>$tO;rWPP0Fzq_HckSUhLQh0S76lui12MGsA6dWB!aggRiq{xcM^mP'
    'NrLYD7G^dT`UdLWDA@+4o_0v`mQNh(Taqg8o$S3_(B{ghBc;BMQ6pko3FOu<Sy{nli2|&zVP!I=LSxNUhY)WchJGy?3d%i`f}ieZsKre{L1MbB79RJ0+LZpK'
    'T!ADqOa<H@MF~xEmX7*9tHxfn_|T`s5;6f~uqR|yxX1I}pkJzKKV6K}cIFxtzo?)LvQo)ro2cK+7LfHpM-o3;Hn|TxL%p6MN}J}B`zAc#pQve@=omo5xL`Kj'
    '>+<JZBPCjI=$p%14YOLQ41uq-6q`cSGOunpDQgDsI#4BgO&O^7qMPZ*;pLQ5TE2QD)XE0As7mnzzz2Ff%$3j-T97X(&%*^EG$P~ZbGO&!i8@Kl$V<?744xKA'
    'UhFq)MOR92W`b#;C=%L`{t8&$>V>rbai7VTvAzSVArXA8LNfIWI4OxDSJbO$`yX*y!}X_{s^sxb(WooE9zB(GffT^x?=2tCUDAi;M2QACoZBihpk%bQUG6hB'
    '5)YRHu24WzMPP^lrNMK!C7wBz3W-axPw6pXq11P!3Lae-kfuI&4GNYpjgfPf$r~P7*Vo*8i+@d+zu>#(0^#Hs`V>&_{%EGE9&`1BCU$Xy-DvYxep9>EsKi<*'
    'LZ8-~QAwci5^WDV83zzeXyjx^Dp<BL@8N`gXX*=V>oAjJ0iMAaHkr(6*=^vglsU<$uw65T4ukc@^T1*gs0|DN0&aA=_6q~an+p9DK1!psdabNZ2q#fbOxee-'
    ';z#U6qY`l1@zm1yLXCCQa5NU5hWZZ$j;s6t`xFYn@P%Z0jo>+KG#lg_Kak*;lUnl-F0-B}>l5G!;?3J~XR5J8X!1a|dq9R?61b%k$h;+q!`U_QRKCufWZfKt'
    'dWUxyk;JOFlE2fL@K3*to|;6v1r~jefnN<;c43_Q6zam-XRK(3^A{CzzAa=v@`fE)9*^DgL<#6j2JXRsOJBD=Var^DhxymxS~8Ll$PabJJ!JLgCrKv!-qc?G'
    'h0)=v^S;JKxXEwZy%a8&eJNOR@Lff@p{QF%CN~h;wJ~chiO%Ub;~PI&4Ob_RcoT3|6v~&C+m2j>SGcxoo1Mt3SEAxT$ff}z69A>_m>M0rd_1GiW2jVrRau@2'
    'pvuon`~!No=pwt?0}DC*8KUHmpvdz{kVANlMe*25ltUr190zBztgk#XS6df^St;NeyeT3-(Ac4JJ{PP7^nDfHcBUR+tuN;!e2+dEy5`LcDAI13YrFeljnE^5'
    'R<R#$p%KS!B-=tqr+^Bb(}bII9qs);Ph}3JZ~HIwul=|q2>z_%YrE3wNux%(hsF!?vt!0=!8}nS4dn6cTr|e9^S8tyLOl`X+$8OCaY@5fE1vDD^z8U?2BUD;'
    'yA%PMF>+1Lv=7C)Rb|Ab9Qdn)y(bQcLgng;dU0S;!e`#UD{><8hBT5pmrhI2LB|VS^IBLL*pm%vR*H6HLV>aQtS|KK@V}aMuC4&8)}H>9Rc}8D>5$`+Fz8Oi'
    'C=BAtKvUt-$~HxgO&RKxD+MuONztOcn<LAYEZ8M5YAt^ub6R^gG08jq)gGR7rt|-j=Yyg3H9HzD-6`D+C43FeMH4`H$zqjCoK2aB|I}{HE~7+OIqz$6i59M0'
    'lsV85|7cfz%v2i;JXlXel5ISMGDgmT+%Lm2D10=3&?5enHBVCNbE)X_kXmL{%hf$mT1!*Kc^Qx?%S%58*Jh$hTAkQH*EJ+dzWg6p%sX6!4X9E-#?yTyBd<Sm'
    'js?lK7byhU7|0L3P)SF-q=`{#_tsZnE8SIpuP17h-dTzmCn-uk@1m%BH1e6Fk0G540ArASY5n&FCJQj|oX}WwPoLR`Phvm)2|YjsCqy%0{m{&d17{A~G2i9V'
    'Aa>Q5?H^Umb~q*J&Mo{*znVpM5$@IB|NHrNw#)Hxj#!K^D85&ix$=vx{ML}@YPR^MI8k0x&YY0AvnnRvG{sVJ<W@E3i2{#bKes*kc^q%nL7M7MbUpG$ysOs|'
    'mUg#X&O70%)k@b-&W3J)qJG0ZJdP?>CjN@1RktmpyIPN#G0o0<9Edx-PdYp6jFg|fWJ;)i$0(?q`2xzA67ON1O6RczPxAfg6N%CSRG0NBjq7L6;lUGMdMqDF'
    'iM74VD_hFu)1+x#ixga5X!^{|%VbtE7>jSyU<ekQhKZ-+KwtK0f2D-q4xH`%|96x8r(y!6$^f1h$0VD>24Rhyc8iHUe;Kl2jisDMPnND4>DS6C-_I~-w^AHQ'
    'o+b%TDY-%^OJ1ug$;9VXsm%%tL{dYDKH{<C0HL<_2?Di%@I2sRi{?sK0V<lCTPGJt(8D*s{&isULK7^^54a=Et2h1pUw9bL8X7gy%8dFXIVgi|Gv`y#P;g5`'
    'b5#Q&B0kOg%KuIrv{u1v$@kEn0d`KY0c2kbCI7|Gc*9t$jZT%tTIDWyuDcBM(wtExEwDsqsX%tLbPIo_`~EP52v*{e%(hFbw5^??r};8D6Zo$&boD`fY7YAO'
    '$CVLT<tTT84kx!P9D%i{c*#XxwgZ(>QmgmqR1EZ_{X5>YX+edX2dnxZK`$_!QT!-PLOe;fEZ^#s&@pg##v=XxW*kDtloVPIOi3Fiw)MUaQ{UShYBPQErVqyD'
    'Q+PpVw;>slk(F#=FtB2HB9JCvVS|zeQw2YS-`*ks7{?yg^da!X9KgXKdL~yf$GiIOdsh*pX-udA>|ozW6nLB(5(w8g5;ZzaD<^Xs)mx1ySs8GoX)u12VUk)I'
    'L_C@fTqr60Iu{<{aoXcD_Hg3Qg742`x^_~LMdxOk>(|>9CuVY(ZRntoD<-NKx7#e+2|l?~%BqQDM$#(;&+-HMc*3cddg4b)tqjyd>GJZF-lz2AERJUgZ_V7D'
    'E_v<^=OJKv=^Wl5wIBP-=AWeZXks5fVhyo}Ga5VRm2IS#^feq~vPeQ<n5Y~}B7;5!*BrV&WUcu3xG|1^+5_Tx22X#0yR7>0=ZG8;*aR7NTM);=7>J@J%n#zO'
    '#>qiAu0FtWzBjzl_gi2TOh6CoYsFT4ge?7=v`s<NFJ`OV&9`4A?~#HOR=#8VORE%D8sEQeI7iW@!OBm(GlVMT=f}lH%G5ny0qM*+p~#C0GL*pI{_uLBDi=Q`'
    'k~Ln9_DuDwYvTXIE$rlZDyAQ$<-)SWKV34dh6}`I@!|sf`Bc8hWYHKpR_mi0oI_+`f|#}@8+5B>r%A$wqtub)8gyXrx7uo9#piVNagXorijMMJ)Ts$y^Ake='
    'r}iRkLsL`Sc+v3C9kddJw96l-;<ZuyD(hWH5MaE_qj#3pu{(aMC!JRu9a&03jH;%<^ApMB2jgoZ9N9lLDgOXO!+524(f7Gw+-icT3;Wb20l(9bRw_-~nf9hR'
    'NbwjfSgVg)`bY=DBc+@YO5q_{CU19c_-&5x<KQ0Ej!F_UE}la1gKtzfBg$S4fc?gu3noieNj&E*h!K6!6^YAX+{?Rxn}}Ic*D+D&%b!bj{+rO4-xh)MZ0NEh'
    '%{WOT8g!8V<xY1?$V@J?sLO)1fpII`gQU%%A^;KB*E4)h$=_MSIitVroIKAG?=hf{(<bV3WC~x6yVjaw(;&ISBk!Hx1hby3Fk58jzZyz2-Frtti<+2B+?pq%'
    '+vfkk8bX<R8i%K4!PXss#T9Tx{}f+8hNh!Kf|#2cC@JR!YliZo%2F2@T@wrA9^{A)RZUPaX#RMr0II4Z%04Wp6{wdJ<>f~-{446w=vM7!io4~#Y&7~LN?hjf'
    'MsahJH?ye)!lg};12Sh;BQQ)xtpfAeeu2hYP0y4B2^5&C!k_@exQPXlnuxZ!Bj*shuaIhnTz#}oVn{U{<PpN+!A>8}q2x9Kjsg@NN(jytGN7`qqUd<rKDDs$'
    'y0a7yRzr_4pfIH2Gfb6=#32Y1;9GmtZnoRu*((^s8O_`vTZtTjC&|DgLjx{dr8PTm*BQt<$}6O2gLHMsybp<<4)QHyDIG3<IRd~8P|+u=o&)n{XBR4lC1%&O'
    'V%Dqz(LC<{GLVutKBXo~MRp(P@P&TDAK##mUx2-s&`Dv;yGv>Q#Vgrsg73<G9A5+&3HMOi1;uY03U<U`Dh0-Ad(uu)G-r*59NXU1?sVoOQ#cew+8S1Z_VAQf'
    'OLeS;VnTwwU-++&8R{H=`%v_@k+{|4S!~VBkeJXaR%qg)8OWEb;{IDflru!DL2l}oeDBt3^B)2;2!HMlMc&1RTHA4t(Nd}jZ_}s-Q-I?N+KHur4$ZHkBZm)J'
    ')n{r#{H0G}SQA+xd6RtbnB_&+v-vi=?(O&MClLm>TVvO3;#{JU{Rr)%F6v1CwX77$pQ9(l#z@2pfklhS1uDMr9=QNBaK48Urf~y{Qc>i#y-1x8A4#;YuD;{8'
    'gDTJd?myFrE0pBqh1Cgf^5N0LME<-!6`wvltaI&~@Vu*T)M0wW`<%l|67&f*FtWa7qb|*)Ib7^lu#Ye}#Es;0$<naV4(bHrX+4+q|3Xa;C9Cac&!GHPZottk'
    '<#-PhU0Xm$l^fEK#Fd}zoCYz*zEHGR%4>oj{O-T5eS5AjZEB1pkL0{D+TSHZaig?u;Ie&k5ayvzF5qQlV2!*&5`tRMFk)PwQ@uhoD5v=y<1D&^-Xa4<H)0G;'
    '(eruN#)xjtS)K@44eY~furfNP{UF6t<tLYij7=zOVM{3B?-L?i$vM6_t|%IRt&#5M4>po;K*%xJM^~4DH*nDkZUR2|rI*Z?HSu&WN-<tFF;XD=JW<|d_{@zq'
    '^2In~``VH*vBKOweQW)9t7efa5*WMe0=J%Ce@w4+Ad6Tix{`8xRdB22fVuv-^;!E}sLDwgXIn+6xp;?^;i=}&i(DfU16~m6j(Dko{q>6#ldHV@7=Y3uL5{mV'
    '4}`yKA8u&A*KU(}vJnXVJked1=rFUv(YF^s@TrXrjfUonIX39kOr9(XSNAT!FAoIJc_A9te8hckixgHk<~&+qjVEtwGT6Br=E5$ef>#r1K;ddiQ%JdK64{=v'
    'mf2%r?$kX_5=~S~fwVl-vd1pNRhSMEQ%<m556xkdYMkgiwWp6F{F5L{D@onbva>NAN`ks@dt`?9gl5YVq5Z^Mp$ChjbdU!>Kq9@>C7aTg%*DY*RW%l8Vq=jH'
    'O_jPK4%d!?_LG?fJ0a@-s%+U(9JRTf3lt(xN17Y3q81A@q%FhWGQ58D#G*-imPGCwU&j-4gHQa5<6X?5>LJNv0P^LsWfrN<C^u>biPG5w3llwh1Q`xygy~W_'
    '?~@;YQupS81?LGgbL-efA%oiODD!aUSZ|lCTf&Hr6S58*_L0c5RQiMYHq$eG45yDiR@)~W9_;zd^mBa3T4;b_V(-ZwM6;7M=KfD}H57hMrVb2fg?ezco__h&'
    '?ycn^Osr&*1Y5?NhtC8KYg|U#la8~1k`J4kOkKjNy8;ppf)YC}bxw0A!d=Pdy#N7Mm&SK(;v~Xo*dVQYcI>-(PP);$Z&W#lzGaL+dJ?i+B-sKZhzDMA&5!K9'
    '(WpLNM$*)T<&E1&^?GKtW*q>{)oDVR-=k26LjoDgBSb)$%SJnxJS;o_Zq}1$2g0?UP+p>WFH;gugDpjSne7~N=)Wr*Xi)C>41)J}(?OA`ud@RyIIivQM9cUG'
    'wKK0>SU@%-C1YXqp^?*^R?8c@P(vM_Y!17VTH$!BzUsD|T5q-npe1E@j)%w`F_gEcuIG4hdt+gEG_DO_p#w}Q+6f;kN6#Ea4TzDMHXUt#9Jn?Irw(-OZCfdN'
    'B5i(*>cPkEOKklsXn(WteeLac@*WS6gK<kH$C4Cfu=}X>v`mp&(!dfztHHN9aldkNUW6)o$3$)+i&_y+ArLO2RWsSxx}R$dP^u0MKF(PoXZOI9@-xUq_PdPe'
    ';wP(KHB0%Gs1?X$RV@A)s6o3bMp7#>!qOeeoILz%OKAQRxQ-nE)!usv1s-|Y;FnWDBla_G7U%VO8aEf{NR61%ryUI4zbe5)<g%XUvA1|FN`Z`NsvIAV00y+3'
    '9E&f6DW62sbGar&SK{+;setd4b+_a3O^R058rbS()y|S;Sk=W1AZLo{HyG&gpVPwPb-#M2z?}|4+U_;91Md%@z*tkVX*tkD<zQ1AfB8!Z7Bars+|jDcMNE-I'
    '%MJ7Gmvx3NxC+e`4v{@h>67l66gP=kqR>2e*o-3v4!De!W)%0P<Ne#S0no(_7lIe#UtsdJ43i<1a4NL$O`}$(<u%3N!JPFs7yu0`EngiS>H{cd`v=Q*B;j@K'
    'Nfv4e^+TAoIi=`34d$rjdxjyWuTb&lzrs{k=Fjb~3K^`5eyloG%?8ydI?xAW<>|rT5&0z7N@wBrp6WNYB=eII15B|&5cyZFxXN}iOp71vbKC}*zfhn41A|hW'
    'DC7;eZM`gCembw#%2s81-3qw6EfDN4hAv$jbWnx_kJjh}U<zq&Gu%$ft`p_+jU@Vlft}!#Nj&cytA2OiHJajarwa3aMH~0c?jtfA6hWFUI;|+ZIVOR}bZ$67'
    '+h+cUpvjJ+prRI0549CC0b9P~TqWXLRwNbJ%wLvS-{zZn2{DzE5;Q3?vDio9cxYV)`pL}U;<ESJLo7n3$PiC{9Wt{}w@<F(MONgY>*j39vQ07)tYHep3U~{Y'
    'h1%#?_M{wO4hiV;n#UZbu~kY?N*j1wqfQ@9rSI~?JZRp8=V$GI8bu;3t!8O%+c+iOo#5PGHs2E>(MULzym$VT!_y?dnUM4g_Wcp}Jg4z+Jc+r)M;jdDfln|>'
    'Whp;(T@XBxcieM^W+5yZ;nbH2+@PcNvA)B4wd;@_XP#n_voFU5lMU?itLK1_X)wF%LQhJ^136@r0VYp55e;$&#g&LD5D1|R6&yboKQ{D{aj%D`Y*ii!Ae&|e'
    'pS2RK@k_`q@_BsMDcPeKX1fPCuD0$-?UBXPy+liYFp`nYs`crl9bTg=KBG|z;}aSuN03l5KPFpD5wrC3%KYG!);S_l2xdA~7J+J{Y6lF+QWh@ZtC=P#v8ETk'
    'G#qg&2}f;BHDj7<m-d)6Dy}H15qk^ES&<f!Y)}!k_p3@~Cvs3$8a5q?0-Bs!TMPBI6;JTp@V@yhge+*yqc_b4PCTot2B6YkV)N2+RlU=pYt+X4@!y<#Q(3`j'
    '5Od9*KZm`qJRxhRU1j&6-Y^ry&W3|ew=Pp=&CXUDYFb%C+wBJi>SK<q`t+TH^G65UbyV}TdqGZ^htjjnmJwizjHwkx`JW~w@|tJjYL$vY6^w+3fmo#XcS<L<'
    'iqM?%QNtXjRSDb~F*ui~ldd8b7<@T$i+l2xh9^+Ex$dWR*+}gUdmi=WA5QVNE1$_1WAx3OGNX^~&!R$xuF$N6<V-E~G>t=3c*SB;M#*xDECrVIDQ^YRnw-BC'
    'L)H+=9SN5Qr~8=x(qc|ZzUqP+F|!ePlMppmgXVnf)Ut8NvXqO0yN9uXSdy&c>D2_ypIh<8WKwjo8pr!zO4Qq@W1E_tLftfa-Uy_EQjMFw;-*8NhX|zNW!@&d'
    '5$>b|I6xN*z-pebduilPB1o2U)=#4d-tNG{Lm!sIOQ&vv=8c2%QQ&7#N4Nw@d`RhV2TvB)XDBa4u;MMu6jvl!<Lg5aSlA@&6bVBMojcNOYAJSk!GXO5lfYpO'
    'eM3*+!cBt%^ao_N$)1`p8z@)puT|y4M@!!j+!MnsIZo+RbbjG7g>i-U0gdSVGo2Kt)Uru&&+v|r4@&>>DZGY^KVq&EX3xYT!IMF3ek!r&kp3O!{_X9<7x!@W'
    'lX{D<jW)vu$hVEprO~gy>+Ed(LcqrLx>K!?rBixWh0al``*&_}MhS>Uc1-9t!sJhZDj&7&um!uop8By5r9j96;-|B5hrGTc2Ppx0ZJC~1f#qPX>lN2nI`*e7'
    '$TvjI-CWR)`0#mnWK4+aQ?N1oER3D%4e*Bu7j)wB8r}B35Er-AC#(c3R6GHA+NAn~j_Fn*<;<)M8}YYN08a3VlOmx*FekwNOLVW0Sjm>uM(H}OK5jSUi>Ty$'
    'B|*pIS9{we)TVCZm9|^t=+)G+@CYoy<r%wNyetFhP|e{7#{$MY8em%~RTh|*G%uhXaf+NGnX75=n8q=8cu1^R0{qJr=vMCq^#QYy4j?D>qK(f(wyA$`Fi9U5'
    '3cjCK)(rwcQAV~S{Mo_4KKJC&ku~WlDf*kFqwPf6%E*MA*21<=CbUL?0deuEX4H~V%W=}YI4UcCzl+Xhwwenpw@Xz5(5L#PYN*{x!YuqOCzBbN+0$njdGb=b'
    '1U!4>YLK5z-x_tTm73S)?JAQvK{tUJ7w1P)R+?5ZYH}E92l_!hCAw1Ayz1y-b_RlvYNhlj+1RSK^Ukuco{m1Za71Ai^jn*SCVeLAe&&ZN|F;Ol9s01lo_mWW'
    '+hC&5W|z2U&w1m5*ZMq&Y*iFk$tB$P<AF9fw@ic~R?;$VTzP_y$XPE=vJ0K^WW;G(sbc~bwp5i~SPbmx`d$z&<G2k+V;}aKNS>bIae0-}ni^F-ke?-rUdw0A'
    'kK_wkiv)7UhyZUm`4jabrDR0r0rLO6uZDYE(%?9agt+b=EckITvG|sxje&*Xl06&Q`vG3@ddg5=jQWhR_LrBgHM0Wl$Z!{#p!luem2UMzM#_U*h?e^{umup3'
    'YgD;PG=uy<Kj2m0m%Aq2v#yse?9GAI68ypg=7l(%Oy_G~JR&393;YMyit4T|!N@4A@ME2js+rGQ%RzgkL;x)0{7Wj-5G6Gq&q-Sge<t*}#v<1E;Vo3+7wnwD'
    'ekB9u!UfVZ60j(L$M2sh1qPU#K?Dc??!y@U&lKeW)K$tmE8@uKe`byM1S+?aVIfJpW~dsLM|09=9aXperZg&-%fmtIMClpn*?o#L+p6Y9{WcpYFfqD2S(BrM'
    'TKpA7H;jkSjm2%%WT`b~$C4ILJ0J_<YzWIx(BEXqA<k>(;Zq&VT6o!z5ypCQk`zedHZf-y78a9o?F>Rd<QJRqZA0|z(QkDeZ4B1P+yjd%y5JJGGNp=1-?tVH'
    '#VaM0Xro=o9JvcUE|yfg=rt46Of+cQIn1HVo0|wm?J&+D$^B8?yxSwO5x!T9`MPiKgLRXSBDuMDO@?ZEzAxT8mA;Vk@wF*K{MmKF_Tn49etzY$hH+tPx<}{J'
    'nZqca7(|gBjj_$1J-@CKTNsiA|Ea-at<?ALinNcQVFfe|ksC|znx|;u`o?R8$A2gi(>~=@wfUN|8Tlp96X+i&JjU3KQ<bMZnq!v3XN6j2_XV7Mkk$9i7uoih'
    '=lH>HJ|0AXOVB2R9Ls?vwk}OaULn$*KQ`>VsD>!zeM<(IO{vwc7t>zz=^i};qYdqWR;}v;fC9cr#h^#`lcQLMhT2lx!j#0VWSRX%b<tx}(&W9*!*~j&q74lN'
    '(CqTOx^!!P+1cPJ1uw_eGTByjqc}x@(pLa*4Z6`sbGs_<5EU>(r@E;UO4D99-DH(?o)ZP1-<yG4P!k-(+R_-tzm*KTurf+a^e9;{+gPZL&LE8uO+xrr8Gsq2'
    'yoY&DuEX&HxcM&Wgec@DXHHnYuRIV)Cisf{Uo*)vKhCrOS17z*B8Kj%uq_%f!d&@=k_Nh;?dqsDj37M2VmgvKI0>Qfp~!CEsu`DSXJN*8nz(|asqw9!330;F'
    'SM#bPsD4!K{fHi&72rL^<P4hQ$KNt;DQnP7WY(82fi3KGtZsx$xF7*O4^0k2;(^0M9Pf4?00Y-X4Mm<)7j}|Nl}L2IJ0LJuF#eTYj*uK$$ZeONb`Rd?_4_0R'
    'WyQ_+5b$>E-C7?0JPcW7!UB$!5I}aJU&aaE7jV+$OSOHj5)42i{tNpeX>k%omM`>|szU`QosdZ}s1;gEnbb8IkH5G16X+(~TA8QspgBM_+0KRCRAkQe7Gc~u'
    '$lYsS<p0tdVdX@|l3-Ngh#oL#AWAH>?}Ci_dl1cBBHxTwi?iPGoVaDn%}w568TPdS&Sw4ZtxiL;ql2n50(%}8Av%R`8lH6NcZifGp0K!?d+KXsJv8nS7S*Lf'
    'oy41=m^}sKn8s-Qq|-qyKuDoauKiZ3Np}?atyAdE@Tdep;4B^lHipqaY|N1D@ClYO!SJl)%J1Cf>ov$zuYxb=YcmDY-szMK8jFEgtm>Y+nL-p6OlTvg$6>Oy'
    'sshP_I;du_Ht=E-^bp5VEg-%-T*~9v=QZ^`DDKI{!`74TVB5S<!>$jzS@eXg0n~oEyQeBT*OwJ{NuTWPYpts8^BJFSRie<sA5!S~W<Vr=>flCBYeI-U(<m7p'
    'n?7gD%YD4jWB~&yK)0%1KXn<$yMT#oV);W{yly>>SZwa8O5rd*OgMno&ix;Inu7Bh>AF5x>|;?xDT;mf<<>QLl$Mq}YI)zsn9tnCG15Yx9^V%U1v)q11sWQW'
    'IsYMP<eXl>0P&i1sam?t+F{eC*sX`vyaX>+t45X6Oz{$R*b8zCuD9x(ls)TULU?Gu1D5WFK*uyhj7Zi=<)H{V?d@{50w%0@(AE^=5NoD&M{dq7njyCcm`+oY'
    '3<db0+oq_^{eT}nj`rzg!iNvIsOxeU6V(7{x;drr=idiaNTg}1%Sd6iHso2iHLn&LIayQ!m#70y-XQpgD^5s^Fo2sS0DHhZf|QBq*0o5J2>wWcW9%%hyp6wW'
    'j1)E5gT3E%d>5pXXT(d7V>kV;9+gv`6_I@^$$Y)-FW5wfNRc=a4powVS>!A30ozcMT28VK>uz>w5}!b*gUF~XWZBq8G($Gw)M_EWwMuk808Wg@6GkL;)chqH'
    'WUU;mUS%92f+sQd+18y`a0B&DJ(^7}ySxm7vUfsa9)IK$Fy}30+?H`fQ3gI1ps_p#$6s#6#*Y~Yh6Q&!YUEIcl8$4TM`?L1ys+67FQ;upIcHhb2gQ6)jURsV'
    'HI<tN>vKesXw4e3k5g?>L54!5gxE>y)G`4PN2FUL&F$7!^-bYy5V9Zdl*)m6Rs)WbM;xwU;2$HSjpeDw7DbdVl?-=fr)RE2zFhzLzl@B6o#VNu9)U>Ux4SJU'
    '=gOw!bvKqC8`95ca0XsvhiFQvL5zZUgDS(ecX*GP!oos1&7Q~oC7n7j0%IQ&{oMcsJdGO+wWRPW<>n|Y66{K?J2zc#-sLpB;5=0(?THwyN^2WV(1tbC7t71D'
    ')*xy&mFfnKR|=p;>?zBaN~MnuN&fpqHv?)1`6}7pxz(x<9nAy<SZ%GKVG<$IgL#52<4b^Z^#BzUNdECd2tg5p1l8iXk@`hxZ-B4fA3Oj*{)fI^Lj(k2q6llM'
    'LO;D}nliDKFI)khejj}O_6n%!U9!?8@aAsi7u|krza%DG-8ZkNZ5&*YukWF&=Z~BlO7OU5LGAU!)Ghg)k`_Wn#<zPV^p9?t-=R9ijs${;ubq<$mX%;kel5>t'
    '$Xm@+>(j~sVc0j6RC^-Hqrk4hw)E7YsJDOt{RBYu1-?<Pvp3gJBv<Efy$>Eq0cQ67jr>0DN^TN1TcI4`?49bH$E(kM1-3&!eN!LA4*y+kqAVxc!Ol4B#JT3T'
    '6W&E-LVQURis$U4)WuIqf(}6vEtW|_PM;_i<$`2)kWNuO`+@=e>Tzhn8LRy_d+~kqF$9Cbg;!cOtQI=E2=u3X9a(^7N#UnQJr($Kp*+GNU#F#?nitho)2ZWO'
    'c?Mke5pLD~UEL=Gw&Ol$!Y7};4pikCP62S`uJ~G`CX}29QW2NYOeVh3Apx;#!+=j+?$UG<X;{V@MxOhTbTzj4f5tPK)*)jnihV#ja%v;x|FhHdmxVPO;bNUk'
    'WRI+NOhxFyr}z$MY64~aP63G|Cq)>2kL6d~VbX#~5wX8`YY%%G9~U=aZtw>!CMwS5UflUJw@CmHYzrpgFfTQXOH{Gx<7u!K5RyIZ?`W!2>K_X!`zyyPABAQ8'
    'At%C9%uS6UQ0Ym<XV5h~bRJrNs5u`AIiu*V{9`eF(@yNoHdKH;?v+B2{o_rpEyt-!hOwN`XoenMHeN!tZ-Jth9;7323wruSqHQua^f-qPV$*a;a9`~gU&%QX'
    'KHE$w202-*yDoueS9mQt84oJV`5#abqGu*8A9!0yFaEX|ijm9#dG!NP9wx;lcnUMh*u+0`x*ij5IT5`-j;9_US0{MD@cDUKS_D?K)Zsc~i-oz=+^>Co*JJp='
    'tzz+pPm;q`zYA6bquv3{o&B~NFk@MRz%~J1%a$18U`}iza90_?Fv)Iy;Lbfl22MLQc1G+@Zb)*i3X8NR5yudeH{fS{KsC1j$m{9<Nd%gw2jNr=3(l(*BC+yr'
    '9?o6mYukG^vreFXQv=SVw?JBR>~u-H**-PHX&vo}lr<o8gYSB(h5F{VN4n$Z8c&hd2P{!iB2VtJMp<4%7A}V)+YXTT%g$^I;7ys*_FceAU-n+$FQ_0J>d#hV'
    'b0(~0#smtQNf7ea;{Wh0yK&N0S*#g{_N^Sw$wwe!YF;2e&4aBF6F15S=Ig>`<2^L;W9~>w&H!O)5mJMsLY>iE+UUO!j5Q6Z6+?YK<m56sI3&Eq+Cz0;J*I{|'
    '!oU3OlcqEm!FCF>zWvwEM=Z@B=G`6bHXnt|D6KeJ(@%V~<&7Z;2)*5Vh>pFfN06mC<r^xQ9?U|ySbHo82UVc}Iwwa&jh4;>_&6YP!a+3L4d}shnV%n*aWrrL'
    'hzCrr!X&Jf86SC?j5+>SkP$+DK;rV6O8qMSpa)|F+h3IFT>H-ueks}K1U;K$bjwwf53IJkSWxrpvTUZIgc2O_{1{e?XABa~tOV{=#ge=0tfK@3{`5x(0Gyh*'
    'Icmi!FyycyW+y^)R)|oXmC|A)3N%0EY-GnejaYB|ON)K%^X5UNy=Z?bew$F7d^>S`8DUxaD8^LpnW%4;Pc#'
)
_GUARD_AES_KEY='sgRL8S801xdgiE68Vk52bHqjCKsRGuK/vDjo+J3V9jU='
_GUARD_SIGNATURE='MEUCIQCwcOXQart3OKXq0+ccAEN4ziud/H1N1bvzK/ykMVWuLgIgXIHwc4h84yc1QqJtmBeha1JYy/MzkUdGYcuR+0hG40o='
_GUARD_PUBLIC_KEY='MFkwEwYHKoZIzj0CAQYIKoZIzj0DAQcDQgAEZYnRiLB5soes4CAA77R6P0TzbZsMAPPj1gk6o518Fb3dxcknPZS2uCKtbzguIpi/csVr7VJre9DWM+wBgCDyQg=='
_GUARD_PYTHONS = ((3, 8), (3, 10))
_GUARD_DOMAIN = b'miaobo-python-runtime/v1/taiqi\x00'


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
