#---------20261123 ayaedt モーターチュートリアルを V字モーター化して、パラメトリックにしたコードを用いて、DOEを行う
#なかなかmaxwellが動かずに苦しんだが、maxwell内のマクロとはことなり、pyaedtのコードは、pythonの実行時の引きと落として渡す！！

import time
import queue
from datetime import timedelta
import sys
import subprocess   #ここからmaxwellをコールするためのライブラリ
import re           #文字列の操作
#import csv
import numpy as np
import pandas as pd
import tkinter as tk        #ダイアログボックスでの入力パラメータ入力のため
from tkinter import ttk
from PIL import Image,ImageTk
import threading
cancel_event = threading.Event()    #threading.Event()はスレッド間で共有するフラグ
progress_queue = queue.Queue()

from vfig_motor_cond_loader import load_conditions 


csv_path=r"C:\AEDT_temp\PM_SyncMot\DOE_w_dialog"
file_cond=r"motor_init_cond.csv"
file_doe_cond=r"motor_DOE_cond.csv"
file_items=r"motor_output_items.csv"

file_engine=r"PM_SyncMot_Vfigure_for_dlg.py"
file_result=r"DOE_vmot_result.csv"

def run_doe(dic_config, dic_output_items):
    start_time = time.monotonic()
    #------------------ここからがメインの処理---------------------------------
    DOE_result=[]

    theta_i_lim=[0,0]
    v_angle_lim=[0,0]           #磁石V字の片側角の大きさ
    pm_depth_lim=[0,0]
    pm_length_lim=[0,0]
    pm_thickness_lim=[0,0]

    theta_i_lim[0]=dic_config.get("theta_i_min")            #相電流の電気角位相
    theta_i_lim[1]=dic_config.get("theta_i_max")
    thetadev=dic_config.get("theta_i_div")
    ntheta=max(0,int((theta_i_lim[1]-theta_i_lim[0])/thetadev))+1
    theta_i_lim[1]=theta_i_lim[0]+thetadev*(ntheta-1)   #divで割り切れない場合に、最後の値を調整する

    v_angle_lim[0]=dic_config.get("v_angle_min")           #磁石V字の片側角の大きさ
    v_angle_lim[1]=dic_config.get("v_angle_max")
    vdiv=dic_config.get("v_angle_div")
    nv=max(0,int((v_angle_lim[1]-v_angle_lim[0])/vdiv))+1  #int()がないとfloatになってしまうので、int()でくくったほうが良い
    v_angle_lim[1]=v_angle_lim[0]+vdiv*(nv-1)   #divで割り切れない場合に、最後の値を調整する

    pm_depth_lim[0]=dic_config.get("depth_min")           #磁石中央位置の深さ　境界にぶつかると自動的に短くされるので、非対称な場合ありうる
    pm_depth_lim[1]=dic_config.get("depth_max")
    depdiv=dic_config.get("depth_div")
    ndep=max(0,int((pm_depth_lim[1]-pm_depth_lim[0])/depdiv))+1
    pm_depth_lim[1]=pm_depth_lim[0]+depdiv*(ndep-1)   #divで割り切れない場合に、最後の値を調整する

    pm_length_lim[0]=dic_config.get("im_length_min")           #磁石中央位置の深さ　境界にぶつかると自動的に短くされるので、非対称な場合ありうる
    pm_length_lim[1]=dic_config.get("im_length_max")
    lendiv=dic_config.get("im_length_div")
    nlen=max(0,int((pm_length_lim[1]-pm_length_lim[0])/lendiv))+1
    pm_length_lim[1]=pm_length_lim[0]+lendiv*(nlen-1)   #divで割り切れない場合に、最後の値を調整する

    pm_thickness_lim[0]=dic_config.get("im_thick_min")           #磁石中央位置の深さ　境界にぶつかると自動的に短くされるので、非対称な場合ありうる
    pm_thickness_lim[1]=dic_config.get("im_thick_max")
    thickdiv=dic_config.get("im_thick_div")
    nthick=max(0,int((pm_thickness_lim[1]-pm_thickness_lim[0])/thickdiv))+1
    pm_thickness_lim[1]=pm_thickness_lim[0]+thickdiv*(nthick-1)   #divで割り切れない場合に、最後の値を調整する

    total_cases = ntheta * nv * ndep * nlen * nthick
    completed_cases = 0
    progress_queue.put((
        "start",
        total_cases,
        start_time
    ))


    MAXWELL_CMD=r'"C:\Program Files\ANSYS Inc\v251\AnsysEM\ansysedt.exe" -RunScriptAndExit "{}"'

