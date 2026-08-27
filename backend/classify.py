# 画像の変換処理だけをまとめたモジュール
# APIの受け口（main.py）から呼び出して使う

import numpy as np
import cv2

def identify_patty_BigMac(img):
    """
    パティの色の範囲にある画素の面積を算出
    面積の大きさによって判別

    BigMac専用
    """
    # 画像データの色空間を変換
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    # パティを抽出するための画素値の範囲を設定
    lower_patty = np.array([0,20,50], dtype=np.uint8)
    upper_patty = np.array([20,200,110], dtype=np.uint8)
    # hsvの範囲にある画素を抽出し、2値化画像を生成
    mask = cv2.inRange(hsv, lower_patty, upper_patty)
    # 生成したマスク画像の 0 でない画素を数える
    patty_count = cv2.countNonZero(mask)
    return patty_count > 160000



def identify_cheese_patty(img):
    """
    チーズとパティを含む面積を求めた後
    バーガー全体の面積との割合で
    CBかDCBか判別する
    """
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    img_gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    img_burger = cv2.GaussianBlur(img_gray, (5, 5), 0)
    # 画像の明度によって明度を補正する
    v_channel = hsv[:,:,2]
    v_mean = np.mean(v_channel)
    # ーーーーここからが明度を補正するコードーーーー
    if v_mean < 160:
        # 1. 補正するための倍率の設定
        ratio = 165.0 / v_mean
        # 2. 演算時の型を考慮して float32 に変換
        hsv_float = hsv.astype(np.float32)
        # 3. グレースケールで 250 未満（背景の白以外）のマスクを作成
        mask = img_gray < 250
        # 4. Vチャンネルに倍率を掛け、255の範囲内に収める
        v_multiplied = np.clip(hsv_float[:, :, 2] * ratio, 0, 255)
        # 5. マスクが True (白以外) の部分だけ補正後のV値に置き換える
        hsv_float[:, :, 2] = np.where(mask, v_multiplied, hsv_float[:, :, 2])
        # 6. uint8 型に戻して hsv に反映
        hsv = hsv_float.astype(np.uint8)

    # パティの部分を抽出
    lower_patty = np.array([0, 20, 70], dtype=np.uint8)
    upper_patty = np.array([20, 220, 110], dtype=np.uint8)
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

    return rate >= 0.09



def classify(image: np.ndarray) -> np.ndarray:
    """
    入力画像（BGR形式のnumpy配列）を受け取り、
    バーガーの商品名を表示する
    """
    # 画像をグレースケール化
    img_gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    # ガウシアンフィルタで平滑化
    img_blur = cv2.GaussianBlur(img_gray, (5, 5), 0)
    # Cannyのエッジ検出
    img_edge = cv2.Canny(img_blur, 10, 60, L2gradient=True)
    # 画像のサイズを取得
    height, width = img_edge.shape
    # 切り取る座標を記憶するための変数の設定
    y_min = 0
    y_max = 0
    x_min = 0
    x_max = 0
    # 上下左右からforループで探索
    # 画素値が 0 ではないところで座標を記録
    for y in range(height):
        if np.any(img_edge[y, :] > 0):
            y_min = y
            break
    for y in range(height - 1, -1, -1):
        if np.any(img_edge[y, :] > 0):
            y_max = y
            break
    for x in range(width):
        if np.any(img_edge[:, x] > 0):
            x_min = x 
            break
    for x in range(width - 1, -1, -1):
        if np.any(img_edge[:, x] > 0):
            x_max = x
            break   
    # 元の画像を取得したサイズで切り取る
    cropped_img = image[y_min + 1: y_max, x_min: x_max]
    # エッジ画像も切り取る
    cropped_img_edge = img_edge[y_min + 1: y_max, x_min: x_max]
    # 変更後の画像サイズを取得
    height, width = cropped_img.shape[:2]
    # 切り取った画像のさらに上部 25% を切り取る
    buns_edge = cropped_img_edge[0: int(height * 0.25), 0: width]
    # モルフォロジー処理(クロージング処理)ゴマの輪郭をつなげる
    # 3x3 や 5x5 の楕円形カーネルを作成
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    # クロージング処理（途切れたエッジを繋ぐ）
    closed_edge = cv2.morphologyEx(buns_edge, cv2.MORPH_CLOSE, kernel)
    # 閉図形のカウント
    contours, _ = cv2.findContours(
        closed_edge, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
    )
    closed_count = [cnt for cnt in contours if 1000 > cv2.contourArea(cnt) > 30]

    if len(closed_count) >= 60:
        return 1, "炙り醤油風 ダブル肉厚ビーフ"

    elif len(closed_count) >= 15:
        if identify_patty_BigMac(cropped_img):
            return 2, "ビッグマック"
        return 3, "てりやきマックバーガー"

    elif len(closed_count) >= 1:
        if identify_cheese_patty(cropped_img):
            return 4, "ダブルチーズバーガー"
        return 5, "チーズバーガー"       
