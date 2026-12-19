# -*- coding: utf-8 -*-

#-------2022/11/23  これがDOEに供するファイル--------------------------


#---------------社内proxy対応--------------------------------------
#これは断念　AEDTが固まってしまう。かつ、tab fileをどうやっても社内networkがうけとらなかった->材料データをローカルで持つことに変更
#import os

#os.environ["HTTP_PROXY"] = "http://J0125789:honda26F@hg-vm-prx-sdc.t.rd.honda.com:8080"
#os.environ["HTTPS_PROXY"] = "http://J0125789:honda26F@hg-vm-prx-sdc.t.rd.honda.com:8080"
#---------------社内proxy対応--------------------------------------



import csv
import pandas as pd
import tempfile #一時的なファイルやディレクトリを安全かつ簡単に作成・管理
import time     #実行時間計測
from operator import attrgetter     #オブジェクトから指定した属性を効率的に取得する 関数オブジェクトを生成
from pathlib import Path            #Pathを扱うためのライブラリ
import shutil   #dirを削除する際につかう

import ansys.aedt.core
import matplotlib.pyplot as plt
import numpy as np
#from ansys.aedt.core.examples.downloads import download_file



print(time.ctime())
t0=time.time()


#----------parameter setting-----------------------
#----Stator Rotor and shaft---------------
dia_rotor = 130.0   #130
air_gap = 1.0
diashaft=44.45
slotnumber=48
statorthick=(198-132)/2
diagap=dia_rotor+air_gap*2
diastatorinner=diagap
diastatoryoke=diastatorinner+statorthick*2
diaouter=diastatoryoke


numpoles=8
model_length = 80.0 #ステーター長さと思われる

#----------working conditions------------------
ipeak = 240.0
rpm = 3000.0
omega=rpm/60*2*np.pi
omegae=rpm/60*(numpoles/2)*2*np.pi

theta_i = 0.0

#-----------------magnet and slot--------------------------------------
v_angle = 50.0     #deg 中心線からの片側開き角 baseは62
im_depth = 14.0   #baseは16.5237
c_bridge = 2.0          #センターブリッジの厚み
s_bridge=2          #サイドブリッジの厚み
o_bridge=2          #アウターブリッジの最小厚み
im_length = 15.0     #baseは21.33
im_thick = 2.6

#-------------Stator parameter-----------------
Hs0=1.2
Hs1=0.4834227384999
Hs01=0
Hs2=17.287669825502
Bs0=2.814
Bs1=4.71154109036
Bs2=6.9777285790998
Rs=2

#----------winding parameter-------------------
nconductors = 6   #turn number

layers = 1                    #layerは同一スロットに何相入るかということ。オーバーラップ
parallelpaths = 2              #parallelpathsは巻き線のパラレル数
r_phase = 7.5                 #r_phaseは相の電気抵抗 mΩ
wdgext_f=5                  #wdg_ext_fは、ステーター端部の直線突き出し量
coilpitch = 5                 #coilpitchは、何スロット飛ばして次のスロットに飛ぶかという数
coil_setback=3.605732823    #coil_setbackはエアギャップからさらに何mm奥からコイルが始まるか
coil_edge_short=3.769235435 #coil_edge_shortは導体の短辺
coil_edge_long=15.37828521  #coil_edge_longは導体の長辺
#------End parameter setting---------------------------------

#-----------output items switch---------------
sw_avg_torque = 1
sw_torque_ripple = 1
sw_coreloss = 1
sw_statorloss = 1
sw_rotorloss = 1
sw_magnetloss = 1
sw_copperloss = 1
sw_efficiency = 1
sw_back_emf_peak=1
sw_back_emf_rms = 1
sw_line_emf_peak = 1
sw_l_q = 1
sw_l_d = 1
sw_stator_bmax_peak = 0
sw_stator_bmax_avg = 0
sw_stator_bmean_peak = 0
sw_PM_H_min = 0
#-----------output items switch end---------------



#------define constants-------------
AEDT_VERSION = "2025.1"
NUM_CORES = 4
NG_MODE= False #Open AEDT UI when it is launched

#テンポラリーファイルを入れるフォルダの作成 C:\Users\ユーザー名\AppData\Local\Temp\のしたに xxx(ランダムな名前).ansysのようなフォルダが作られて、終了すると削除される
temp_folder=tempfile.TemporaryDirectory(suffix=".ansys")
#save_folder=r"C:\Users\J0125789\OneDrive - Honda\ドキュメント\GTHEV\日程\CAE\pyansysについて\PM_syncmot\results"
save_folder=r"C:\AEDT_temp\PM_SyncMot\results"
results_dir  = Path(save_folder) / "PM_Motor.aedtresults"
#------Lainch Maxwell 2D-----------------
project_name=Path(save_folder) / "PM_Motor.aedt"
if project_name.exists():
    project_name.unlink()
if results_dir.exists():
    shutil.rmtree(results_dir)
m2d=ansys.aedt.core.Maxwell2d(
    project=project_name,
    version=AEDT_VERSION,
    design="Sinusoidal",        #正弦の
    solution_type="TransientXY",
    # new_desktop=True,
    non_graphical=NG_MODE,
)
m2d.modeler.model_units="mm"    # specift model units

#---------define parameters---------------
geom_params={
    "DiaGap":f"{diagap}mm",
    "DiaStatorYoke":f"{diastatoryoke}mm",
    "DiaStatorInner":f"{diastatorinner}mm",
    "DiaRotorLam":f"{dia_rotor}mm",
    "DiaShaft":f"{diashaft}mm",
    "DiaOuter":f"{diaouter}mm",
    "Airgap":f"{air_gap}mm",
    "SlotNumber":f"{slotnumber}",
    "SlotType":"3",

}




wind_params={
    "Layers":f"{layers}",
    "ParallelPaths":f"{parallelpaths}",
    "R_Phase":f"{r_phase}mOhm",
    "WdgExt_F":f"{wdgext_f}mm",
    "SpanExt":"30mm",
    "SegAngle":"0.25",
    "CoilPitch":f"{coilpitch}",    #coil pitch in slots
    "Coil_SetBack":f"{coil_setback}mm",
    "SlotWidth":f"{Bs0}mm",  #RMxpert Bs0
    "Coil_Edge_Short":f"{coil_edge_short}mm",
    "Coil_Edge_Long":f"{coil_edge_long}mm",
}


mod_params={
    "NumPoles":f"{numpoles}",
    "Model_length":f"{model_length}mm",  #MOtor length in the axial direction
    "SymmetryFactor":"8",   #Symmetry allows reduction of the model size
    "Magnetic_Axial_Length":f"{model_length*2-10}mm",
    "Stator_Lam_Length":"0mm",
    "StatorSkewAngle":"0deg",
    "NumTorquePointsPerCycle":"30", #Number of points to sample torque during simulation
    "mapping_angle":"0.125*4deg",
    "num_m":"16",
    "Section_Angle":"360deg/SymmetryFactor",    #Used to apply symmetry boundry
}