#    code_path=r"C:\Users\J0125789\OneDrive - Honda\ドキュメント\GTHEV\日程\CAE\pyansysについて\PM_syncmot\DOE_w_dialog\PM_SyncMot_Vfigure_for_dlg.py"
    code_path=csv_path+"\\"+file_engine
    #code_path=r"C:\AEDT_temp\PM_SyncMot\PM_SyncMot_Vfigure.py"
    data_folder=csv_path+"\\results"
    data_path=data_folder+r"\\analysis_results.csv"
 #   results_path=r"C:\Users\J0125789\OneDrive - Honda\ドキュメント\GTHEV\日程\CAE\pyansysについて\PM_syncmot\DOE_w_dialog\DOE_vmot_result.csv"
    results_path=csv_path+"\\"+file_result

    v_angle_list=np.linspace(v_angle_lim[0],v_angle_lim[1],nv)
    depth_list=np.linspace(pm_depth_lim[0],pm_depth_lim[1],ndep)
    length_list=np.linspace(pm_length_lim[0],pm_length_lim[1],nlen)
    thick_list=np.linspace(pm_thickness_lim[0],pm_thickness_lim[1],nthick)
    theta_list=np.linspace(theta_i_lim[0],theta_i_lim[1],ntheta)

    #結果を保存するリスト
    doe_results=[]      #ただのリスト

    for v_angle in v_angle_list:
        for pm_depth in depth_list:
            for pm_length in length_list:
                for pm_thick in thick_list:
                    for theta_i in theta_list:
                        #----------キャンセル確認----------
                        if cancel_event.is_set():
                            print("DOE canceled.")
                            # 取得済みの結果を保存
                            pd.DataFrame(doe_results).to_csv(
                                results_path,
                                index=False
                            )
                            progress_queue.put(("canceled",))
                            return
                        
                        #------------------pyaedtファイルのパラメータ書き換え-----------
                        with open(code_path,"r",encoding="UTF-8") as f: # "r"はread onlyといういみ
                            text=f.read()
                        text = re.sub(    r'csv_path\s*=\s*r?".*?"',    lambda m: f'csv_path = r"{csv_path}"',    text)   # ".*?"は終端が"で終わる最短文字列のこと ?で最短指定になるらしい
                        text = re.sub(    r'save_folder\s*=\s*r?".*?"',    """ save_folder = r"csv_path+'results'" """.strip(),    text)   # ".*?"は終端が"で終わる最短文字列のこと ?で最短指定になるらしい
                        
                        text=re.sub(r'v_angle\s*=\s*[0-9.eE+-]+',f'v_angle = {v_angle}',text)   # v_angle=をサーチして、その文を'v_angle = {v_angle}'に置き換える
                        text=re.sub(r'im_depth\s*=\s*[0-9.eE+-]+',f'im_depth = {pm_depth}',text)      # \s*は0個以上のスペースを表す　[0-9.eE+-]+は浮動小数点  fはfストリング
                        text=re.sub(r'im_length\s*=\s*[0-9.eE+-]+',f'im_length = {pm_length}',text)      # \s*は0個以上のスペースを表す　[0-9.eE+-]+は浮動小数点  fはfストリング
                        text=re.sub(r'im_thick\s*=\s*[0-9.eE+-]+',f'im_thick = {pm_thick}',text)      # \s*は0個以上のスペースを表す　[0-9.eE+-]+は浮動小数点  fはfストリング
                        text=re.sub(r'theta_i\s*=\s*[0-9.eE+-]+',f'theta_i = {theta_i}',text)      # \s*は0個以上のスペースを表す　[0-9.eE+-]+は浮動小数点  fはfストリング
                        #------DOEパラメタ以外もここで書き換える-----------------
                        text=re.sub(r'dia_rotor\s*=\s*[0-9.eE+-]+',f'dia_rotor = {dic_config["dia_rotor"]}',text)      # \s*は0個以上のスペースを表す　[0-9.eE+-]+は浮動小数点  fはfストリング
                        text=re.sub(r'air_gap\s*=\s*[0-9.eE+-]+',f'air_gap = {dic_config["air_gap"]}',text)      # \s*は0個以上のスペースを表す　[0-9.eE+-]+は浮動小数点  fはfストリング
                        text=re.sub(r'rpm\s*=\s*[0-9.eE+-]+',f'rpm = {dic_config["rpm"]}',text)      # \s*は0個以上のスペースを表す　[0-9.eE+-]+は浮動小数点  fはfストリング
                        text=re.sub(r'ipeak\s*=\s*[0-9.eE+-]+',f'ipeak = {dic_config["ipeak"]}',text)      # \s*は0個以上のスペースを表す　[0-9.eE+-]+は浮動小数点  fはfストリング
                        text=re.sub(r'model_length\s*=\s*[0-9.eE+-]+',f'model_length = {dic_config["model_length"]}',text)      # \s*は0個以上のスペースを表す　[0-9.eE+-]+は浮動小数点  fはfストリング
                        text=re.sub(r'c_bridge\s*=\s*[0-9.eE+-]+',f'c_bridge = {dic_config["c_bridge"]}',text)      # \s*は0個以上のスペースを表す　[0-9.eE+-]+は浮動小数点  fはfストリング
                        text=re.sub(r'nconductors\s*=\s*[0-9.eE+-]+',f'nconductors = {dic_config["nconductors"]}',text)      # \s*は0個以上のスペースを表す　[0-9.eE+-]+は浮動小数点  fはfストリング
                        text=re.sub(r'layers\s*=\s*[0-9.eE+-]+',f'layers = {dic_config["layers"]}',text)      # \s*は0個以上のスペースを表す　[0-9.eE+-]+は浮動小数点  fはfストリング
                        text=re.sub(r'parallelpaths\s*=\s*[0-9.eE+-]+',f'parallelpaths = {dic_config["parallelpaths"]}',text)      # \s*は0個以上のスペースを表す　[0-9.eE+-]+は浮動小数点  fはfストリング
                        text=re.sub(r'r_phase\s*=\s*[0-9.eE+-]+',f'r_phase = {dic_config["r_phase"]}',text)      # \s*は0個以上のスペースを表す　[0-9.eE+-]+は浮動小数点  fはfストリング
                        text=re.sub(r'coilpitch\s*=\s*[0-9.eE+-]+',f'coilpitch = {dic_config["coilpitch"]}',text)      # \s*は0個以上のスペースを表す　[0-9.eE+-]+は浮動小数点  fはfストリング


                        #-------output swichesの書き換え-------------------
                        for key, value in dic_output_items.items():
                            text=re.sub(rf'sw_{key}\s*=\s*[0-9.eE+-]+',f'sw_{key} = {value}',text)      # \s*は0個以上のスペースを表す　[0-9.eE+-]+は浮動小数点  fはfストリング   最初から整数にはvalue.get()の.get()は不要                     


                        #20261219 固定のパラメータも、mot_init_cond.csvの値で書き換える
                        text=re.sub(r'diashaft\s*=\s*[0-9.eE+-]+',f'diashaft = {dic_config["diashaft"]}',text)      # \s*は0個以上のスペースを表す　[0-9.eE+-]+は浮動小数点  fはfストリング
                        text=re.sub(r'slotnumber\s*=\s*[0-9.eE+-]+',f'slotnumber = {dic_config["slotnumber"]}',text)      # \s*は0個以上のスペースを表す　[0-9.eE+-]+は浮動小数点  fはfストリング
                        text=re.sub(r'statorthick\s*=\s*[0-9.eE+-]+',f'statorthick = {dic_config["statorthick"]}',text)      # \s*は0個以上のスペースを表す　[0-9.eE+-]+は浮動小数点  fはfストリング
                        text=re.sub(r'numpoles\s*=\s*[0-9.eE+-]+',f'numpoles = {dic_config["numpoles"]}',text)      # \s*は0個以上のスペースを表す　[0-9.eE+-]+は浮動小数点  fはfストリング
                        text=re.sub(r's_bridge\s*=\s*[0-9.eE+-]+',f's_bridge = {dic_config["s_bridge"]}',text)      # \s*は0個以上のスペースを表す　[0-9.eE+-]+は浮動小数点  fはfストリング
                        text=re.sub(r'o_bridge\s*=\s*[0-9.eE+-]+',f'o_bridge = {dic_config["o_bridge"]}',text)      # \s*は0個以上のスペースを表す　[0-9.eE+-]+は浮動小数点  fはfストリング
                        text=re.sub(r'coil_edge_short\s*=\s*[0-9.eE+-]+',f'coil_edge_short = {dic_config["coil_edge_short"]}',text)      # \s*は0個以上のスペースを表す　[0-9.eE+-]+は浮動小数点  fはfストリング
                        text=re.sub(r'coil_edge_long\s*=\s*[0-9.eE+-]+',f'coil_edge_long = {dic_config["coil_edge_long"]}',text)      # \s*は0個以上のスペースを表す　[0-9.eE+-]+は浮動小数点  fはfストリング
                        text=re.sub(r'wdgext_f\s*=\s*[0-9.eE+-]+',f'wdgext_f = {dic_config["wdgext_f"]}',text)      # \s*は0個以上のスペースを表す　[0-9.eE+-]+は浮動小数点  fはfストリング
                        text=re.sub(r'coil_setback\s*=\s*[0-9.eE+-]+',f'coil_setback = {dic_config["coil_setback"]}',text)      # \s*は0個以上のスペースを表す　[0-9.eE+-]+は浮動小数点  fはfストリング
                        text=re.sub(r'Hs0\s*=\s*[0-9.eE+-]+',f'Hs0 = {dic_config["Hs0"]}',text)      # \s*は0個以上のスペースを表す　[0-9.eE+-]+は浮動小数点  fはfストリング
                        text=re.sub(r'Hs1\s*=\s*[0-9.eE+-]+',f'Hs1 = {dic_config["Hs1"]}',text)      # \s*は0個以上のスペースを表す　[0-9.eE+-]+は浮動小数点  fはfストリング
                        text=re.sub(r'Hs01\s*=\s*[0-9.eE+-]+',f'Hs01 = {dic_config["Hs01"]}',text)      # \s*は0個以上のスペースを表す　[0-9.eE+-]+は浮動小数点  fはfストリング
                        text=re.sub(r'Hs2\s*=\s*[0-9.eE+-]+',f'Hs2 = {dic_config["Hs2"]}',text)      # \s*は0個以上のスペースを表す　[0-9.eE+-]+は浮動小数点  fはfストリング
                        text=re.sub(r'Bs0\s*=\s*[0-9.eE+-]+',f'Bs0 = {dic_config["Bs0"]}',text)      # \s*は0個以上のスペースを表す　[0-9.eE+-]+は浮動小数点  fはfストリング
                        text=re.sub(r'Bs1\s*=\s*[0-9.eE+-]+',f'Bs1 = {dic_config["Bs1"]}',text)      # \s*は0個以上のスペースを表す　[0-9.eE+-]+は浮動小数点  fはfストリング
                        text=re.sub(r'Bs2\s*=\s*[0-9.eE+-]+',f'Bs2 = {dic_config["Bs2"]}',text)      # \s*は0個以上のスペースを表す　[0-9.eE+-]+は浮動小数点  fはfストリング
                        text=re.sub(r'Rs\s*=\s*[0-9.eE+-]+',f'Rs = {dic_config["Rs"]}',text)      # \s*は0個以上のスペースを表す　[0-9.eE+-]+は浮動小数点  fはfストリング
                        #mesh setting
                        text=re.sub(r'mesh_coils\s*=\s*[0-9.eE+-]+',f'mesh_coils = {dic_config["mesh_coils"]}',text)      # \s*は0個以上のスペースを表す　[0-9.eE+-]+は浮動小数点  fはfストリング
                        text=re.sub(r'mesh_stator\s*=\s*[0-9.eE+-]+',f'mesh_stator = {dic_config["mesh_stator"]}',text)      # \s*は0個以上のスペースを表す　[0-9.eE+-]+は浮動小数点  fはfストリング
                        text=re.sub(r'mesh_rotor\s*=\s*[0-9.eE+-]+',f'mesh_rotor = {dic_config["mesh_rotor"]}',text)      # \s*は0個以上のスペースを表す　[0-9.eE+-]+は浮動小数点  fはfストリング

                        #--------実行するコードの書き換え---------------------------------
                        with open(code_path,"w",encoding="UTF-8") as f:
                            f.write(text)
                        #-----------Maxwellを実行---------------------
                        #cmd=MAXWELL_CMD.format(code_path)
                        cmd = (
                        r'"c:\Users\J0125789\venvs\ansys310\Scripts\python.exe" '
                            f'"{code_path}"'
                        )
                        subprocess.run(cmd)
