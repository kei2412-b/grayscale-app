# 画像の変換処理だけをまとめたモジュール
# APIの受け口（main.py）から呼び出して使う

import numpy as np
import cv2

def identify_patty_BigMac(img):
    """
    input画像をhsvに変換
    forループで画像を探索して、パティの色の範囲にある画素が
    同じ高さの配列の何割を占めるのかによって、パティがどうかを
    判別する
    ある高さの範囲の面積でもいけるかも
    割合は未定

    BigMac専用
    """
    # img = cv2.imread(input)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    
    height, width, _ = hsv.shape

    lower_patty = np.array([0,20,50], dtype=np.uint8)
    upper_patty = np.array([20,200,110], dtype=np.uint8)
    #hsvの範囲にある画素を抽出し、2値化画像を生成
    mask = cv2.inRange(hsv, lower_patty, upper_patty)
    #検証するために追加したコード
    #生成したパティのマスクにラインを引くため
    img_mask = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)
    #どこの高さを抽出したのかを見やすくするための赤線を生成
    patty1 = int(height/3)
    patty2 = int(height*2 / 3)
    for y in range(patty1 - 10, patty1 + 10):
        for x in range(width):
            img_mask[y, x] = [0, 0, 255]
    for y in range(patty2 - 10, patty2 + 10):
        for x in range(width):
            img_mask[y, x] = [0, 0, 255]
    #mask画像のある高さの配列を探索、パティの画素をカウント
    count_1 = np.count_nonzero(mask[patty1 - 10 : patty1 + 10])
    count_2 = np.count_nonzero(mask[patty2 - 10 : patty2 + 10])
    return count_1 >= 15000 and count_2 >= 15000



def identify_teri(img):
    """
    input画像をhsvに変換
    forループで画像を探索して、パティの色の範囲にある画素が
    同じ高さの配列の何割を占めるのかによって、パティがどうかを
    判別する
    ある高さの範囲の面積でもいけるかも
    割合は未定
    
    TMB専用
    """
    # img = cv2.imread(input)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    
    height, width, _ = hsv.shape

    lower_patty = np.array([0,80,30], dtype=np.uint8)
    upper_patty = np.array([20,255,100], dtype=np.uint8)
    #hsvの範囲にある画素を抽出し、2値化画像を生成
    mask = cv2.inRange(hsv, lower_patty, upper_patty)
    #検証するために追加したコード
    #生成したパティのマスクにラインを引くため
    img_mask = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)
    #どこの高さを抽出したのかを見やすくするための赤線を生成
    patty = int(height*6.5/10)
    for y in range(patty - 10, patty + 10):
        for x in range(width):
            img_mask[y, x] = [0, 0, 255]

    count = np.count_nonzero(mask[patty - 10 : patty + 10])

    return count >= 15000

def identify_cheese_patty(img):
    """
    チーズとパティを含む面積を求めた後
    バーガー全体の面積との割合で
    CBかDCBか判別する
    """
    # 画像の読み込み、準備
    # img = cv2.imread(input)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    img_gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    img_burger = cv2.GaussianBlur(img_gray, (5, 5), 0)
    # 画像の明度によって明度を補正する
    v_channel = hsv[:,:,2]
    v_mean = np.mean(v_channel)
    print("明度の平均：", v_mean)
    # ーーーーここからが明度を補正するコードーーーー
    if v_mean < 160:
        # 1. 小数のまま精度高く倍率を計算 (roundを使うと整数になり変化が大きくなりすぎます)
        ratio = 165.0 / v_mean

        # 2. 演算時の型溢れ(255超え)を防ぐため float32 に変換
        hsv_float = hsv.astype(np.float32)

        # 3. グレースケールで 250 未満（背景の白以外）のマスクを作成
        mask = img_gray < 250

        # 4. Vチャンネルに倍率を掛け、255の範囲内に収める (np.clip)
        v_multiplied = np.clip(hsv_float[:, :, 2] * ratio, 0, 255)

        # 5. マスクが True (白以外) の部分だけ補正後のV値に置き換える
        hsv_float[:, :, 2] = np.where(mask, v_multiplied, hsv_float[:, :, 2])

        # 6. uint8 型に戻して hsv に反映 (hsv_float から変換)
        hsv = hsv_float.astype(np.uint8)

    # パティの部分を抽出
    lower_patty = np.array([0,20,25], dtype=np.uint8)
    upper_patty = np.array([20,180,110], dtype=np.uint8)
    # チーズの部分を抽出
    lower_cheese = np.array([20, 180, 120], dtype=np.uint8)
    upper_cheese = np.array([26, 255, 255], dtype=np.uint8)
    # 2つのマスクからパティとチーズの面積を計算
    mask1 = cv2.inRange(hsv, lower_patty, upper_patty)
    mask2 = cv2.inRange(hsv, lower_cheese, upper_cheese)
    #マスクを合成
    mask = cv2.bitwise_or(mask1, mask2)
    # 面積の計算
    cheese_patty_count = cv2.countNonZero(mask)
    # チーズ、パティ部分の面積をカウント
    burger_count = cv2.countNonZero(img_burger)

    rate = cheese_patty_count / burger_count

    return rate >= 0.20

    if rate >= 0.20:
        print("DCB")
    elif rate >= 0:
        print("CB")
    else:
        print("判別できませんでした")