#----------Stator current and rotor initial position--------------------
# Ix=Ipk・cos(2πft+Θi-Φx)   Φx:0,120,240
oper_params={
    "InitialPositionMD":"180deg/4",
    "IPeak":f"{ipeak}A",
    "MachineRPM":f"{rpm}rpm",
    "ElectricFrequency":"MachineRPM/60rpm*NumPoles/2*1Hz",
    "ElectricPeriod":"1/ElectricFrequency",
    "BandThicksinModel":"360deg/Numpoles/mapping_angle",
    "TimeStep":"ElectricPeriod/(2*BandThicksinModel)",
    "StopTime":"ElectricPeriod",
    "Theta_i":f"{theta_i}deg",
#    "Theta_i":"0deg",
    "StepFrom":"0s",    
    "NSteps":"40",          #時間stepのことfieldsの保存step単位

}


#----------Update the maxwell 2D model with defined parameters-------------
for name,value in geom_params.items():
    m2d[name]=value
for name,value in wind_params.items():
    m2d[name]=value
for name,value in mod_params.items():
    m2d[name]=value
for name,value in oper_params.items():
    m2d[name]=value

#----------Define materials and their properties----------------------------
#data_folder=Path(download_file(r"pyaedt/nissan",local_path=temp_folder.name))
data_folder=Path(r"C:\Users\J0125789\OneDrive - Honda\ドキュメント\GTHEV\日程\CAE\pyansysについて\PM_syncmot\material")

steel_file = data_folder / "30DH_20C_smooth.tab"
magnet_file=data_folder / "BH_Arnold_Magnetics_N30UH_80C.tab"

mat_coils=m2d.materials.add_material("Copper (Annealed)_65C")
mat_coils.update()
mat_coils.conductivity="49288048.9198"
mat_coils.permeability="1"

#------------Non linier magnetic materials----------------------
def bh_list(filepath):              #関数定義
    with open(filepath) as f:       #pythonの機能でfとしてopen。 with openならばcloseは不要
        reader=csv.reader(f,delimiter="\t") #csvではなくてtab区切りのファイルなのでこうしている
        next(reader)                # Ignore header 1行捨てている
        return [[float(row[0]),float(row[1])]for row in reader] #Return a list of B,H values

mat_PM=m2d.materials.add_material(name="Arnold_Magnetics_N30UH_80C_new")
mat_PM.update()
mat_PM.conductivity="555555.5556"
mat_PM.set_magnetic_coercivity(value=-800146.66287534,x=1,y=0,z=0)  #保磁力
mat_PM.mass_density="7500"
mat_PM.permeability=bh_list(magnet_file)

#----------define laminate material--------------------
mat_lam=m2d.materials.add_material("30DH_20C_smooth")
mat_lam.update()
mat_lam.conductivity="1694915.25424"
kh=71.7180985413
kc=0.25092214579
ke=12.1625774023
kdc=0.001
eq_depth = 0.001
mat_lam.set_electrical_steel_coreloss(kh,kc,ke,kdc,eq_depth)
mat_lam.mass_density="7650"
mat_lam.permeability=bh_list(steel_file)



udp_par_list_stator = [
    ["DiaGap","DIaGap"],
    ["DiaYoke","DiaStatorYoke"],
    ["Length","Stator_Lam_Length"],
    ["Skew","StatorSkewAngle"],
    ["SlotType","SlotType"],
    ["Slots","SlotNumber"],
    ["Hs0", f"{Hs0}mm"],
    ["Hs01",f"{Hs01}mm"],
    ["Hs1",f"{Hs1}mm"],
    ["Hs2",f"{Hs2}mm"],
    ["Bs0",f"{Bs0}mm"],
    ["Bs1",f"{Bs1}mm"],
    ["Bs2",f"{Bs2}mm"],
    ["Rs",f"{Rs}mm"],
    ["FilletType","1"],
    ["HalfSlot","0"],
    ["VentHoles","0"],
    ["HoleDiaIn","0mm"],
    ["HoleDiaOut","0mm"],
    ["HoleLocIn","0mm"],
    ["HoleLocOut","0mm"],
    ["VentDucts","0"],
    ["DuctWidth","0mm"],
    ["DuctPitch","0mm"],
    ["SegAngle","0deg"],
    ["LenRegion","Model_Length"],
    ["InfoCore","0"],
]

stator=m2d.modeler.create_udp(
    dll="RMxprt/VentSlotCore.dll",
    parameters=udp_par_list_stator,
    library="syslib",
    name="my_stator",
)

m2d.assign_material(assignment=stator,material="30DH_20C_smooth")
stator.name="Stator"
stator.color=(0,0,255)
stator.solve_inside=True        #オブジェクト内部も計算の対象とする、という意味

m2d.modeler.fit_all()


#-----------------磁石の座標の計算--------------------------------------
#v_angle = 50.0     #deg 中心線からの片側開き角 baseは62
#depth = 6.0   #baseは16.5237
v_depth=dia_rotor/2-im_depth     #v字スロット中心の半径位置 baseは48.47463
#c_bridge = 2.0          #センターブリッジの厚み
#s_bridge=2          #サイドブリッジの厚み
#o_bridge=2          #アウターブリッジの最小厚み
#im_length = 15.0     #baseは21.33
im_outer=im_length/2
im_inner=im_length-im_outer
#im_thick = 2.6
    #-----------磁石の可能な最大長さを算出
    #-----隣との境界との限界を算出
gamma=360/numpoles*np.pi/180
fai=gamma/2
theta=fai+v_angle/180*np.pi
cim_1_1=[v_depth*np.cos(gamma*3/4),v_depth*np.sin(gamma*3/4)]   #im_1_1の磁石の中心座標
#ab=[cim_1_1[0]-im_thick/2*np.sin(v_angle/180*np.pi),cim_1_1[1]+im_thick/2*np.cos(v_angle/180*np.pi)]
ab=[cim_1_1[0]-im_thick/2*np.sin(theta),cim_1_1[1]+im_thick/2*np.cos(theta)]
xy=[]
xy.append((np.tan(theta)*ab[0]-ab[1]-s_bridge/2/np.cos(gamma))/(np.tan(theta)-np.tan(gamma)))
xy.append(xy[0]*np.tan(gamma)-s_bridge/2/np.cos(gamma))
lim_o1=(((xy[0]-ab[0])**2+(xy[1]-ab[1])**2)**0.5)

#-------内側の磁石最大長さの算出----------------------
#ab=[cim_1_1[0]+im_thick/2*np.sin(v_angle/180*np.pi),cim_1_1[1]-im_thick/2*np.cos(v_angle/180*np.pi)]
ab=[cim_1_1[0]+im_thick/2*np.sin(theta),cim_1_1[1]-im_thick/2*np.cos(theta)]
xy=[]
xy.append((-np.tan(theta)*ab[0]+ab[1]-c_bridge/2*np.cos(fai))/(np.tan(fai)-np.tan(theta)))
xy.append(xy[0]*np.tan(fai)+c_bridge/2*np.cos(fai))
print(np.atan(xy[1]/xy[0])*180/np.pi)
print(xy,ab)
if xy[0]<0 or xy[1]<0 or (xy[0]**2+xy[1]**2)**0.5 <4.25+diashaft/2:     #ブリッジと触れる座標が、min肉厚以下の場合はこうする
    flg=0
    xy[0]=(np.tan(theta)*(ab[0]*np.tan(theta)-ab[1])+((np.tan(theta)*(ab[0]*np.tan(theta)-ab[1]))**2+(1+np.tan(theta)**2)*((4.25+diashaft/2)**2-(ab[1]-ab[0]*np.tan(theta))**2))**0.5)/(1+np.tan(theta)**2)
    xy[1]=np.tan(theta)*xy[0]-ab[0]*np.tan(theta)+ab[1]