#                       ret = subprocess.run(
#                           cmd,
#                           shell=True,
#                           capture_output=True,
#                           text=True
#                       )
#                       print(ret.returncode)
#                       print(ret.stdout)
#                       print(ret.stderr)

                        #--------Maxwellの結果テキストを読み込む--------
                        try:
                            df=pd.read_csv(data_path)          #dfはDataFrame  表計算のデータ
                            result=df.iloc[0].to_dict()     #これはdf.columnも読み込んでくれるらしい。iloc[0]はデータの最初の行  resultはdict 辞書
                            #--------リストに1データ追加------------------
                            doe_results.append(result)          #リストに、辞書を追加する。表題とデーターのセットが追加されていく
                            pd.DataFrame(doe_results).to_csv(results_path,index=False)
                        except Exception as e:
                            print(f"Error " f"v_anvgle={v_angle} " f"pm_depth={pm_depth} " f"pm_length={pm_length} " f"pm_thickness={pm_thick} " f"theta_i={theta_i}") 
                            print(e)

                        #----------進捗通知----------------
                        completed_cases += 1

                        elapsed = time.monotonic() - start_time

                        average_time = elapsed / completed_cases

                        remaining_time = (
                            total_cases - completed_cases
                        ) * average_time

                        progress_queue.put((
                            "progress",
                            completed_cases,
                            total_cases,
                            elapsed,
                            average_time,
                            remaining_time
                        ))
    progress_queue.put(("completed",))

    #データの保存
    pd.DataFrame(doe_results).to_csv(results_path,index=False)      #doe_resultsをDataFrameにして、csvとして書き込む　index=Falseは、行番号は書き込まないの意味

