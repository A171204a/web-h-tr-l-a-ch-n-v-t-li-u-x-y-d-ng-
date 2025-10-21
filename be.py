from flask import Flask, jsonify, request
import pyodbc
from flask_cors import CORS
import numpy as np

app = Flask(__name__)
CORS(app)

# ket noi voi sql server
def connection():
    conn=pyodbc.connect(
        'DRIVER={SQL Server};'
        'SERVER=DESKTOP-NA0FP4T\\SQLEXPRESS;'
        'DATABASE=building_material;'
        'Trusted_Connection=yes;'
    )
    return conn

#dung AHP de tinh trong so 
def ahp(slider_value):
    n=len(slider_value) #n la so tieu chi ham len la dem so luong trong danh sach
    matran=np.ones((n,n)) # tap ma tran vuong (n,n) voi cac gia tri la 1
    #tao ma tran va dien chi so i/j
    for i in range(n):
        for j in range(n):
            matran[i][j]=slider_value[i]/slider_value[j]
    #tinh tong tung cot
    column_sum=np.sum(matran, axis=0)
    #chuan hoa ma tran => lay cot do / tong cot
    normalized =matran/column_sum
    #tinh trong so => tinh trung binh hang
    weights =np.mean(normalized,axis=1)
    #chuyen ma tran sang list
    return weights.tolist()

#dug topsis de tinh toan va sap xep 
def topsis(data, weights, is_reverse_criterion, material):
    # data la danh sach vat lieu tu CSDL
    # weights la trong so lay tu ahp
    # evaluate la danh gia xem tieu chi nao la toi thieu nao la toi da
    # material la vat lieu gach hay cat 

    #tao ma tran quyet dinh 
    matran=[] #dau tien de no la list trc
    #them ten danh sach tieu chi tuy thuoc vao tung vat lieu 
    for item in data:
        if material=='gachxay':
            matran.append([item['gia'],item['cuongdo'],item['cachnhiet'],item['doben'],item['cacham']])
        else:
            matran.append([item['gia'],item['HamLuongBunSet'],item['KhoiLuongTheTich'],item['DoAm'],item['MoDunDoLon']])
    matran=np.array(matran) #chuyen danh sach list sang matran
    #chuan hoa ma tran => cac cot chia cho can bac 2 tong cot
    colum=np.sqrt(np.sum(matran**2,axis=0))#căn bậc 2 tổng bình phương mỗi cột
    normalized=matran/colum
    #nhan trong so => lay trong so * cot
    nhantrongso=weights*normalized
    # tim giai phap ly tuong (A+) và không lý tưởng (A-)
    # a+ la max cai khac min gia
    # a- la min cai khac max gia
    best=np.zone(len(weights)) #tao mang 1 chieu cho a+ voi chieu dai bang trong so dc dien trc bang so 0
    worst=np.zone(len(weights))    
    #dien vao mang totxau 
    for i in range(len(weights)):
        colum=nhantrongso[:,i]#no la mang 1 chieu chua gia chi cua cot 
        #dien gia tri vao cot 
        best[i]=np.min(colum) if is_reverse_criterion[i] else np.max(colum) # true thi dien min(gia),false dien max
        worst[i]=np.max(colum) if is_reverse_criterion[i] else np.min(colum) # true thi dien max(gia),false dien min
    #tinh khoang cach li tuong=>s+=can bac 2 cua tong (s-a+)^2 va nguoc lai
    max=np.sqrt(np.sum(nhantrongso-best)**2,axis=1)
    min=np.sqrt(np.sum(nhantrongso-worst)**2,axis=1)
    #tinh diem topsis=>s-/(s++s-)
    score=min/(max+min)
    #xep hang
    # tao danh sach rank giu nguyen index
    rank=sorted(
        [
            {'index':i, 'score':score[i]}
            for i in range(len(score))
        ]
    )
    # tao danh sach cuoi cung kh voi data
    final=[
        {**data[item['index']], 'rank':idx +1, 'score':item[score]}
        for idx, item in enumerate(rank) # duyet qua danh sach rank voi idx la chi so (0,1,..) item la ptu ({3,0.5},{2,0.4},...)
    ]
    return final
#API lay du lieu gachxay
@app.route('/api/gachxay', methods =['GET'])
def get_gachxay():
    try:
        conn =connection()
        cursor = conn.cursor()
        cursor.execute('SELECT* FROM gachxay')
        rows=cursor.fetchall() #lay tat ca cac cot
        colum=[desc[0] for desc in cursor.description] #lay tat ca ten cot tu csdl
        result=[dict(zip(colum, row)) for row in rows]
        #zip(colum, row) la ghep tung ten cot voi gia tri tuong ung cua hang row
        #dict(zip(colum, row)) la tao ra cac dictionary (dictionary la cap gia tri key-value)
        #for row in rows ap dung cho tat ca cac hang trong row
        cursor.close()
        conn.close()
        return jsonify(result) #chuyen dictionary thanh dang json
    except Exception as e:
        return jsonify({'error': str(e)}),500
#API lay du lieu cat
@app.route('/api/cat', methods=['GET'])
def get_cat():
    try:
        conn=connection()
        cursor = conn.cursor()
        cursor.excute('SELECT* FROM cat')
        rows=cursor.fetchall()
        colum=[desc[0] for desc in cursor.description]
        result=[dict(zip(colum, row)) for row in rows]
        cursor.close()
        conn.close()
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}),500
#API tinh toan 
@app.route('/api/calculate', methods=['POST'])
def calculate():
    try:
        #lay du lieu tu frontend
        data =request.get_json() #lay du lieu json tu frontend
        material=data['material'] #chuoi ten vat lieu nhan tu frontend
        slider_values=data['slider_values'] #lay gia tri cac tieu chi nhan tu frontend
        #xac dinh cac tieu chi 
        evaluate=(
            [True, False, True, False, False] if material=='gachxay'
            else [True, True, False, True, False]
        )
        #tinh trong so nho AHP
        weight=ahp(slider_values)
        #lay du lieu tu SQL
        conn=connection()
        cursor=conn.cursor()
        table='gachxay' if  material=='gachxay'else 'cat'
        cursor.execute(f'SELECT * FROM {table}')
        rows=cursor.fetchall()
        colum=[desc[0] for desc in cursor.description]
        data=[dict(zip(colum, row)) for row in rows]
        cursor.close()
        conn.close()
        #sap xep nho topsis
        result =topsis(data, weight, evaluate, material)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}),500
#chay ung dung 
if __name__=='_main_':
    app.run(debug=True, port=5000)
        