else:
    flg=1
lim_i1=(((xy[0]-ab[0])**2+(xy[1]-ab[1])**2)**0.5)


#外側の円周方向の限界値  これだけを水平配置で確認
theta=fai-v_angle/180*np.pi
cim_1=[v_depth*np.cos(gamma*1/4),v_depth*np.sin(gamma*1/4)]   #im_1_1の磁石の中心座標
lim_o2a=(-o_bridge+dia_rotor/2-im_thick/2*np.sin(theta)-cim_1[0])/np.cos(theta)
lim_o2b=(-o_bridge+dia_rotor/2+im_thick/2*np.sin(theta)-cim_1[0])/np.cos(theta)
lim_o2=min(lim_o2a,lim_o2b)

    #-------磁石の長さを決定------------------
if im_outer>lim_o1:
    im_outer=lim_o1
if im_outer>lim_o2:
    im_outer=lim_o2
if im_inner>lim_i1:
    im_inner=lim_i1

lim_o=min(lim_o1,lim_o2)

print(im_outer,im_inner)

print(lim_o1,lim_o2,lim_i1)

IM1_points=[
    [0,0,0],
    [0,0,0],
    [0,0,0],
    [0,0,0],
]
IM1_points[0][0]=im_outer*np.cos(theta)-im_thick/2*np.sin(theta)+cim_1[0]
IM1_points[0][1]=im_outer*np.sin(theta)+im_thick/2*np.cos(theta)+cim_1[1]
IM1_points[1][0]=-im_inner*np.cos(theta)-im_thick/2*np.sin(theta)+cim_1[0]
IM1_points[1][1]=-im_inner*np.sin(theta)+im_thick/2*np.cos(theta)+cim_1[1]
IM1_points[2][0]=-im_inner*np.cos(theta)+im_thick/2*np.sin(theta)+cim_1[0]
IM1_points[2][1]=-im_inner*np.sin(theta)-im_thick/2*np.cos(theta)+cim_1[1]
IM1_points[3][0]=im_outer*np.cos(theta)+im_thick/2*np.sin(theta)+cim_1[0]
IM1_points[3][1]=im_outer*np.sin(theta)-im_thick/2*np.cos(theta)+cim_1[1]

#print(IM1_points)
if lim_o2>lim_o1:
    slot_IM1_points=[
        [0,0,0],
        [0,0,0],
        [0,0,0],
        [0,0,0],
        [0,0,0],
    ]

    d_slot=im_thick/np.tan(v_angle/180*np.pi)*flg

    slot_IM1_points[0][0]=-(lim_i1+d_slot)*np.cos(theta)+im_thick/2*np.sin(theta)+cim_1[0]
    slot_IM1_points[0][1]=-(lim_i1+d_slot)*np.sin(theta)-im_thick/2*np.cos(theta)+cim_1[1]
    if ((slot_IM1_points[0][0])**2+(slot_IM1_points[0][1])**2)**0.5 < 4.25+diashaft/2:     #ブリッジと触れる座標が、min肉厚以下の場合はこうする
        slot_IM1_points[0][0]=-(lim_i1)*np.cos(theta)+im_thick/2*np.sin(theta)+cim_1[0]
        slot_IM1_points[0][1]=-(lim_i1)*np.sin(theta)-im_thick/2*np.cos(theta)+cim_1[1]
    slot_IM1_points[1][0]=lim_o*np.cos(theta)+im_thick/2*np.sin(theta)+cim_1[0]
    slot_IM1_points[1][1]=lim_o*np.sin(theta)-im_thick/2*np.cos(theta)+cim_1[1]
    slot_IM1_points[2][0]=slot_IM1_points[1][0]+im_thick
    #slot_IM1_points[2][1]=s_bridge/2
    slot_IM1_points[2][1]=slot_IM1_points[1][1]
    slot_IM1_points[4][0]=-lim_i1*np.cos(theta)-im_thick/2*np.sin(theta)+cim_1[0]
    slot_IM1_points[4][1]=-lim_i1*np.sin(theta)+im_thick/2*np.cos(theta)+cim_1[1]
    slot_IM1_points[3][0]=slot_IM1_points[2][0]
    slot_IM1_points[3][1]=np.tan(theta)*(slot_IM1_points[3][0]-slot_IM1_points[4][0])+slot_IM1_points[4][1]
else:
    slot_IM1_points=[
        [0,0,0],
        [0,0,0],
        [0,0,0],
        [0,0,0],
    ]

    d_slot=im_thick/np.tan(v_angle/180*np.pi)*flg

    slot_IM1_points[0][0]=-(lim_i1+d_slot)*np.cos(theta)+im_thick/2*np.sin(theta)+cim_1[0]
    slot_IM1_points[0][1]=-(lim_i1+d_slot)*np.sin(theta)-im_thick/2*np.cos(theta)+cim_1[1]
    if ((slot_IM1_points[0][0])**2+(slot_IM1_points[0][1])**2)**0.5 < 4.25+diashaft/2:     #ブリッジと触れる座標が、min肉厚以下の場合はこうする
        slot_IM1_points[0][0]=-(lim_i1)*np.cos(theta)+im_thick/2*np.sin(theta)+cim_1[0]
        slot_IM1_points[0][1]=-(lim_i1)*np.sin(theta)-im_thick/2*np.cos(theta)+cim_1[1]
    slot_IM1_points[3][0]=-lim_i1*np.cos(theta)-im_thick/2*np.sin(theta)+cim_1[0]
    slot_IM1_points[3][1]=-lim_i1*np.sin(theta)+im_thick/2*np.cos(theta)+cim_1[1]
    slot_IM1_points[2][0]=lim_o*np.cos(theta)-im_thick/2*np.sin(theta)+cim_1[0]
    slot_IM1_points[2][1]=lim_o*np.sin(theta)+im_thick/2*np.cos(theta)+cim_1[1]
    slot_IM1_points[1][0]=lim_o*np.cos(theta)+im_thick/2*np.sin(theta)+cim_1[0]
    slot_IM1_points[1][1]=lim_o*np.sin(theta)-im_thick/2*np.cos(theta)+cim_1[1]




print(slot_IM1_points[1][1],slot_IM1_points[2][1])

LCR=((slot_IM1_points[0][0]**2+slot_IM1_points[0][1]**2)**0.5 + diashaft/2)/2
LC=[0,0]
LC[0]=LCR*np.cos(fai)
LC[1]=LCR*np.sin(fai)
LR=((slot_IM1_points[0][0]**2+slot_IM1_points[0][1]**2)**0.5 - diashaft/2)/2-4.25    #4.25が最小肉厚
if LC[1]<LR:
    LR=LC[1]-2  #側面からはみ出すのなら、large holeの半径を修正する 20261208
if LR < 1:
    LR=0

SCR=((dia_rotor/2-0.45)+(slot_IM1_points[2][0]+2.1))/2    #外側は0.45が最小肉厚  スロットからは2.1の肉厚
SC=[0,0]
SC[0]=SCR
SR=((dia_rotor/2-0.45)-(slot_IM1_points[2][0]+2.1))/2
if SR < 0.5:
    SR=0