#----------DOE条件の設定dialog---------------------------------------------
def get_conditions(dic_config,dic_output_items):     #ここではからなず引数に使う辞書dic_configを入れねばならない
    #進捗表示用の変数
    doe_running=False
    total_cases_gui = 0
    completed_cases_gui = 0
    start_time_gui = None
    average_time_gui = 0

    confirmed=False #confirmedはここで作った関数ローカルの変数 Falseだと、そのままwindowが閉じられたことを呼び出し側に知らせる
    #----------------計算実行中のdialog入力無効化----------------------------
    def set_running_state(running):

        state = "disabled" if running else "normal"

        # Entryをまとめて無効化
        for widget in window.winfo_children():
            if isinstance(widget, tk.Entry):
                widget.config(state=state)

        # Checkbuttonを無効化
        for widget in output_checkbuttons:
            widget.config(state=state)

        # Startボタンを無効化
        button_start.config(state=state)

        # Cancelボタンは常に有効
        button_cancel.config(state="normal")

    def update_progress():

        nonlocal doe_running

        nonlocal total_cases_gui
        nonlocal completed_cases_gui
        nonlocal start_time_gui
        nonlocal average_time_gui

        try:
            while True:

                message = progress_queue.get_nowait()

                if message[0] == "start":

                    total_cases_gui = message[1]
                    start_time_gui = message[2]

                    progress_label.config(
                        text=(
                            f"Progress: "
                            f"{completed_cases_gui} / "
                            f"{total_cases_gui}"
                        )
                    )

                    progress_bar["maximum"] = max(
                        total_cases_gui, 1
                    )

                    progress_bar["value"] = 0

                elif message[0] == "progress":

                    completed_cases_gui = message[1]
                    total_cases_gui = message[2]
                    elapsed = message[3]
                    average_time_gui = message[4]
                    remaining = message[5]

                    progress_bar["value"] = completed_cases_gui

                    progress_label.config(
                        text=(
                            f"Progress: "
                            f"{completed_cases_gui} / "
                            f"{total_cases_gui}"
                        )
                    )

                    average_label.config(
                        text=(
                            f"Average time: "
                            f"{str(timedelta(seconds=int(average_time_gui)))}"
                        )
                    )

                    remaining_label.config(
                        text=(
                            f"Remaining time: "
                            f"{str(timedelta(seconds=int(remaining)))}"
                        )
                    )
                elif message[0] == "canceled":

                    progress_label.config(
                        text="DOE Canceled"
                    )
                    start_time_gui = None  # ここに追加
                    doe_running=False

                elif message[0] == "completed":

                    progress_label.config(
                        text="DOE Completed"
                    
                    )
                    start_time_gui = None  # ここに追加
                    doe_running=False

        except queue.Empty:
            pass

        #----------経過時間の更新-----------
        if start_time_gui is not None:

            elapsed = time.monotonic() - start_time_gui

            elapsed_label.config(
                text=(
                    f"Elapsed time: "
                    f"{str(timedelta(seconds=int(elapsed)))}"
                )
            )

        window.after(500, update_progress)

    def start_simulation():

        nonlocal confirmed  #ローカル変数でない。上の変数を使うという宣言
        nonlocal doe_running

        dic_config["theta_i_min"]=float(entry_theta_i_min.get())
        dic_config["theta_i_max"]=float(entry_theta_i_max.get())
        dic_config["theta_i_div"]=float(entry_theta_i_div.get())
        dic_config["v_angle_min"]=float(entry_v_angle_min.get())
        dic_config["v_angle_max"]=float(entry_v_angle_max.get())
        dic_config["v_angle_div"]=float(entry_v_angle_div.get())
        dic_config["depth_min"]=float(entry_depth_min.get())
        dic_config["depth_max"]=float(entry_depth_max.get())
        dic_config["depth_div"]=float(entry_depth_div.get())
        dic_config["im_length_min"]=float(entry_im_length_min.get())
        dic_config["im_length_max"]=float(entry_im_length_max.get())
        dic_config["im_length_div"]=float(entry_im_length_div.get())
        dic_config["im_thick_min"]=float(entry_im_thick_min.get())
        dic_config["im_thick_max"]=float(entry_im_thick_max.get())
        dic_config["im_thick_div"]=float(entry_im_thick_div.get())
        dic_config["dia_rotor"]=float(entry_dia_rotor.get())
        dic_config["air_gap"]=float(entry_air_gap.get())
        dic_config["diashaft"]=dic_config["diashaft"]
        dic_config["slotnumber"]=dic_config["slotnumber"]
        dic_config["numpoles"]=dic_config["numpoles"]
        dic_config["model_length"]=float(entry_model_length.get())
        dic_config["ipeak"]=float(entry_ipeak.get())
        dic_config["rpm"]=float(entry_rpm.get())
        dic_config["c_bridge"]=float(entry_c_bridge.get())
        dic_config["s_bridge"]=dic_config["s_bridge"]
        dic_config["o_bridge"]=dic_config["o_bridge"]
        dic_config["Hs0"]=dic_config["Hs0"]
        dic_config["Hs1"]=dic_config["Hs1"]
        dic_config["Hs01"]=dic_config["Hs01"]
        dic_config["Bs0"]=dic_config["Bs0"]
        dic_config["Bs1"]=dic_config["Bs1"]
        dic_config["Bs2"]=dic_config["Bs2"]
        dic_config["Rs"]=dic_config["Rs"]
        dic_config["nconductors"]=int(entry_nconductors.get())
        dic_config["layers"]=int(entry_layers.get())
        dic_config["parallelpaths"]=int(entry_parallelpaths.get())
        dic_config["r_phase"]=float(entry_r_phase.get())
        dic_config["wdgext_f"]=dic_config["wdgext_f"]
        dic_config["coilpitch"]=int(entry_coilpitch.get())
        dic_config["coil_setback"]=dic_config["coil_setback"]
        dic_config["coil_edge_short"]=dic_config["coil_edge_short"]
        dic_config["coil_edge_long"]=dic_config["coil_edge_long"]

        #----------出力アイテムの設定----------------------------
        for key, value in dic_output_items.items():
            dic_output_items[key]=int(entry_output_items[key].get())

        confirmed=True  #正しく終了した場合には、False->Trueに変更する！