def identify_fish(img):
    """
    FOF, shrimp専用
    """
    # img = cv2.imread(input)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    
    height, width, _ = hsv.shape

    lower_patty = np.array([0, 30,10], dtype=np.uint8)
    upper_patty = np.array([20,255,240], dtype=np.uint8)

    #hsvの範囲にある画素を抽出し、2値化画像を生成
    mask = cv2.inRange(hsv, lower_patty, upper_patty)

    #どこの高さを抽出したのかを見やすくするための赤線を生成
    patty = int(height*6/10)

    count = np.count_nonzero(mask[patty - 10 : patty + 10])

    return count >= 15000
    # print(count)
    # if count >= 15000:
    #     print("エビまたはFOFです")
    # else:
    #     print("エビまたはFOFではないです")



def classify(image: np.ndarray) -> np.ndarray:
    """
    入力画像（BGR形式のnumpy配列）を受け取り、
    バーガーの商品名を表示する
    """
    img_gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    img_blur = cv2.GaussianBlur(img_gray, (5, 5), 0)

    img_edge = cv2.Canny(img_blur, 10, 60, L2gradient=True)

    height, width = img_edge.shape
    
    y_min = 0
    y_max = 0
    x_min = 0
    x_max = 0

    for y in range(height):
        if np.any(img_edge[y, :] > 0):
            y_min = y
            # print(y_min)
            break
    for y in range(height - 1, -1, -1):
        if np.any(img_edge[y, :] > 0):
            y_max = y
            # print(y_max)
            break
    for x in range(width):
        if np.any(img_edge[:, x] > 0):
            x_min = x 
            # print(x_min)
            break
    #画像の右から順次探索
    for x in range(width - 1, -1, -1):
        if np.any(img_edge[:, x] > 0):
            x_max = x
            # print(x_max)
            break   
    cropped_img = image[y_min + 1: y_max, x_min: x_max]

    cropped_img_edge = img_edge[y_min + 1: y_max, x_min: x_max]
    
    height, width = cropped_img.shape[:2]

    buns_edge = cropped_img_edge[0: int(height * 0.25), 0: width]
    # モルフォロジー処理(クロージング処理)ゴマの輪郭をつなげたい
    # 3x3 や 5x5 の楕円形カーネルを作成
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    # クロージング処理（途切れたエッジを繋ぐ）
    closed_edge = cv2.morphologyEx(buns_edge, cv2.MORPH_CLOSE, kernel)
    # closed_edgeをbuns_edgeに変更すると元に戻る（クロージング処理をなくす）
    # 閉図形のカウント
    contours, _ = cv2.findContours(
        closed_edge, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
    )
    closed_count = [cnt for cnt in contours if cv2.contourArea(cnt) > 50]
    print(len(closed_count))
    if len(closed_count) >= 70:
        return "アブリダブル"

    elif len(closed_count) >= 10:
        if identify_patty_BigMac(cropped_img):
            return "BigMac"
        elif identify_teri(cropped_img):
            return "TMB"
        elif identify_fish(cropped_img):
            return "エビフィレオ"

    elif len(closed_count) >= 1:
        if identify_cheese_patty(cropped_img):
            return "DCB"
        return "CB"
        

    else:
        return "判別できませんでした"