IPM1=m2d.modeler.create_polyline(
    points=IM1_points,
    cover_surface=True,
    name="PM_I1",
    material="Arnold_Magnetics_N30UH_80C_new",
)

IPM1.color=(0,128,64)
IPM1.solve_inside=True

def create_magnet_cs(pm,cs_name,point_direction):   #pmはモデラーのオブジェクト cs_nameは副座標の名称 point_direction
    """
    parameters
    ----------
    pm:polyline
        permanent magnet 2D object.
    cs_name : str
        The name to be assigned to the coordinate system.
    point direction : str
        ”inner" B-fied oriented toward the motor shaft.
        "outer" B-fied oriented away frm the shaft.
    """
    edges=sorted(pm.edges,key=attrgetter("length"),reverse=True)    #edgesにpm.edgesのソートしたものが入る attrgetter("length")は長辺を返しなさいということ
    outer = max(
        edges[:2],                                          #edges[:2]はedges[]の最初の２つを対象にするということ
        key=lambda e: e.midpoint[0]**2 + e.midpoint[1]**2   #lambdaは、それ以下の計算結果を比較対象にせよという意味。edges[:2]について、eという符丁で、二つを比べて、その結果のオブジェクトを返しなさいということになる
    )
    inner = min(
        edges[:2],
        key=lambda e: e.midpoint[0]**2 + e.midpoint[1]**2
    )
        
    if point_direction=="outer":
        my_axis_pos=outer
    elif point_direction=="inner":
        my_axis_pos=inner
    m2d.modeler.create_face_coordinate_system(
        face=pm.faces[0],   #この面に座標を作る
        origin=pm.faces[0], #この面の中心に原点を作る
        axis_position=my_axis_pos,  #x軸の方向を示す辺を指定
        axis="X",
        name=cs_name,
    )
    pm.part_coordinate_system=cs_name
    m2d.modeler.set_working_coordinate_system("Global")

create_magnet_cs(IPM1,"CS_"+IPM1.name,"outer")
#create_magnet_cs(OPM1,"CS_"+OPM1.name,"outer")

#-------Duplicate and mirror PMs----------------------
m2d.modeler.duplicate_and_mirror(
    assignment=[IPM1],#,OPM1],
    origin=[0,0,0],
    vector=[
        "cos((360deg/SymmetryFactor/2)+90deg)",     #SymmetryFactor=8
        "sin((360deg/SymmetryFactor/2)+90deg)",     #vectorは法線のベクトル　なので+90degがついている
        0,
    ],
)
id_PMs=m2d.modeler.get_objects_w_string(string_name="PM",case_sensitive=True)   #"PM"が含まれるオブジェクトをすべて取得 case_sensitiveは大文字小文字の区別

magnet_names = [
    "PM_I1",
    "PM_I1_1"#,
#    "PM_O1",
#    "PM_O1_1"
]

#-----------Create coils------------------------
coil=m2d.modeler.create_rectangle(
    origin=["DiaRotorLam/2+Airgap+Coil_SetBack","-Coil_Edge_Short/2",0],    #DiaRotorLam:ローター径、
    sizes=["Coil_Edge_Long","Coil_edge_Short",0],
    name="Coil",
    material="Copper (Annealed)_65C",
)
coil.color=(255,128,0)
m2d.modeler.rotate(assignment=coil,axis="Z",angle="360deg/SlotNumber/2")
coil.duplicate_around_axis(axis="Z",angle="360deg/SlotNumber",clones="CoilPitch+1",create_new_objects=True)
id_coils=m2d.modeler.get_objects_w_string(string_name="Coil",case_sensitive=True)


#-------------Create the shaft and surrounding region------------------------
region=m2d.modeler.create_circle(
    origin=[0,0,0],
    radius="DiaOuter/2",
    num_sides="SegAngle",       #num_sidesは本来は何角形にするか。なのだがここではなぜか0.25を入れている。結果は真円になっている。
    is_covered=True,            #is_covered:面にするかどうか？
    name="Region",
)
shaft=m2d.modeler.create_circle(
    origin=[0,0,0],
    radius="Diashaft/2",
    num_sides="SegAngle",
    is_covered=True,            #is_covered:面にするかどうか？
    name="Shaft",
)

#----------Create band objects--------------------
bandIN=m2d.modeler.create_circle(
    origin=[0,0,0],
    radius="(DiaGap-(1.5*Airgap))/2",       #(132-1.5*1)/2   ちなみにローター径は130
    num_sides="mapping_angle",              # mapping_angle=0.125*4deg
    is_covered=True,
    name="Inner_Band",
)
bandMID=m2d.modeler.create_circle(
    origin=[0,0,0],
    radius="(DiaGap-(1.0*Airgap))/2",       #(132-1.0*1)/2   ちなみにローター径は130
    num_sides="mapping_angle",              # mapping_angle=0.125*4deg
    is_covered=True,
    name="Band",
)
bandOUT=m2d.modeler.create_circle(
    origin=[0,0,0],
    radius="(DiaGap-(0.5*Airgap))/2",       #(132-1.0*1)/2   ちなみにローター径は130
    num_sides="mapping_angle",              # mapping_angle=0.125*4deg
    is_covered=True,
    name="Outer_Band",
)

#----------Assign vacuum material---------------
vacuum_obj=[
    shaft,
    region,
    bandIN,    bandMID,
    bandOUT,
]   # put shaft first
for item in vacuum_obj:
    item.color=(128,255,255)

#--------Create rotor-----------------------
#Create the rotor with holes and pockets for the permanent magnets.
rotor=m2d.modeler.create_circle(
    origin=[0,0,0],
    radius="DiaRotorLam/2",
    num_sides=0,
    name="Rotor",
    material="30DH_20C_smooth",
)
rotor.color=(0,128,255)
rotor.solve_inside=True
m2d.modeler.subtract(blank_list=rotor,tool_list=shaft,keep_originals=True)

#void_small_1=m2d.modeler.create_circle(origin=[62,0,0],radius="2.55mm",num_sides=0,name="void1",material="vacuum")
if SR>0:
    void_small_1=m2d.modeler.create_circle(origin=[SC[0],0,0],radius=f"{SR}mm",num_sides=0,name="void1",material="vacuum")
    void_small_1.solve_inside=True

    m2d.modeler.duplicate_around_axis(
        assignment=void_small_1,
        axis="Z",
        angle="360deg/SymmetryFactor",
        clones=2,
        create_new_objects=False,   #複製もvoid_small_1に包含される
    )

    m2d.modeler.subtract(
        blank_list=rotor,
        tool_list=[void_small_1],
        keep_originals=False,
    )

if LR > 0:
    void_big_1=m2d.modeler.create_circle(
        origin=[LC[0],LC[1],0],
        radius=f"{LR}mm",
        num_sides=0,
        name="void_big",
        material="vacuum",
    )
    void_big_1.solve_inside=True

    m2d.modeler.subtract(
        blank_list=rotor,
        tool_list=[void_big_1],
        keep_originals=False,
    )

slot_IM=m2d.modeler.create_polyline(points=slot_IM1_points,cover_surface=True,name="slot_IM1",material="vacuum")
slot_IM.solve_inside=True

m2d.modeler.duplicate_and_mirror(
    assignment=[slot_IM],#,slot_OM],
    origin=[0,0,0],
    vector=[
        "cos((360deg/SymmetryFactor/2)+90deg)",      #SymmetryFactor=8
        "sin((360deg/SymmetryFactor/2)+90deg)",      #SymmetryFactor=8
        0,
    ],
)