#        window.destroy()       #20261213 ここでは、経過を表示させるためにwindowは閉じない。

        set_running_state(True)
        doe_running=True

        #-----------条件の書き込み------------------
        doe_cond_file=csv_path+"\\"+file_doe_cond
        pd.DataFrame(dic_output_items.items()).to_csv(items_file,index=False,header=False)     #1列見出し、１列値の辞書は、.items()でそのままペアでcsvの各行として書き込める 20261213
        pd.DataFrame(dic_config.items()).to_csv(doe_cond_file,index=False,header=False)     #1列見出し、１列値の辞書は、.items()でそのままペアでcsvの各行として書き込める 20261213
        print(dic_config)

        #----------入力禁止--------------------
        set_running_state(True)

        #----------キャンセルフラグ初期化-------
        cancel_event.clear()


        worker = threading.Thread(
            target=run_doe,
            args=(dic_config.copy(), dic_output_items.copy()),      #copy()を使うことで、DOE実行中に変更されても影響をうけなくなる
            daemon=True         #別の独立スレッドで走らせるということ
        )

        worker.start()

    def cancel():    #windowがそのまま閉じられた場合の関数
        if doe_running:
            # DOE実行中
            cancel_simulation()
        else:
            # DOE開始前、または終了後
            window.destroy()
