    зщ(k  г                   у4  — d Z ddlmZmZ ddlmZmZmZm Z mZ ddl	Z	ddl
Z
e	j                  j                  de
j                  j                  e
j                  j                  e«      d«      «       ddlmZmZmZmZmZmZmZ ed ez
  z  Zd„ Zd	„ Zd
„ Zd
„ Zd„ Zy)
u™   
РњРѕРґСѓР»СЊРЅС‹Рµ С‚РµСЃС‚С‹ С‡Р°СЃС‚Рё Shape: СЌР»Р»РёРїСЃРѕРёРґ, РїРѕР»РёРіРѕРЅ, РїРѕРёСЃРє СЃРµР°РЅСЃРѕРІ.
Р—Р°РїСѓСЃРє: python -m pytest tests/ -v
й    )ЪdatetimeЪtimezone)Ъ iscloseЪpiЪsinЪcosЪsqrtNz..) ЪShootingAreaЪpoint_in_polygonЪecef_to_geodeticЪgmst_from_datetimeЪ
find_sessionsЪ
ELLIPSOID_AЪELLIPSOID_ALPHAз       @c            	      у  — t        ddddddt        j                  ¬«       } t        ddddddt        j                  ¬«       }t         |«      t         | «      z
  dt        z  z  }dt        z  dz  dt        z  z  }t
        ||d ¬«      sJ ‚y )	Nйк   й   r   ©Ъtzinfoй   gупсз6
р?gHЇјљтЧz>)Ъ rel_tol)r   r   Ъutcr
   r   r   )Ъt0Ъt1ЪdЪexpecteds       ъ/app/tests/test_shape_part.pyЪtest_gmst_one_dayr      s~   Ђ Ь	ђ$1a  A¬hЇl©lФ	;ЂBЬ	ђ$1a  A¬hЇl©lФ	;ЂBЬ	BУ	Ф"4°RУ"8С	8ёQД№VСDЂAа”B‘Р+С+°ґB±С7ЂHЬ
ђ1ђhЁХ
-Р-С
-у    c                   уњ  — d} d}d}t        | «      }t        t        dt        |dz  z  z
  «      z
  }||z   t	        | «      z  t	        |«      z  }||z   t	        | «      z  t        |«      z  }|dt        z
  z  |z   t        | «      z  } t
        ||| «      \  }}	}
t
        || z
  «      dk  sJ ‚t
        |	|z
  «      dk  sJ ‚t
        |
«      d k  sJ ‚y )Ng-DTы!й?g‡DзJWж?з        з      р?r   g•Ц&и
.>gсhг€µшд>) r    r   r	   ЪE2r   r   Ъabs)
ЪlatЪlonЪhЪ sin_latЪnЪxЪyЪzЪlat2Ъlon2Ъh2s
              r   Ъtest_ecef_geodetic_roundtripr1      sШ   Ђ а
ЂCШ
ЂCШ
ЂAЬђ#‹hЂGЬ”d3¤ g°ЎlС!2С2У3С3ЂAШ	
€Q‰”#ђc“(СњS ›XС%ЂAШ	
€Q‰”#ђc“(СњS ›XС%ЂAШ	
€c”B‰h‰!С	њs 3›xС'ЂAЬ% aЁЁAУ.ЃNЂD€$ђЬ
€tђc‰z‹?TТ
!Р!Р
!Ь
€tђc‰z‹?TТ
!Р!Р
!Ь
€r‹7ђTЉ>Р‰>r    c                  уФ   — g dў} t        | d«      }|j                  dd«      du sJ ‚|j                  dd«      d u sJ ‚|j                  dd«      d u sJ ‚|j                  dd	«      d u sJ ‚y )
N))з     ЂB@з     ЂK@)з     ЂC@r4   )r5   з     @L@)r3   r6   ЪtestgfffffжK@g      C@Tg      K@Fg     ЂL@g      D@)r
   Ъcontains)ЪpolyЪareas     r   Ъtest_polygon_containsr;   .   sw   Ђ Ъ
CЂDЬ
fУ
%ЂDШ
Џ=‰=tУ
$ЁС
,Р,Р
,Ш
Џ=‰=tУ
$ЁС
-Р-Р
-Ш
Џ=‰=tУ
$ЁС
-Р-Р
-Ш
Џ=‰=tУ
$ЁС
-Р-С
-r    c                  уP   — g dў} t        dd| «      du sJ ‚t        dd| «      du sJ ‚y )N))r"   r"   )r   r"   )r   r#   ©r#   r#   )r#   r   )r"   r   з      а?Tg      ш?F)r
   )r9   s    r   Ъtest_ray_casting_concaver?   7   s7   Ђ т$ЂDд
C  dУ
+ЁtС
3Р3Р
3Ь
C  dУ
+ЁuС
4Р4С
4r    c                  у  ‡— t        g dўd«      } t        ddddddt        j                  ¬«       Љ€fd „}t	        || ‰t        ddddddt        j                  ¬«       «      }t
        |«      dk(  sJ ‚|d   d	   }t
        |d
z
  «      d
k  sJ ‚y )N))r#   r"   )з      @r"   )rA   r#   r=   r7   r   r   r   r   c                 у8   •— | ‰z
  j                  «       }dd|z  fS )Nr>   gљ™™™™™№?)Ъ
total_seconds)ЪtЪdtr   s     Ђr   Ъpos_fnz"test_find_sessions.<locals>.pos_fnF   s#   шЂ Шђ"‰fЧ
#С
#У
%€ШђC"‘H€}Рr    й2   Ъ
duration_sg      4@g{®Gбz”?) r
   r   r   r   r   Ъlenr%   )r:   rF   ЪsessionsЪdurr   s       @r   Ъtest_find_sessionsrL   ?   s•   шЂ ф ТHШу ЂDд	ђ$1a  A¬hЇl©lФ	;ЂBфф V TЁ2Ь% dЁAЁq°!°QёД8З<Б<ФPуRЂHд
€x‹=AТ
РР
Ш
ђ1‰+ђlС
#ЂCд
€sђT‰z‹?TТ
!Р!С
!r    )Ъ __doc__r   r   Ъmathr   r   r    r   r	   ЪsysЪosЪpathЪinsertЪjoinЪ dirnameЪ__file__Ъsrc.shape_partr
   r
   r   r
   r   r   r   r$   r   r1   r;   r?   rL   © r    r   Ъ<module>rX      s   рсч
 (Я ,Х ,з Ш ‡Ѓ‡Ѓђђ2—7‘7—<‘< § Ў §Ў°У 9ё4У@Ф Aчч с р oС-С.Ђт.т
т .т5у"r    