id_holes=m2d.modeler.get_objects_w_string(string_name="slot_",case_sensitive=True)
m2d.modeler.subtract(rotor,id_holes,keep_originals=True)

#-----------Apply symmetry------------------
object_list=[stator,rotor]+vacuum_obj
m2d.modeler.create_coordinate_system(
    origin=[0,0,0],
    reference_cs="Global",
    name="Section",
    mode="axis",
    x_pointing=["cos(360deg/SymmetryFactor)","sin(360deg/SymmetryFactor)",0],
    y_pointing=["-sin(360deg/SymmetryFactor)","cos(360deg/SymmetryFactor)",0],
)
m2d.modeler.set_working_coordinate_system("Section")
m2d.modeler.split(assignment=object_list,plane="ZX",sides="NegativeOnly")
m2d.modeler.set_working_coordinate_system("Global")
m2d.modeler.split(assignment=object_list,plane="ZX",sides="PositiveOnly")

pos_1="((DiaGap-(1.0*Airgap))/4)"
id_bc_1=m2d.modeler.get_edgeid_from_position(position=[pos_1,0,0],assignment="Region")
id_bc_2=m2d.modeler.get_edgeid_from_position(
    position=[
        pos_1+"*cos((360deg/SymmetryFactor))",
        pos_1+"*sin((360deg/SymmetryFactor))",
        0,
    ],
    assignment="Region",
)
m2d.assign_master_slave(
    independent=id_bc_1,    #基準側の境界
    dependent=id_bc_2,
    reverse_master=False,   #これはいつもfalse
    reverse_slave=True,     #masterに対して、線分の順序、内径側->外径側などが逆転していれば、reverse_slave=Trueにする
    same_as_master=False,   #False=逆位相 ベクトルポテンシャルが異符号で、大きさが同一であるということ
    boundary="Matching",    #両境界での場を一致させる 周期条件ということ
)

#-----------Assign outer boundary condition---------------------
pos_2="(DiaOuter/2)"
id_bc_az=m2d.modeler.get_edgeid_from_position(
    position=[
        pos_2+"*cos((360deg/SymmetryFactor)/2)",
        pos_2+"*sin((360deg/SymmetryFactor)/2)",
        0,
    ],
    assignment="Region",
)
m2d.assign_vector_potential(assignment=id_bc_az,vector_value=0,boundary="VectorPotentialZero")

#--------------Define stator winding current sources------------------
def assign_winding(name="A",phase="",obj_p=None,obj_n=None,nconductors = 6):      #関数のパラメータはデフォルト値
    print(nconductors)
    """
    Parameters
    --------------
    phase:str,Optional
        Currnet source phase. for example, "120deg"
    obj_p:str
        The name of the winding object for positive current injection.
    obj_n:str
        The name of the winding object where current returns.
    nconductors: int
        Number of strands per winding   strands=本数
    name : str
        String to use for naming sources and windings.
    """
    phase_str=f"+Theta_i - {phase}"     #f"はフォーマット付き文字列　文字列の中に直接{}で変数を埋め込める
    ph_current=f"IPeak * cos(2*pi*ElectricFrequency*time {phase_str})"
    phase_name=f"Phase_{name}"
    pos_coil_name=f"Phase_{name}_pos"
    neg_coil_name=f"Phase_{name}_neg"
    print(phase_str)
    print(ph_current)
    m2d.assign_coil(
        assignment=[obj_p],
        conductors_number=nconductors,
        polarity="Positive",
        name=pos_coil_name,
    )
    m2d.assign_coil(
        assignment=[obj_n],
        conductors_number=nconductors,
        polarity="Negative",
        name=neg_coil_name,
    )
    m2d.assign_winding(
        assignment=None,
        winding_type="Current",
        is_solid=False,
        current=ph_current,
        parallel_branches=1,
        name=phase_name,
    )
    m2d.add_winding_coils(assignment=phase_name,coils=[pos_coil_name,neg_coil_name])
phaseshift=360
assign_winding("A", f"{phaseshift+0}deg", "Coil_4", "Coil_5",nconductors)       #ここ必ず正の値でなければだめ！
assign_winding("B", f"{phaseshift+120}deg", "Coil_2", "Coil_3",nconductors)      #ここ必ず正の値でなければだめ！
assign_winding("C", f"{phaseshift+240}deg", "Coil", "Coil_1",nconductors)      #ここ必ず正の値でなければだめ！

#import sys  #ここでプログラムを強制終了させるための2行
#sys.exit()

PM_list=id_PMs
for item in PM_list:
    m2d.assign_current(assignment=item,amplitude=0,solid=True,name=item+"_I0")  #永久磁石には電流励磁がないことを明示的に示している処理らしい。なくてもいいかも。


#-----------------Assign mesh operations------------------20261219
mesh_coils=3
mesh_stator=3
mesh_rotor=3


#------------Create mesh operations------------------
m2d.mesh.assign_length_mesh(    #Coils
    assignment=id_coils,
    inside_selection=True,
    maximum_length=3,
    maximum_elements=None,
    name="coils",
)
m2d.mesh.assign_length_mesh(    #Stator
    assignment=stator,
    inside_selection=True,
    maximum_length=3,     #もともとは3
    maximum_elements=None,
    name="stator",
)
m2d.mesh.assign_length_mesh(    #Rotor
    assignment=rotor,
    inside_selection=True,
    maximum_length=3,     #もともとは3
    maximum_elements=None,
    name="rotor",
)

core_loss_list=["Rotor","Stator"]
m2d.set_core_losses(core_loss_list,core_loss_on_field=True)
#Enable calculation of the time-dependent inductance
m2d.change_inductance_computation(compute_transient_inductance=True,incremental_matrix=False)
m2d.model_depth="Magnetic_Axial_Length"

#---------Specify the symmetry multiplier-------------------
m2d.change_symmetry_multiplier("SymmetryFactor")

#--------------Assign motion setup to object----------------------
m2d.assign_rotate_motion(
        assignment="Band",                  #ローター部分で定義した領域
        coordinate_system="Global",
        axis="Z",
        positive_movement=True,
        start_position="InitialPositionMD", #InitialPositionMD=180deg/4
        angular_velocity="MachineRPM",      #3000rpm
)

#------------Create simulation setup------------------
setup_name="MySetupAuto"
setup=m2d.create_setup(name=setup_name)
setup.props["StopTime"]="StopTime"
setup.props["TimeStep"]="TimeStep"
setup.props["SaveFields"] = True
setup.props["SaveFieldsType"]="Every N Steps"
setup.props["N Steps"]="NSteps"
setup.props["Steps From"]="StepFrom"
setup.props["Steps To"]="StopTime"
setup.props["OutputPerObjectCoreLoss"]=True
setup.props["OutputPerObjectSolidLoss"]=True
setup.props["OutputError"]=True
setup.update()
m2d.validate_simple()   #Validate the model

#------------field saveの時刻歴設定----------------------------------------------------
start_time = float(
    m2d.variable_manager.variables["StepFrom"].evaluated_value.replace("s", "")
)

stop_time = float(
    m2d.variable_manager.variables["StopTime"].evaluated_value.replace("s", "")
)

time_step = float(
    m2d.variable_manager.variables["TimeStep"].evaluated_value.replace("s", "")
)