#        if button_start["state"] == "disabled":
#            # DOE実行中
#            cancel_simulation()
            
#            window.destroy()    #そのままwindowを消滅させている。confirmedはFalseのまま
#        else:
#            # DOE開始前
#            window.destroy()    #そのままwindowを消滅させている。confirmedはFalseのまま

    def cancel_simulation():
        nonlocal confirmed
        confirmed=False
        cancel_event.set()

        button_cancel.config(
            text="Stopping...",
            state="disabled"
        )

        print("DOE cancellation requested.")
        #window.destroy()  #windowは保持したままにする


   #conditions={}

    window=tk.Tk()
    window.title("V figure PMSM DOE condition")
    window.geometry("750x650") #windowの幅を指定

    #xボタンを押したときもcancel()を実行
    window.protocol("WM_DELETE_WINDOW",cancel)  #mainloop()の前に指定しておく　windowが消されたらcancel()

    tk.Label(window,text="max").grid(row=0,column=1)
    tk.Label(window,text="min").grid(row=0,column=2)
    tk.Label(window,text="div").grid(row=0,column=3)
    tk.Label(window,text="elec pahse ang").grid(row=1,column=0)
    entry_theta_i_max=tk.Entry(window,justify="center")            #tk.Entryはテキストボックス
    entry_theta_i_max.insert(0,str(float(dic_config["theta_i_max"])))
    entry_theta_i_max.grid(row=1,column=1)
    entry_theta_i_min=tk.Entry(window,justify="center")            #tk.Entryはテキストボックス
    entry_theta_i_min.insert(0,str(float(dic_config["theta_i_min"])))
    entry_theta_i_min.grid(row=1,column=2)
    entry_theta_i_div=tk.Entry(window,justify="center")            #tk.Entryはテキストボックス
    entry_theta_i_div.insert(0,str(float(dic_config["theta_i_div"])))
    entry_theta_i_div.grid(row=1,column=3)
    tk.Label(window,text="v_angle(half)").grid(row=2,column=0)
    entry_v_angle_max=tk.Entry(window,justify="center")            #tk.Entryはテキストボックス
    entry_v_angle_max.insert(0,str(float(dic_config["v_angle_max"])))
    entry_v_angle_max.grid(row=2,column=1)
    entry_v_angle_min=tk.Entry(window,justify="center")            #tk.Entryはテキストボックス
    entry_v_angle_min.insert(0,str(float(dic_config["v_angle_min"])))
    entry_v_angle_min.grid(row=2,column=2)
    entry_v_angle_div=tk.Entry(window,justify="center")            #tk.Entryはテキストボックス
    entry_v_angle_div.insert(0,str(float(dic_config["v_angle_div"])))
    entry_v_angle_div.grid(row=2,column=3)
    tk.Label(window,text="pm_depth (mm)").grid(row=3,column=0)
    entry_depth_max=tk.Entry(window,justify="center")            #tk.Entryはテキストボックス
    entry_depth_max.insert(0,str(float(dic_config["depth_max"])))
    entry_depth_max.grid(row=3,column=1)
    entry_depth_min=tk.Entry(window,justify="center")            #tk.Entryはテキストボックス
    entry_depth_min.insert(0,str(float(dic_config["depth_min"])))
    entry_depth_min.grid(row=3,column=2)
    entry_depth_div=tk.Entry(window,justify="center")            #tk.Entryはテキストボックス
    entry_depth_div.insert(0,str(float(dic_config["depth_div"])))
    entry_depth_div.grid(row=3,column=3)
    tk.Label(window,text="pm_length (mm)").grid(row=4,column=0)
    entry_im_length_max=tk.Entry(window,justify="center")            #tk.Entryはテキストボックス
    entry_im_length_max.insert(0,str(float(dic_config["im_length_max"])))
    entry_im_length_max.grid(row=4,column=1)
    entry_im_length_min=tk.Entry(window,justify="center")            #tk.Entryはテキストボックス
    entry_im_length_min.insert(0,str(float(dic_config["im_length_min"])))
    entry_im_length_min.grid(row=4,column=2)
    entry_im_length_div=tk.Entry(window,justify="center")            #tk.Entryはテキストボックス
    entry_im_length_div.insert(0,str(float(dic_config["im_length_div"])))
    entry_im_length_div.grid(row=4,column=3)
    tk.Label(window,text="pm_thickness (mm)").grid(row=5,column=0)
    entry_im_thick_max=tk.Entry(window,justify="center")            #tk.Entryはテキストボックス
    entry_im_thick_max.insert(0,str(float(dic_config["im_thick_max"])))
    entry_im_thick_max.grid(row=5,column=1)
    entry_im_thick_min=tk.Entry(window,justify="center")            #tk.Entryはテキストボックス
    entry_im_thick_min.insert(0,str(float(dic_config["im_thick_min"])))
    entry_im_thick_min.grid(row=5,column=2)
    entry_im_thick_div=tk.Entry(window,justify="center")            #tk.Entryはテキストボックス
    entry_im_thick_div.insert(0,str(float(dic_config["im_thick_div"])))
    entry_im_thick_div.grid(row=5,column=3)
    tk.Label(window,text="dia_rotor (mm)").grid(row=6,column=0)
    entry_dia_rotor=tk.Entry(window,justify="center")            #tk.Entryはテキストボックス
    entry_dia_rotor.insert(0,str(float(dic_config["dia_rotor"])))
    entry_dia_rotor.grid(row=6,column=1)
    tk.Label(window,text="air_gap (mm)").grid(row=7,column=0)
    entry_air_gap=tk.Entry(window,justify="center")            #tk.Entryはテキストボックス
    entry_air_gap.insert(0,str(float(dic_config["air_gap"])))
    entry_air_gap.grid(row=7,column=1)
    tk.Label(window,text="dia_shaft (mm)").grid(row=8,column=0)
    tk.Label(window,text=str(float(dic_config["diashaft"]))).grid(row=8,column=1)
    tk.Label(window,text="slotnumber").grid(row=9,column=0)
    tk.Label(window,text=str(int(dic_config["slotnumber"]))).grid(row=9,column=1)
    tk.Label(window,text="numpoles").grid(row=10,column=0)
    tk.Label(window,text=str(int(dic_config["numpoles"]))).grid(row=10,column=1)
    tk.Label(window,text="model_length (mm)").grid(row=11,column=0)
    entry_model_length=tk.Entry(window,justify="center")            #tk.Entryはテキストボックス
    entry_model_length.insert(0,str(float(dic_config["model_length"])))
    entry_model_length.grid(row=11,column=1)
    tk.Label(window,text="phase_i_peak (A)").grid(row=12,column=0)
    entry_ipeak=tk.Entry(window,justify="center")            #tk.Entryはテキストボックス
    entry_ipeak.insert(0,str(float(dic_config["ipeak"])))
    entry_ipeak.grid(row=12,column=1)
    tk.Label(window,text="rpm").grid(row=13,column=0)
    entry_rpm=tk.Entry(window,justify="center")            #tk.Entryはテキストボックス
    entry_rpm.insert(0,str(float(dic_config["rpm"])))
    entry_rpm.grid(row=13,column=1)
    tk.Label(window,text="c_bridge (mm)").grid(row=14,column=0)
    entry_c_bridge=tk.Entry(window,justify="center")            #tk.Entryはテキストボックス
    entry_c_bridge.insert(0,str(float(dic_config["c_bridge"])))
    entry_c_bridge.grid(row=14,column=1)
    tk.Label(window,text="s_bridge (mm)").grid(row=15,column=0)
    tk.Label(window,text=str(float(dic_config["s_bridge"]))).grid(row=15,column=1)
    tk.Label(window,text="o_bridge (mm)").grid(row=16,column=0)
    tk.Label(window,text=str(float(dic_config["o_bridge"]))).grid(row=16,column=1)
