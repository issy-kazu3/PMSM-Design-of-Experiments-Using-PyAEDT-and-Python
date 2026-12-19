#20261208 by kazu3issy

import pandas as pd

def convert(value):             #数値人変換する
    try:
        return int(value)
    except:
        pass

    try:
        return float(value)
    except:
        pass

    return value

def load_conditions(csv_path,cond_path):
#    df=pd.read_csv(csv_path,header=None,index_col=0)    #header=Noneは先頭行がcolumns(表題)でないことを指示している index_col=0は数字列も不要で、df.indexを最初の列(=0)にしないさという指示
#    config={}       #より慎重に、項目の文字列のスペースなどを取り除く　まずは空の辞書を定義
#    for k,v in df[1].to_dict().items():      #df[1].to_dict()で、辞書化を指定していて、items()は1項目ごと取り出す関数 df.indexはすでに上で示すようにdf[0]となっている
#        config[k.strip()]=v                 #.strip()は、kという文字列から文字列の両端のスペースを取り除く vが数値
#    return config                           #configという辞書を関数の戻り値とする
    config={}
    with open(csv_path) as f:
        for line in f:
            if not line.strip():
                continue    #空行なら読み飛ばし
            if line.startswith("#"):
                continue
            result=[x.strip() for x in line.split(",")]
            #print(result)
            #--------------DOE conditions-----------------
            if result[0]=="theta_i":
                config["theta_i_max"]=float(result[1])
                config["theta_i_min"]=float(result[2])
                config["theta_i_div"]=float(result[3])
            elif result[0]=="v_angle":
                config["v_angle_max"]=float(result[1])
                config["v_angle_min"]=float(result[2])
                config["v_angle_div"]=float(result[3])
            elif result[0]=="depth":
                config["depth_max"]=float(result[1])
                config["depth_min"]=float(result[2])
                config["depth_div"]=float(result[3])
            elif result[0]=="im_length":
                config["im_length_max"]=float(result[1])
                config["im_length_min"]=float(result[2])
                config["im_length_div"]=float(result[3])
            elif result[0]=="im_thick":
                config["im_thick_max"]=float(result[1])
                config["im_thick_min"]=float(result[2])
                config["im_thick_div"]=float(result[3])
            elif result[0]=="numpoles" or result[0]=="slotnumber" or result[0]=="nconductors" or result[0]=="layers" or result[0]=="parallelpaths" or result[0]=="coilpitch":
                config[result[0]]=int(result[1])
            else:
                config[result[0]]=float(result[1])
    df=pd.read_csv(cond_path,header=None,index_col=0)    #header=Noneは先頭行がcolumns(表題)でないことを指示している index_col=0は数字列も不要で、df.indexを最初の列(=0)にしないさという指示
    output_items={}       #より慎重に、項目の文字列のスペースなどを取り除く　まずは空の辞書を定義
    for k,v in df[1].to_dict().items():      #df[1].to_dict()で、辞書化を指定していて、items()は1項目ごと取り出す関数 df.indexはすでに上で示すようにdf[0]となっている
        output_items[k.strip()]=int(v)                 #.strip()は、kという文字列から文字列の両端のスペースを取り除く vが数値
    #return config                           #configという辞書を関数の戻り値とする

    return config,output_items