n_steps = float(
    m2d.variable_manager.variables["NSteps"].evaluated_value.replace("", "")
)

field_times = []
thinrate=1

t = start_time
while t <= stop_time:
    field_times.append(t)
    t += n_steps * time_step*thinrate
#---------------------------------------------------------------------------------------------




#------------Initialize definitions for output variables-----------------
output_vars={
    "Current_A":"InputCurrent(Phase_A)",
    "Current_B":"InputCurrent(Phase_B)",
    "Current_C":"InputCurrent(Phase_C)",
    "Flux_A":"FluxLinkage(Phase_A)",
    "Flux_B":"FluxLinkage(Phase_B)",
    "Flux_C":"FluxLinkage(Phase_C)",
    "pos":"(Moving1.Position -InitialPositionMD)*NumPoles/2",   #電気角に直している  Moving1はMaxwellが自動で付けた名前らしい
    "cos0":"cos(pos)",
    "cos1":"cos(pos-2*PI/3)",
    "cos2":"cos(pos-4*PI/3)",
    "sin0":"sin(pos)",
    "sin1":"sin(pos-2*PI/3)",
    "sin2":"sin(pos-4*PI/3)",
    "Flux_d":"2/3*(Flux_A*cos0+Flux_B*cos1+Flux_C*cos2)",
    "Flux_q":"-2/3*(Flux_A*sin0+Flux_B*sin1+Flux_C*sin2)",
    "I_d":"2/3*(Current_A*cos0+Current_B*cos1+Current_C*cos2)",
    "I_q":"-2/3*(Current_A*sin0+Current_B*sin1+Current_C*sin2)",
    "Irms":"sqrt(I_d^2+I_q^2)/sqrt(2)",
    "ArmatureOhmicloss_DC":"3*Irms^2*R_phase",
    "Lad":"L(Phase_A,Phase_A)*cos0+L(Phase_A,Phase_B)*cos1+L(Phase_A,Phase_C)*cos2",
    "Laq":"L(Phase_A,Phase_A)*sin0+L(Phase_A,Phase_B)*sin1+L(Phase_A,Phase_C)*sin2",
    "Lbd":"L(Phase_B,Phase_A)*cos0+L(Phase_B,Phase_B)*cos1+L(Phase_B,Phase_C)*cos2",
    "Lbq":"L(Phase_B,Phase_A)*sin0+L(Phase_B,Phase_B)*sin1+L(Phase_B,Phase_C)*sin2",
    "Lcd":"L(Phase_C,Phase_A)*cos0+L(Phase_C,Phase_B)*cos1+L(Phase_C,Phase_C)*cos2",
    "Lcq":"L(Phase_C,Phase_A)*sin0+L(Phase_C,Phase_B)*sin1+L(Phase_C,Phase_C)*sin2",
    "L_d":"(Lad*cos0+Lbd*cos1+Lcd*cos2)*2/3",
    "L_q":"(Laq*sin0+Lbq*sin1+Lcq*sin2)*2/3",
    "OutputPower":"Moving1.Speed*Moving1.Torque",
    "Ui_A":"InducedVoltage(Phase_A)",
    "Ui_B":"InducedVoltage(Phase_B)",
    "Ui_C":"InducedVoltage(Phase_C)",
    "Ui_d":"2/3*(Ui_A*cos0+Ui_B*cos1+Ui_C*cos2)",
    "Ui_q":"-2/3*(Ui_A*sin0+Ui_B*sin1+Ui_C*sin2)",
    "U_A":"Ui_A+R_Phase*Current_A",
    "U_B":"Ui_B+R_Phase*Current_B",
    "U_C":"Ui_C+R_Phase*Current_C",
    "U_d":"2/3*(U_A*cos0+U_B*cos1+U_C*cos2)",
    "U_q":"-2/3*(U_A*sin0+U_B*sin1+U_C*sin2)",
}
#import sys  #ここでプログラムを強制終了させるための2行
#sys.exit()

#---------Create output variables for postprocessing----------------------
for k,v in output_vars.items():
    m2d.create_output_variable(k,v)

#----reportは全部飛ばす-----------
"""
#----------------Create reports----------------------------------
report_kwargs=dict(                         #このdict()もpythonの機能。ラベルを文字列ではなく、変数名として記録する方法。
    setup_sweep_name=m2d.nominal_sweep,     #setup_sweepの名称
    domain="Sweep",                         #transientのスイープ表現を表す
    primary_sweep_variable="Time",          #横軸は時間
    plot_type="Rectangular Plot"            #プロットのタイプ
)

reports=[           #これは(A,B)というタプルのリスト  タプルは、あとから中身を変更できない
    ("Moving1.Torque","TorquePlots"),
    (["U_A","U_B","U_C","Ui_A","Ui_B","Ui_C"],"PhaseVoltages"),
    (["CoreLoss","SolidLoss","ArmatureOhmicLoss_DC"],"Losses"),
    (["InputCurrent(Phase_A)","InputCurrent(Phase_B)","InputCurrent(Phase_C)"],"PhaseCurrents"),
    (["FluxLinkage(Phase_A)","FluxLinkage(Phase_B)","FluxLinkage(Phase_C)"],"PhaseFluxes"),
    (["I_d","I_q"],"Currents_dq"),
    (["Flux_d","Flux_q"],"Fluxes_dq"),
    (["Ui_d","Ui_q"],"InducedVoltages_dq"),
    (["U_d","U_q"],"Voltage_dq"),
    (["L(Phase_A,Phase_A)","L(Phase_B,Phase_B)","L(Phase_C,Phase_C)","L(Phase_A,Phase_B)","L(Phase_A,Phase_C)","L(Phase_B,Phase_C)"],"PhaseInductances"),
    (["L_d","L_q"],"Inductances_dq"),
    (["CoreLoss","CoreLoss(Stator)","CoreLoss(Rotor)"],"CoreLosses"),
    (["EddyCurrentLoss", "EddyCurrentLoss(Stator)", "EddyCurrentLoss(Rotor)"], "EddyCurrentLosses (Core)"),
    (["ExcessLoss", "ExcessLoss(Stator)", "ExcessLoss(Rotor)"], "ExcessLosses (Core)"),
    (["HysteresisLoss", "HysteresisLoss(Stator)", "HysteresisLoss(Rotor)"], "HysteresisLosses (Core)"),
    (["SolidLoss", "SolidLoss(IPM1)", "SolidLoss(IPM1_1)", "SolidLoss(OPM1)", "SolidLoss(OPM1_1)"], "SolidLoss"),
]

for expressions, plot_name in reports:
    m2d.post.create_report(expressions=expressions, plot_name=plot_name, **report_kwargs)   #ここでの**は、report_kwargsの辞書を展開せよとの指示になる
"""
#for i, obj in enumerate(object_list):
#    print(i, obj.name)
#import sys
#sys.exit()
#----------Analyze and save object--------------------
m2d.save_project()
m2d.analyze_setup(setup_name, use_auto_settings=False, cores=NUM_CORES)     #これが解析の実行