#    tk.Label(window,text="Hs0").grid(row=17,column=0)
#    tk.Label(window,text=str(float(dic_config["Hs0"]))).grid(row=17,column=1)
#    tk.Label(window,text="Hs1").grid(row=18,column=0)
#    tk.Label(window,text=str(float(dic_config["Hs1"]))).grid(row=18,column=1)
#    tk.Label(window,text="Hs01").grid(row=19,column=0)
#    tk.Label(window,text=str(float(dic_config["Hs01"]))).grid(row=19,column=1)
#    tk.Label(window,text="Hs2").grid(row=20,column=0)
#    tk.Label(window,text=str(float(dic_config["Hs2"]))).grid(row=20,column=1)
#    tk.Label(window,text="Bs0").grid(row=21,column=0)
#    tk.Label(window,text=str(float(dic_config["Bs0"]))).grid(row=21,column=1)
#    tk.Label(window,text="Bs1").grid(row=22,column=0)
#    tk.Label(window,text=str(float(dic_config["Bs1"]))).grid(row=22,column=1)
#    tk.Label(window,text="Bs2").grid(row=23,column=0)
#    tk.Label(window,text=str(float(dic_config["Bs2"]))).grid(row=23,column=1)
#    tk.Label(window,text="Rs").grid(row=23,column=0)
#    tk.Label(window,text=str(float(dic_config["Rs"]))).grid(row=24,column=1)
    tk.Label(window,text="turn number").grid(row=17,column=0)
    entry_nconductors=tk.Entry(window,justify="center")            #tk.Entryはテキストボックス
    entry_nconductors.insert(0,str(int(dic_config["nconductors"])))
    entry_nconductors.grid(row=17,column=1)
    tk.Label(window,text="layers").grid(row=18,column=0)
    entry_layers=tk.Entry(window,justify="center")            #tk.Entryはテキストボックス
    entry_layers.insert(0,str(int(dic_config["layers"])))
    entry_layers.grid(row=18,column=1)
    tk.Label(window,text="parallelpaths").grid(row=19,column=0)
    entry_parallelpaths=tk.Entry(window,justify="center")            #tk.Entryはテキストボックス
    entry_parallelpaths.insert(0,str(int(dic_config["parallelpaths"])))
    entry_parallelpaths.grid(row=19,column=1)
    tk.Label(window,text="r_phase (mohm)").grid(row=20,column=0)
    entry_r_phase=tk.Entry(window,justify="center")            #tk.Entryはテキストボックス
    entry_r_phase.insert(0,str(float(dic_config["r_phase"])))
    entry_r_phase.grid(row=20,column=1)