temp_results=[]
#---------------Get solution data-----------------
if sw_avg_torque or sw_torque_ripple or sw_efficiency:
    solutions=m2d.post.get_solution_data(           #rectangular plotのdatasetを取り出すコマンド
        expressions="Moving1.Torque",               #Moving1はm2d.assign_rotate_motion() でmaxwellが自動的につけた名前らしい
        setup_sweep_name=m2d.nominal_sweep,      #解析設定名の設定
        primary_sweep_variable="Time",  
        domain="Sweep",                         #TimeのdomainはSweep
    )
    #print(solutions.units_data)
    time_ns,torque=solutions.get_expression_data(formula="real")    #formulaはデータの形式　実数ということ  Nm
    if sw_avg_torque:
        avg_torque=np.mean(torque)                                      #output  平均トルク
        temp_results.append(("avg_torque(Nm)", avg_torque))
    if sw_torque_ripple:
        torque_ripple=(np.max(torque)-np.min(torque))/avg_torque        #output  トルクリプル
        temp_results.append(("torque_ripple", torque_ripple))
#----------Losses----------------------------------------------------
if sw_coreloss or sw_efficiency:
    solutions=m2d.post.get_solution_data(           #rectangular plotのdatasetを取り出すコマンド
        expressions="Coreloss",                 #Moving1はm2d.assign_rotate_motion() でmaxwellが自動的につけた名前らしい
        setup_sweep_name=m2d.nominal_sweep,      #解析設定名の設定
        primary_sweep_variable="Time",  
        domain="Sweep",                         #TimeのdomainはSweep
    )
    #print(solutions.units_data)
    time_ns,data=solutions.get_expression_data(formula="real")    #formulaはデータの形式　実数ということ
    coreloss=np.mean(data)/1000                                      #output  コアロス   mw->W
    temp_results.append(("coreloss(W)", coreloss))
if sw_statorloss:
    solutions=m2d.post.get_solution_data(           #rectangular plotのdatasetを取り出すコマンド
        expressions="Coreloss(Stator)",                 #Moving1はm2d.assign_rotate_motion() でmaxwellが自動的につけた名前らしい
        setup_sweep_name=m2d.nominal_sweep,      #解析設定名の設定
        primary_sweep_variable="Time",  
        domain="Sweep",                         #TimeのdomainはSweep
    )   
    #print(solutions.units_data)
    time_ns,data=solutions.get_expression_data(formula="real")    #formulaはデータの形式　実数ということ
    statorloss=np.mean(data)/1000                                      #output  コアロス   mw->W
    temp_results.append(("statorloss(W)", statorloss))
if sw_rotorloss:
    solutions=m2d.post.get_solution_data(           #rectangular plotのdatasetを取り出すコマンド
        expressions="Coreloss(Rotor)",                 #Moving1はm2d.assign_rotate_motion() でmaxwellが自動的につけた名前らしい
        setup_sweep_name=m2d.nominal_sweep,      #解析設定名の設定
        primary_sweep_variable="Time",  
        domain="Sweep",                         #TimeのdomainはSweep
    )
    #print(solutions.units_data)
    time_ns,data=solutions.get_expression_data(formula="real")    #formulaはデータの形式　実数ということ
    rotorloss=np.mean(data)/1000                                      #output  コアロス   mw->W
    temp_results.append(("rotorloss(W)", rotorloss))
if sw_magnetloss or sw_efficiency:
    solutions=m2d.post.get_solution_data(           #rectangular plotのdatasetを取り出すコマンド
        expressions="Solidloss",                 #Moving1はm2d.assign_rotate_motion() でmaxwellが自動的につけた名前らしい
        setup_sweep_name=m2d.nominal_sweep,      #解析設定名の設定
        primary_sweep_variable="Time",  
        domain="Sweep",                         #TimeのdomainはSweep
    )
    #print(solutions.units_data)
    time_ns,data=solutions.get_expression_data(formula="real")    #formulaはデータの形式　実数ということ
    magnetloss=np.mean(data)/1000                                      #output  磁石損失   mw->W
    temp_results.append(("magnetloss(W)", magnetloss))
if sw_copperloss or sw_efficiency:
    solutions=m2d.post.get_solution_data(           #rectangular plotのdatasetを取り出すコマンド
        expressions="Armatureohmicloss_DC",                 #Moving1はm2d.assign_rotate_motion() でmaxwellが自動的につけた名前らしい
        setup_sweep_name=m2d.nominal_sweep,      #解析設定名の設定
        primary_sweep_variable="Time",  
        domain="Sweep",                         #TimeのdomainはSweep
    )
    #print(solutions.units_data)
    time_ns,data=solutions.get_expression_data(formula="real")    #formulaはデータの形式　実数ということ
    copperloss=np.mean(data)/1000                                      #output  銅損   mw->W
    temp_results.append(("copperloss(W)", copperloss))
if sw_efficiency:
    efficiency=1/(1+(coreloss+copperloss+magnetloss)/(np.abs(avg_torque)*omega))
    temp_results.append(("efficiency", efficiency))
if sw_l_d:
    solutions=m2d.post.get_solution_data(           #rectangular plotのdatasetを取り出すコマンド
        expressions="L_d",                 #Moving1はm2d.assign_rotate_motion() でmaxwellが自動的につけた名前らしい
        setup_sweep_name=m2d.nominal_sweep,      #解析設定名の設定
        primary_sweep_variable="Time",  
        domain="Sweep",                         #TimeのdomainはSweep
    )
    #print(solutions.units_data)
    time_ns,data=solutions.get_expression_data(formula="real")    #formulaはデータの形式　実数ということ
    l_d=np.mean(data)/1000                                      #l_d  計算の係数は2/3を用いている nH->uH
    temp_results.append(("l_d(uH)", l_d))
if sw_l_q:
    solutions=m2d.post.get_solution_data(           #rectangular plotのdatasetを取り出すコマンド
        expressions="L_q",                 #Moving1はm2d.assign_rotate_motion() でmaxwellが自動的につけた名前らしい
        setup_sweep_name=m2d.nominal_sweep,      #解析設定名の設定
        primary_sweep_variable="Time",  
        domain="Sweep",                         #TimeのdomainはSweep
    )
    #print(solutions.units_data)
    time_ns,data=solutions.get_expression_data(formula="real")    #formulaはデータの形式　実数ということ
    l_q=np.mean(data)/1000                                      #l_d  計算の係数は2/3を用いている nH->uH
    temp_results.append(("l_q(uH)", l_q))
if sw_back_emf_peak or sw_back_emf_rms:
    solutions=m2d.post.get_solution_data(           #rectangular plotのdatasetを取り出すコマンド
        expressions="Ui_A",                 #
        setup_sweep_name=m2d.nominal_sweep,      #解析設定名の設定
        primary_sweep_variable="Time",  
        domain="Sweep",                         #TimeのdomainはSweep
    )
    #print(solutions.units_data)
    time_ns,data=solutions.get_expression_data(formula="real")    #formulaはデータの形式　実数ということ
    if sw_back_emf_peak:
        v_emf_peak=max(abs(v) for v in data)/1000
        temp_results.append(("back_emf_peak(v)", v_emf_peak))
    if sw_back_emf_rms:
        v_emf_rms=np.sqrt(np.mean(np.array(data)**2))/1000
        temp_results.append(("back_emf_rms(v)", v_emf_rms))
if sw_line_emf_peak:
    solutions2=m2d.post.get_solution_data(           #rectangular plotのdatasetを取り出すコマンド
        expressions="Ui_B",                 #
        setup_sweep_name=m2d.nominal_sweep,      #解析設定名の設定
        primary_sweep_variable="Time",  
        domain="Sweep",                         #TimeのdomainはSweep
    )
    #print(solutions.units_data)
    time_ns,data_b=solutions2.get_expression_data(formula="real")    #formulaはデータの形式　実数ということ
    vab=[a-b for a,b in zip(data,data_b)]
    vab_max=max(abs(v) for v in vab)/1000   #/1000はmv->Vへの変換
    temp_results.append(("line_emf_peak(v)", vab_max))


print("avg_torque=",avg_torque)
print("torque_ripple=",torque_ripple)
print("coreloss=",coreloss)
print("statorloss=",statorloss)
print("rotorloss=",rotorloss)
print("magnetloss=",magnetloss)
print("copperloss=",copperloss)
print("efficiency=",efficiency)
print("l_d=",l_d)
print("l_q=",l_q)
print("back_emf_peak=",v_emf_peak)
print("back_emf_rms=",v_emf_rms)
print("line_emf_peak=",vab_max)

if sw_stator_bmax_peak or sw_stator_bmax_avg:
    bmax_list = []

    for t in field_times:

        bmax = m2d.post.get_scalar_field_value(
            quantity="Mag_B",
            scalar_function="Maximum",
            object_name="Stator",
            object_type="surface",
            intrinsics={"Time": f"{t}s"},
        )

        bmax_list.append([t, bmax])
    for t,bmax in bmax_list:
        print(f"time={t:.6f}s, Bmax={bmax}")

    values=[x[1] for x in bmax_list]
    if sw_stator_bmax_peak:
        stator_bmax_peak=max(values)
        temp_results.append(("stator_bmax_peak(T)", stator_bmax_peak))
    if sw_stator_bmax_avg:
        stator_bmax_avg=sum(values)/len(values)
        temp_results.append(("stator_bmax_avg(T)", stator_bmax_avg))

if sw_stator_bmean_peak :
    bmean_list = []

    for t in field_times:

        bmean = m2d.post.get_scalar_field_value(
            quantity="Mag_B",
            scalar_function="Mean",
            object_name="Stator",
            object_type="surface",
            intrinsics={"Time": f"{t}s"},
        )


        bmean_list.append([t, bmean])
    for t,bmean in bmean_list:
        print(f"time={t:.6f}s, Bmean={bmean}")

    values=[x[1] for x in bmean_list]
    stator_bmean_peak=max(values)
    temp_results.append(("stator_bmean_peak(T)", stator_bmean_peak))
#    stator_bmean_avg=sum(values)/len(values)

def get_pm_results(m2d,objects,t):
#    vals1=[]
#    vals2=[]  
#    vals3=[]
#    vals4=[]
#    vals5=[]
    vals6=[]
    for obj in objects:
        vals6.append(
            m2d.post.get_scalar_field_value(
                quantity="Mag_H",
                scalar_function="Minimum",
                object_name=obj,
                object_type="surface",
                intrinsics={"Time":f"{t}s"},
            )
        )
    return min(vals6)

if sw_PM_H_min:
    #bmax_pm=[]
    #bmin_pm=[]
    #jmax_pm=[]
    #jmin_pm=[]
    #hmax_pm=[]
    hmin_pm=[]

    for t in field_times:

        results = get_pm_results(
            m2d,
            magnet_names,
            t
        )

    #    bmax_pm.append(results[0])
    #    bmin_pm.append(results[1])
    #    jmax_pm.append(results[2])
    #    jmin_pm.append(results[3])
    #    hmax_pm.append(results[4])
        hmin_pm.append(results)

    #max_pm_b=max(bmax_pm)
    #min_pm_b=min(bmin_pm)
    #max_pm_j=max(jmax_pm)
    #min_pm_j=min(jmin_pm)
    #max_pm_h=max(hmax_pm)
    min_pm_h=min(hmin_pm)
    temp_results.append(("PM_H_min(A/m)", min_pm_h))

    #print("max_pm_b=",max_pm_b)
    #print("min_pm_b=",min_pm_b)
    #print("max_pm_j=",max_pm_j)
    #print("min_pm_j=",min_pm_j)
    #print("max_pm_h=",max_pm_h)
    print("min_pm_h=",min_pm_h)

#---------結果のcsvへの書き込み------------------
analysis_results=[]
analysis_results.append({
    "theta_i(deg)":theta_i,
    "v_angle":v_angle,
    "im_depth(mm)":im_depth,
    "im_thick(mm)":im_thick,
    "im_length(mm)":im_length,
    "im_total_l(mm)":im_outer+im_inner,
    "im_inner(mm)":im_inner,
    "im_outer(mm)":im_outer,
    "dia_rotor(mm)":dia_rotor,
    "air_gap(mm)":air_gap,
    "model_length(mm)":model_length,
    "phase_i_peak(A)":ipeak,
    "rpm":rpm,
    "c_bridge(mm)":c_bridge,
    "turn number":nconductors,
    "layers":layers,
    "parallelpaths":parallelpaths,
    "r_phase(mohm)":r_phase,
    "coil_pitch":coilpitch,
    **dict(temp_results),
#    "avg_torque(Nm)":avg_torque,
#    "torque_ripple":torque_ripple,
#    "coreloss(W)":coreloss,
#    "statorloss(W)":statorloss,
#    "rotorloss(W)":rotorloss,
#    "magnetloss(W)":magnetloss,
#    "copperloss(W)":copperloss,
#    "efficiency":efficiency,
#    "back_emf_paek(v)":v_emf_peak,
#    "back_emf_rms(v)":v_emf_rms,
#    "line_emf_peak(v)":vab_max,
#    "l_d(uH)":l_d,
#    "l_q(uH)":l_q,
#    "stator_bmax_peak(T)":stator_bmax_peak,
#    "stator_bmax_avg(T)":stator_bmax_avg,
#    "stator_bmean_peak(T)":stator_bmean_peak,
#    "PM_H_min(A/m)":min_pm_h,
})
df_results=pd.DataFrame(analysis_results)       #dataframeはようするにスプレッドシート
df_results.to_csv(save_folder+"\\analysis_results.csv",index=False) #index=falseは。行番号を記入しないということ


"""
#-----------Export a report to a file-------------------
#m2d.post.export_report_to_file(output_dir=save_folder,plot_name="TorquePlots",extension=".csv")

#-----------Plot torque over the second quarter of the electric period--------------
ep_ns=m2d.variable_manager.design_variables["ElectricPeriod"].numeric_value*1e9     #ElectricPeriod:電気角360度の時間 x10^9
mask=(time_ns>=ep_ns/4)&(time_ns<=ep_ns/2) 

fig,ax=plt.subplots()
ax.plot(time_ns[mask],torque[mask],marker="o")
ax.set_xlabel("Time (ns)")
ax.set_ylabel("Torque (Nm)")
ax.set_title("Torque vs time (Quater to Half Period)")
"""
#-----------Save the project-------------------
m2d.save_project(Path(save_folder) / "PM_Motor.aedt")
#print(r"m2d.project_file=")
#print(m2d.project_file)
m2d.release_desktop()
#Wait 3 seconds to allow AEDT to shut down before cleaning the temporary directory.
time.sleep(3)

#-----------Cleam up------------------
#temp_folder.cleanup()

print(time.ctime())
t1=time.time()
print("exam time={:.3f} sec".format(t1-t0))