#    tk.Label(window,text="wdgext_f").grid(row=28,column=0)
#    tk.Label(window,text=str(float(dic_config["wdgext_f"]))).grid(row=28,column=1)
    tk.Label(window,text="coil_pitch").grid(row=21,column=0)
    entry_coilpitch=tk.Entry(window,justify="center")            #tk.Entryはテキストボックス
    entry_coilpitch.insert(0,str(int(dic_config["coilpitch"])))
    entry_coilpitch.grid(row=21,column=1)
#    tk.Label(window,text="coil_setback").grid(row=30,column=0)
#    tk.Label(window,text=str(float(dic_config["coil_setback"]))).grid(row=30,column=1)
    tk.Label(window,text="coil_edge_short (mm)").grid(row=22,column=0)
    tk.Label(window,text=str(float(dic_config["coil_edge_short"]))).grid(row=22,column=1)
    tk.Label(window,text="coil_edge_long (mm)").grid(row=23,column=0)
    tk.Label(window,text=str(float(dic_config["coil_edge_long"]))).grid(row=23,column=1)

    #-----条件の選択欄をここに記載------------
    tk.Label(window,text=str("Output Items")).grid(row=0,column=5)
    entry_output_items = {}
    output_checkbuttons=[]    #追加
    for key, value in dic_output_items.items():
#        print(key,value)
        tk.Label(window,text=key).grid(row=list(dic_output_items.keys()).index(key)+1,column=5)
        var=tk.IntVar(value=value)  #IntVarは整数の変数をtkinterで扱うためのもの
        chk = tk.Checkbutton(window,variable=var,justify="center")
        #chk.insert(0, str(value))
        chk.grid(row=list(dic_output_items.keys()).index(key)+1,column=6)

        entry_output_items[key] = var
        output_checkbuttons.append(chk)  # 追加


    ttk.Separator(window,orient="vertical").grid(
        row=0,column=4,rowspan=18,sticky="ns",padx=20
    )

    button_start=tk.Button(
        window,
        text="start simulation",
        command=start_simulation
    )
    button_start.grid(row=25,column=1,columnspan=1,rowspan=2,pady=(20,0))       #こういう持ち方にしないとエラーが生じる

    button_cancel=tk.Button(
        window,
        text="Cancel",
        command=cancel_simulation
    )
    button_cancel.grid(row=25,column=2,columnspan=1,rowspan=2,pady=(20,0))

    #-----------------
    # パラメータ説明図
    #-----------------
    image=Image.open(csv_path+"\\parameters.png")
    #画像サイスの変更
    image=image.resize((280,220))
    photo=ImageTk.PhotoImage(image)
    label_image=tk.Label(window,image=photo)
    label_image.image=photo #画像が消えないように保持
    #label_image.pack(pady=10)   #これはだめだった。gridとpackは併用できず?
    label_image.grid(
        row=0,
        column=2,
        rowspan=23,  #画像に割り当てるサイズ
        columnspan=2,
        padx=(5,0),
        pady=(60,0)
    )

    #----------進捗表示--------------------

    progress_label = tk.Label(
        window,
        text="Progress: 0 / 0"
    )
    progress_label.grid(
        row=18, column=2, columnspan=1
    )

    progress_bar = ttk.Progressbar(
        window,
        orient="horizontal",
        length=450,
        mode="determinate"
    )
    progress_bar.grid(
        row=19, column=2, columnspan=4,
        padx=10,pady=5
    )

    elapsed_label = tk.Label(
        window,
        text="Elapsed time: 00:00:00"
    )
    elapsed_label.grid(
        row=20, column=2, columnspan=1
    )

    average_label = tk.Label(
        window,
        text="Average time: --"
    )
    average_label.grid(
        row=21, column=2, columnspan=1
    )

    remaining_label = tk.Label(
        window,
        text="Remaining time: --"
    )
    remaining_label.grid(
        row=22, column=2, columnspan=1
    )

    # 進捗監視を開始
    window.after(500, update_progress)

    window.mainloop()

    if not confirmed:   #キャンセルの場合
        return None

    return dic_config,dic_output_items
#-------------DOE条件の設定dialogここまで---------------------------------------------





#-------メイン処理--------------------------------
input_file=csv_path+"\\"+file_cond
#doe_cond_file=csv_path+"\\"+file_doe_cond
items_file=csv_path+"\\"+file_items

dic_config,dic_output_items=load_conditions(input_file,items_file)      

result=get_conditions(dic_config,dic_output_items)
if result==None :
#    dic_config,dic_output_items=load_conditions(input_file,items_file)
    print("DOE condition dialog was canceled. Exit the program.")   
    sys.exit()

dic_config,dic_output_items= result
